# Sims 4 Blacklight Poster (experimental)

An experimental companion mod prototype. It is separate from the Houston
mapping concept and does not connect to, locate, reserve, or control real-world
sites or infrastructure.

The mod source demonstrates a configurable poster interaction, time-based
poster and room-light state changes, a room-entry mood buff, and live inspection
commands. The tuning IDs in `src/config.py` intentionally default to `0`, which
disables poster-specific behavior until real IDs are supplied.

## Important compatibility notes

- Sims 4 Python APIs are private and patch-dependent. This source cannot be
  verified against the game runtime in this repository; test in a disposable
  save and re-check game APIs after updates.
- Create tuning resources in Sims 4 Studio. The XML in `tuning/` is a template,
  not a valid drop-in package. Replace the interaction, state, string, buff,
  and object IDs using actual package resources.
- Review the API signatures for `set_state`, lighting components, room events,
  and buff operations against the target game version before use.
- The preset in `reshade/` requires the matching ReShade shaders to be installed
  separately. Copy the example input settings into your existing ReShade
  configuration only after backing it up. `PresetTransitionDuration` support
  depends on the installed ReShade version.

## Build

From this directory:

```bash
python3 build_mod.py
```

The builder creates and verifies `dist/SUPRANODE00_BlacklightPoster.ts4script`
without installing it. Use `--deploy` to copy it into the default Sims 4 Mods
directory, or pass `--mods-dir PATH` to select a different existing directory.
The deployment option does not overwrite game files beyond the named archive.

Only Python files under `src/` are bundled. On Python 3.7, matching bytecode is
included; other Python versions package source files only.

## Exception reports

```bash
python3 watch_exceptions.py
```

The watcher monitors the default Sims 4 Documents directory for new or changed
`last*Exception*.txt` reports. It does not modify or delete game files.

## In-game commands

- `blacklight_status` reports whether configuration IDs are populated.
- `inspect_house` prints active household and lot information.
- `scan_room` lists objects in the active Sim's current room. Use only in your
  own game session; it prints object coordinates to the local cheat console.
