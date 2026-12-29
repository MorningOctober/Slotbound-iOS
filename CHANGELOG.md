# Changelog

## v1.4.5 (2026-11-28) – based on PC v1.0.4

- Fixed: tapping an option in the open language dropdown on the settings page also triggered "Export save / Restore save / Reset save"
- Fixed: the panel no longer intercepts taps while the language dropdown is open; the game handles the selection itself
- Fixed: exported files are now named `SlotBound-<timestamp>.sbsave` instead of `sb_export`
- Fixed: export/restore messages now use the bundled Chinese font at size 38, so Chinese text no longer appears as boxes
- Fixed: the text of the export/restore completion message was too small; it is now larger and outlined
- Added: "Export save / Restore save" on the settings page now opens the **native system file panel from the game itself**. You can choose where to save an export and which file to restore
- Added: the floating button is hidden while the file panel is open; temporary files and status results for export/restore go through the app's Documents folder
- Fixed: export/restore no longer depends on the injected plugin and still works after the dylib is removed

- Added: **tap a soldier to pin it**, the same as a left click on PC. The tap takes effect one frame later, because touch press and release arrive in the same frame and the target must be detected again
- Added: a soldier is **no longer pinned** after being dragged, and the details panel no longer opens on release until the next touch
- Long-press threshold reduced from 0.5 s to **0.38 s** (a long press triggers the right click after about 0.47 s)
- Imprint "Absorb" button: a long press now also sends a left click, the same as holding the left button on PC to keep absorbing. Hit detection now also checks that the popup is open (`_absorbAllRect` is not cleared on close), which prevents accidental triggers
- Tapping to pin works again in absorb mode (removed an incorrect early return for absorbMode)
- Added the note "Purpose of the interaction layer: reproduce PC mouse interaction as closely as possible" to the `main.lua` header, README and CHANGELOG
- Fixed: the "Export save / Restore save" sheet was squeezed into a small area in the top-right corner of the screen, because the 44×44 floating button window (`windowLevel=Alert+1`) was used as presenter. It is now presented from the SDL main window, export goes straight to "Save to Files", and the floating button is hidden while the sheet is open
- Fixed: the settings page could not be scrolled to the bottom, because `settingsScrollMax` was recalculated every frame and clamped the scroll position. The height of two rows is now added when the state table is read

## v1.4.4 (2026-11-26) – based on PC v1.0.4

- Updated the game to PC v1.0.4: replaced 57 src modules, 13 language packs and real_main.luac
- Removed the third-party SlotboundOddsMod v1.3.1 (by TokioKaze) that came with the update package: src/game/luck.lua is back to the official 13,760 B version (was 92,949 B), the odds logic is the official one again, and the startup banner is gone
- Added the CrownRevenant save field; language packs: 1 new entry (unit.name.타이탄) and 21 rewritten imprint descriptions
- Kept the gesture layer patch (pinchZoom / dragPan / setPadPan in upgrade.lua) in the new version
- game.love contains 2079 entries / 2072 src files; all 2073 manifest entries pass verification

## v1.4.3 (2026-11-26) – based on PC v1.0.3

- Fixed long press (right click) not working on some screens
- Long-pressing a core slot on the SLOT screen before a run now switches the core directly; during a run, long-pressing items/soldiers works normally again

## v1.4.2 (2026-11-25) – based on PC v1.0.3

- Fixed long press to absorb: keep holding and slide slightly to absorb
- Added saving to local storage (exports a .sbsave file that can be restored later)
- Improved synchronization between the panel and its backend

## v1.4.1 (2026-11-24) – based on PC v1.0.3

- Fixed long-pressing a soldier not showing its details
- Fixed long press not rerolling in the stone/core list
- Fixed the battle details and results lists not being draggable

## v1.4.0 (2026-11-23) – based on PC v1.0.3

- Updated the game files to PC v1.0.3: give up button on the pause screen, quest reroll and more
- Adapted the upgrade tree gestures (pinch to zoom, drag to pan) to the new game files


See the README for how port versions map to official PC versions. Each version includes all changes from earlier versions.

## v1.3.5 (2026-11-23) – based on PC v1.0.2

- Fixed a serious bug: the game crashed if the finger moved while pressing the ESC button or the L/R toggle in the main menu

## v1.3.4 (2026-11-23) – based on PC v1.0.2

- The game now always starts in landscape: Info.plist only lists landscape orientations, which fixes the game being squeezed to one side when started in portrait
- The Discord button in the main menu now links to this project's repository, https://github.com/Yakult00/Slotbound-iOS, and is labeled Yakult00
- Changed the list scroll direction: when the finger swipes up, the list moves down

## v1.3.3 (2026-11-23) – based on PC v1.0.2

