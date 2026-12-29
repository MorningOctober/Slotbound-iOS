# SlotBound iOS Port

> **v1.0.4 full port test repository** (first ported version = v1.4.4). The game tree comes from the official PC v1.0.4 update package, has been merged with the v1.0.3 baseline and verified file by file against `release_integrity_manifest.bin` (2073/2073).

This project brings the PC game SlotBound to the iPhone. SlotBound is a slot machine roguelike (spin the slots to fight monsters, collect relics and clear stages) that was only released for PC and has no official mobile version. This project unpacks the game package of the latest PC version (v1.0.4) and builds it into an unsigned IPA with LÖVE 11.5. Install it on an iPhone with LiveContainer and play right away. Saves, items and stages are the same as in the PC version, and it is free.

The game is copyrighted by its original author, Optima Arch. This is a personal port, shared for learning and discussion only. See [LICENSE](LICENSE) for which parts of the repository belong to this project, which belong to the game's author, which are third-party dependencies, and the license terms of each.


## Screenshots

![Gameplay](docs/screenshot-game.jpg)

*Gameplay: slot machine + battle view, played in landscape on an iPhone*

![Trainer panel](docs/screenshot-trainer.jpg)

*Trainer panel: SLOTBOUND Trainer (resources / slot machine / units / shop), pure Lua backend, no JIT required*

## Installation

1. Download the IPA file from the releases.
2. Open the IPA with LiveContainer, install it and play.

## Touch controls

The game was designed for a PC mouse, so touch controls were adapted:

> **Purpose of the interaction layer: reproduce PC mouse interaction as closely as possible.** The touch layer does not change game logic, it only translates touches into PC mouse events (tap = left button, 0.38 s long press = right button, long press and drag = left-button drag, lists/upgrade tree = scroll wheel, long press on the imprint absorb button = holding the left button). Apart from that, not a single line of game code is changed.

- **Long press a soldier**: show the soldier's details (only works on a selected soldier and is not triggered while dragging). The long-press threshold is 0.38 seconds.
- **Long press an item**: use the item.
- **Buying items / upgrading in the upgrade tree / choosing a specialization**: tap once to hover over the icon, tap again to confirm.
- **Lists**: drag to scroll.
- **Upgrade tree**: drag to pan, pinch with two fingers to zoom (upgrade tree only).
- **ESC button in the top-left corner**: go back, same as the Esc key on a keyboard.

> Touch controls follow common mobile game conventions; dragging soldiers and tap selection are not affected. If you have ideas for better controls (gestures, layout, interaction), feel free to discuss them in Issues. Workable ideas will go into the next version.

## Trainer (optional)

Besides the IPA, each release includes a trainer panel dylib (NoJIT build) for changing gold / spins / essence, configuring slot machine jackpots and editing unit stats in the game. The panel does not modify game files and has no effect unless injected. Remove the dylib and you have the original game again.

**For LiveContainer (non-jailbroken), use the NoJIT build**:

1. Download `SlotboundTrainer-NoJIT.dylib` from the release.
2. Find SlotBound in LiveContainer and put the dylib into its Tweaks folder.
3. Re-sign the app (Sign), then launch the game.
4. A floating dice button appears in the game. Tap it to open the panel (five tabs: Global / Slots / Units / Shop / Save).

The version number shown in the top-left corner of the panel (vX.Y.Z) is injected at compile time and matches the release version. `trainer_backend.lua` is the panel's backend logic (pure Lua). It is already packed into the IPA with game.love, so there is nothing else to install.

## Version mapping

| Port version | Based on PC version | Notes |
|---|---|---|
| v1.0 – v1.1.5 | v1.0.0 | First port releases |
| v1.2.0 – v1.3.5 | v1.0.2 | Game content updated to official v1.0.2 |
| v1.4.0 | v1.0.3 | Game content updated to official v1.0.3 |

See [CHANGELOG.md](CHANGELOG.md) for the changes in each release.

## Project structure

The repository root is the complete game project (the unpacked game package), not a black-box zip:

```
Slotbound-iOS/
├── main.lua              # Shim: iOS adaptation (see below)
├── real_main.luac        # The game's original main.lua (LuaJIT bytecode)
├── conf.lua              # Game configuration
├── icon.png              # App icon
├── release.flag
├── @bootstrap
├── src/                  # All game code and assets
│   ├── audio/            # Sound effects, music
│   ├── data/             # Game data
│   ├── game/             # Game logic
│   ├── language/         # Language files
│   ├── sprites/          # Image assets
│   ├── ui/               # User interface
│   └── ...               # The remaining 2077 files
├── trainer_backend.lua   # Trainer: backend logic (pure Lua, packed with the game)
├── assistant/            # Trainer: native panel
│   ├── dylib/            # Panel source + embedded backend
│   └── ...
├── tools/
│   ├── verify_integrity.py  # Game integrity check used by CI (against the game's own manifest + shim pins)
│   ├── shim.sha256          # Shim layer pins (main.lua / real_main.luac / trainer_backend.lua / @bootstrap)
│   ├── sync_backend.py      # Syncs the three copies of the trainer backend (lua → embedded dylib copy → C header)
│   └── changelog_notes.py   # Extracts release notes from CHANGELOG.md (no awk, it breaks on Chinese text on macOS)
├── README.md
├── CHANGELOG.md
└── .github/workflows/    # Build pipelines
    ├── ios.yml           # Builds the IPA
    └── assist.yml        # Builds the trainer panel dylib
```

Local build output (`build/`, `.ipa`, `game.love`) is not committed to the repository and is only distributed as release assets.

## Porting notes

- The game data comes from the latest PC version as of November 2026 (2077 files). It was originally locked in the encrypted container `Slotbound.dat` (SBDATA008) and has been extracted through reverse engineering.
- `main.lua` is a shim that does three things: it replaces the native Windows luck/pity system (`SbLuck*` / `SbPity*`) with a pure Lua `ffi` (the game runs with base probabilities and is fully playable); it wraps `jit.on/off` in `pcall` (iOS has no JIT, calling them directly results in a black screen); and it adds touch support (long press for details/use, tap to hover and confirm, drag to scroll/pan, pinch zoom in the upgrade tree, back button).
- Korean file names are handled correctly (UTF-8 flag), so no files go missing.
- The repository does not contain PC-only files such as the Windows launcher, Steam DLLs or PC trainers.
- 66 `.lua` files are LuaJIT bytecode (not source code) and show up as binary on GitHub. Images, music and configuration files can be viewed directly.

To run a build manually without publishing: go to Actions → Build unsigned iOS IPA → Run workflow, then download `Slotbound-unsigned` from Artifacts (IPA only, no release is created).

Bundle ID: `com.yakult00.slotbound`
