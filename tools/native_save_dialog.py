#!/usr/bin/env python3
"""Inject the native save panel (UIDocumentPicker) into LÖVE's src/common/ios.mm.

On iOS, love.system.openURL ends up in love::ios::openURL. The URL never leaves the app
and no scheme has to be registered. This script therefore intercepts slotbound://export and
slotbound://import there and opens the system file panel with UIKit, without dylib injection.

Usage: python3 tools/native_save_dialog.py <love-11.5-ios-source directory>
"""

import io
import os
import sys

OBJC_BLOCK = r"""
// ===== SlotBound: native save panel (does not depend on the injected plugin) =====
// Implemented entirely in this file: no Info.plist changes, no URL scheme registration.
// love::ios::openURL intercepts slotbound:// directly, so the URL never leaves the process.
static UIViewController *sb_presenter_vc(void)
{
	UIViewController *vc = nil;
	for (UIWindow *w in [[UIApplication sharedApplication] windows])
	{
		if (!w.rootViewController)
			continue;
		NSString *cn = NSStringFromClass([w.rootViewController class]);
		if ([cn rangeOfString:@"SDL"].location != NSNotFound)
		{
			vc = w.rootViewController;
			break;
		}
		if (!vc)
			vc = w.rootViewController;
	}
	if (!vc)
		vc = [[[UIApplication sharedApplication] keyWindow] rootViewController];
	while (vc && vc.presentedViewController)
		vc = vc.presentedViewController;
	return vc;
}

static NSString *sb_docs_file(NSString *name)
{
	NSString *docs = [NSHomeDirectory() stringByAppendingPathComponent:@"Documents"];
	return [docs stringByAppendingPathComponent:name];
}

// The export file name comes from the URL query: slotbound://export?f=SlotBound-20261128-003000.sbsave
static NSString *sb_query_name(NSString *s)
{
	NSRange r = [s rangeOfString:@"?f="];
	if (r.location == NSNotFound)
		return nil;
	NSString *raw = [s substringFromIndex:NSMaxRange(r)];
	NSString *dec = [raw stringByRemovingPercentEncoding];
	if (dec)
		raw = dec;
	raw = [raw lastPathComponent];
	if (raw.length == 0 || [raw hasPrefix:@"."])
		return nil;
	if (![[raw lowercaseString] hasSuffix:@".sbsave"])
		raw = [raw stringByAppendingPathExtension:@"sbsave"];
	return raw;
}

// The result is passed back to Lua through a text file (polled by Lua once per frame)
static void sb_state(NSString *text)
{
	[text writeToFile:sb_docs_file(@"sb_dialog_state.txt")
		   atomically:YES
		     encoding:NSUTF8StringEncoding
			error:NULL];
}

@interface SBSBDialog : NSObject <UIDocumentPickerDelegate>
@property (nonatomic, copy) NSString *mode;
@end

static SBSBDialog *g_sbDialog = nil;

@implementation SBSBDialog
- (void)documentPicker:(UIDocumentPickerViewController *)c didPickDocumentsAtURLs:(NSArray<NSURL *> *)urls
{
	NSURL *u = urls.firstObject;
	if (!u)
	{
		sb_state(@"import fail");
		g_sbDialog = nil;
		return;
	}
	if ([self.mode isEqualToString:@"export"])
	{
		sb_state(@"export ok");
		g_sbDialog = nil;
		return;
	}
	BOOL scoped = [u startAccessingSecurityScopedResource];
	NSData *data = [NSData dataWithContentsOfURL:u];
	if (scoped)
		[u stopAccessingSecurityScopedResource];
	if (!data || data.length == 0)
	{
		sb_state(@"import fail");
	}
	else if (![data writeToFile:sb_docs_file(@"sb_import_incoming.sbsave") atomically:YES])
	{
		sb_state(@"import fail");
	}
	else
	{
		sb_state(@"import ok");
	}
	g_sbDialog = nil;
}

- (void)documentPickerWasCancelled:(UIDocumentPickerViewController *)c
{
	sb_state([self.mode isEqualToString:@"export"] ? @"export cancel" : @"import cancel");
	g_sbDialog = nil;
}
@end

static bool sb_present_export(NSString *name)
{
	NSString *path = sb_docs_file(@"sb_export.sbsave");
	if (![[NSFileManager defaultManager] fileExistsAtPath:path])
	{
		sb_state(@"export missing");
		return false;
	}
	NSString *shown = path;
	if (name.length > 0)
	{
		NSString *dest = sb_docs_file(name);
		[[NSFileManager defaultManager] removeItemAtPath:dest error:NULL];
		if ([[NSFileManager defaultManager] copyItemAtPath:path toPath:dest error:NULL])
			shown = dest;
	}
	UIViewController *top = sb_presenter_vc();
	if (!top)
		return false;
	if (@available(iOS 14.0, *))
	{
		SBSBDialog *d = [[SBSBDialog alloc] init];
		d.mode = @"export";
		g_sbDialog = d;
		UIDocumentPickerViewController *pk =
			[[UIDocumentPickerViewController alloc] initForExportingURLs:@[[NSURL fileURLWithPath:shown]] asCopy:YES];
		pk.delegate = d;
		[top presentViewController:pk animated:YES completion:nil];
		return true;
	}
	sb_state(@"export fail");
	return false;
}

static bool sb_present_import(void)
{
	UIViewController *top = sb_presenter_vc();
	if (!top)
		return false;
	SBSBDialog *d = [[SBSBDialog alloc] init];
	d.mode = @"import";
	g_sbDialog = d;
	// Use the older initWithDocumentTypes:inMode: to avoid linking UniformTypeIdentifiers
	UIDocumentPickerViewController *pk =
		[[UIDocumentPickerViewController alloc] initWithDocumentTypes:@[@"public.data"] inMode:UIDocumentPickerModeImport];
	pk.delegate = d;
	[top presentViewController:pk animated:YES completion:nil];
	return true;
}

static bool sb_handle_url(const char *url)
{
	if (!url)
		return false;
	NSString *s = [NSString stringWithUTF8String:url];
	if (!s || ![s hasPrefix:@"slotbound://"])
		return false;
	if ([s hasPrefix:@"slotbound://export"])
		return sb_present_export(sb_query_name(s));
	if ([s hasPrefix:@"slotbound://import"])
		return sb_present_import();
	return false;
}

"""

OPENURL_NEEDLE = "bool openURL(const std::string &url)\n{\n"
OPENURL_INJECT = (
    OPENURL_NEEDLE
    + "\t// SlotBound: the native save panel is handled here, the URL never leaves the process\n"
    + "\tif (sb_handle_url(url.c_str()))\n"
    + "\t\treturn true;\n\n"
)
NS_NEEDLE = "namespace love\n{"
NS_INJECT = OBJC_BLOCK + "namespace love\n{"


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    p = os.path.join(root, "src", "common", "ios.mm")
    s = io.open(p, encoding="utf-8").read()

    if "sb_handle_url" in s:
        print("already patched:", p)
        return 0

    assert s.count(NS_NEEDLE) == 1, "namespace love anchor not unique"
    s = s.replace(NS_NEEDLE, NS_INJECT, 1)

    assert s.count(OPENURL_NEEDLE) == 1, "openURL anchor not unique"
    s = s.replace(OPENURL_NEEDLE, OPENURL_INJECT, 1)

    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("patched:", p)
    print("sb_handle_url x", s.count("sb_handle_url"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