- Trainer panel, resources page: added a separate "Upgrade gems" section (large number, `+100/+1000/Set 9999/Set 99999` and lock)
- Trainer panel, resources page: added "Unlock all stages (incl. Endless)", which marks all 6 stages × 3 difficulties as cleared; takes effect after restarting the game
- Trainer panel, slot machine page: added a core picker with "Add selected core" and "Add all cores", and a counter for owned cores (n/48)
- The core picker shows Chinese names (a fixed list of 48 taken from `core.name.<key>` in chinese.json, independent of the game language)
- Backend: added the `core_add` / `core_add_all` commands and a `[cores]` catalog section; the status now includes `cores` / `coresTotal`
- Backend: one-shot commands left over from the previous run are no longer replayed at startup (fixes saves being reset to "all stages cleared")
- Removed the game's built-in cursor
- Fixed some known bugs and added some unknown ones

## v1.3.2 (2026-11-22) – based on PC v1.0.2

- Fixed some bugs and added some unknown ones

## v1.3.1 (2026-11-22) – based on PC v1.0.2

Touch controls completely reworked (gesture layer v2):

- Dragging soldiers: hold and drag, without jumps or accidental triggers
- Long press on soldiers/items: sends a right click and hovers to show details or use the item
- Tap: confirms immediately
- Upgrade tree / specialization / shop purchases: the first tap hovers, the second confirms
- Back button in the top-left corner of the upgrade tree: a single tap exits
- Upgrade tree: pinch to zoom and drag to pan at the same time
- Lists: drag to scroll

## v1.3.0 (2026-11-21) – based on PC v1.0.2

- Improved game performance
- Made the ESC button and the right-click mode button larger
- Added the trainer panel dylibs: `SlotboundTrainer.dylib` (for jailbroken devices) and `SlotboundTrainer-NoJIT.dylib` (for environments without JIT, no memory patching)

## v1.2.0 (2026-11-20) – based on PC v1.0.2

Updated the game content from PC v1.0.0 to v1.0.2 (2076 files). The official changes in v1.0.1 (November 17) and v1.0.2 (November 19) are listed below, taken from the official Steam release notes.

### v1.0.2 (2026-11-19)

Performance
- Improved the frame rate of Endless mode battles, especially at x3 speed
- Fixed battles slowing down with Dominion, Angel of Ruin or Lance Master in the team
- Reduced short stutters in Endless mode when a new host, elite or boss first appears and when some imprints and skills are first used

Changes
- Poison imprint damage no longer increases from wave 151 onward in Endless mode (campaign mode and waves up to 150 are unchanged)
- Campaign clears completed after a reconnect now count for the clear time leaderboard (rolled-back runs do not)
- Added "Show shortcuts" to the settings, which displays the keyboard shortcut on each on-screen button
- The Anchored Stance trait no longer appears on Valkyrie, Black Guard, Spear Adept, Executioner or Lance Master (units that already have it keep it)

Bug fixes
- Fixed units with the Anchored Stance trait standing still without attacking when targeting an enemy they could not reach
- Tunnel (item): fixed units returning to where they went down before enemies had fully entered the field
- Corrected the skill description of the Chrono imprint

### v1.0.1 (2026-11-17)

- Fixed some unit skills not triggering
- Fixed display errors on the Endless mode results screen
- Improved loading speed

## v1.1.5 (2026-11-20) – based on PC v1.0.0

- Fixed the black screen at startup in v1.1.4: git had changed the line endings of 13 game files (language packs, fonts), so the game failed its integrity check and quit. The files are restored, and a .gitattributes file prevents this from happening again
- Includes the ESC back button (top left) and the L/R right-click toggle (top right) from v1.1.4

## v1.1.4 (2026-11-20) – based on PC v1.0.0

- Added: ESC back button in the top-left corner, the same as pressing Esc on a keyboard (go back / close menu)
- The right-click mode toggle stays in the top-right corner (L = left click, R = right click)

## v1.1.3 (2026-11-20) – based on PC v1.0.0

- Added: right-click mode toggle in the top-right corner (L = left click, dark; R = right click, orange). In R mode, tapping an item sends a right click

## v1.1.2 (2026-11-20) – based on PC v1.0.0

- The left click is now triggered on release, which fixes accidental taps

## v1.1.1 (2026-11-20) – based on PC v1.0.0

- Fixed the pointer jumping and item details opening by accident after a two-finger tap

## v1.1 (2026-11-20) – based on PC v1.0.0

- Added: two-finger tap = right click (at the position of the first finger)

## v1.0 (2026-11-20) – based on PC v1.0.0

- First iOS port: built with LÖVE 11.5, unsigned IPA, playable after installing with LiveContainer
- Shim: pure Lua ffi replaces the native Windows luck/pity system, pcall wraps jit.on/off, touch support
