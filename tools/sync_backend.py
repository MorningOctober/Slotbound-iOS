#!/usr/bin/env python3
"""Sync the three copies of the trainer backend so that they cannot drift apart.

Single source of truth: trainer_backend.lua (packed into the game with game.love).
Targets:
  1. assistant/dylib/sb_trainer_v2.lua: byte-for-byte copy of the source.
  2. assistant/dylib/trainer_lua.h: C header with the source embedded as a byte array
     (Lua content + 2 \\x00 terminators); kTrainerLuaLen is the Lua length without terminators.

Usage:
    python3 tools/sync_backend.py            # sync (rewrites the target files)
    python3 tools/sync_backend.py --check    # check only, no changes; exits with 1 on mismatch

CI runs --check and fails on any mismatch. After changing the backend locally, run the script
once without arguments, then commit.
"""
import hashlib
import os
import sys

HEADER_COMMENT = "// Auto-generated from sb_trainer_v2.lua \u2014 do not edit by hand."


def repo_root():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.dirname(here)


def generate_header(lua_bytes):
    """Generate the C header in the exact format of the existing trainer_lua.h."""
    body = lua_bytes + b"\x00\x00"
    lines = [HEADER_COMMENT, "static const unsigned char kTrainerLua[] = {"]
    for i in range(0, len(body) - 1, 24):
        chunk = body[i:min(i + 24, len(body) - 1)]
        lines.append("  " + ",".join(str(b) for b in chunk) + ",")
    lines.append(f"  {body[-1]}}};")
    lines.append(f"static const size_t kTrainerLuaLen = {len(lua_bytes)};")
    return ("\n".join(lines) + "\n").encode("utf-8")


def main():
    check = "--check" in sys.argv[1:]
    root = repo_root()
    src = os.path.join(root, "trainer_backend.lua")
    dst_lua = os.path.join(root, "assistant", "dylib", "sb_trainer_v2.lua")
    dst_h = os.path.join(root, "assistant", "dylib", "trainer_lua.h")

    with open(src, "rb") as f:
        lua_bytes = f.read()
    expected_h = generate_header(lua_bytes)

    problems = []
    changed = []

    def sync_file(path, expected, label):
        if not os.path.isfile(path):
            problems.append(f"missing: {label}")
            if not check:
                with open(path, "wb") as f:
                    f.write(expected)
                changed.append(label)
                print(f"created {label}")
            return
        with open(path, "rb") as f:
            actual = f.read()
        if actual != expected:
            problems.append(f"out of sync: {label}")
            if not check:
                with open(path, "wb") as f:
                    f.write(expected)
                changed.append(label)
                print(f"updated {label}")
        else:
            print(f"ok {label}")

    sync_file(dst_lua, lua_bytes, "assistant/dylib/sb_trainer_v2.lua")
    sync_file(dst_h, expected_h, "assistant/dylib/trainer_lua.h")

    if check and problems:
        print("FAIL: trainer backend out of sync:")
        for p in problems:
            print("  " + p)
        print("run: python3 tools/sync_backend.py")
        sys.exit(1)
    if changed:
        print(f"synced {len(changed)} file(s)")
    print(f"OK: backend in sync ({len(lua_bytes)} bytes, "
          f"sha256 {hashlib.sha256(lua_bytes).hexdigest()[:12]})")


if __name__ == "__main__":
    main()
