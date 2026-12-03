# Private Capture Storage

<!-- generated:languages -->
**English** | [简体中文](DATA_CN.md)
<!-- /generated:languages -->

Captures are real screen pixels and UI observations, so they are written only to a private,
versioned companion repository and never to this repository or a temporary directory. Each
artifact's path, producer, consumer and retention rule are declared in
[storage.contract.json](storage.contract.json); capture fields, action checks and error receipts
are in the [CLI and element schema](skills/screen-vision/reference/schema.md).

## Initializing Storage

The tool stays uninitialized until a capture is needed. Before the first capture:

1. Create a private remote for the companion (for example `screen-vision-config`) and clone it.
   The remote must be private before any real capture lands in it.
2. Install `jsonschema` from [requirements.txt](requirements.txt) and the `fleet_guards` package
   that resolves the companion: clone [fleet-guards](https://github.com/DaizeDong/fleet-guards),
   record it with `git config --global fleet.guards <checkout>`, then run
   `pip install -e "$(git config --get fleet.guards)"`.
3. Run `python skills/screen-vision/scripts/config_cli.py init --config-dir <companion clone>`. It
   writes the resolver marker, the configuration stamp, `.gitignore` and `data/`; every setting
   starts at its default ([CONFIG.md](CONFIG.md)).
4. Point the tool at it with `SCREEN_VISION_CONFIG=<companion clone>`, or at the exact directory
   with `SCREEN_VISION_DATA_DIR=<companion clone>/data`.

The resolver tries `SCREEN_VISION_DATA_DIR`, then `data/` under `SCREEN_VISION_CONFIG`, then
`data/` under a sibling `screen-vision-config` clone that proves it is this tool's companion.
There is no home-directory or in-repository fallback. When switching `SCREEN_VISION_CONFIG`, clear
an inherited `SCREEN_VISION_DATA_DIR` first, since it wins.

## What a Capture Checks

Storage admission is path-only: no Git or GitHub call runs at capture time, and keeping DATA out
of public repositories is the job of the commit and push hooks. Before any pixel is read, a
capture requires that the selected directory exists, is named `data`, sits outside this tool's
worktree, and that every output is a declared filename in one new directory directly beneath
`data/captures/`, with no `.git` component and no symlink or junction on its path. A missing or
refused directory is an error; the capture does not fall back elsewhere.

Each capture creates `data/captures/run-<id>/` by default. `--out-dir` may name a different new
directory, but only one directly beneath `data/captures/`.

## Retention

Keep a capture set while the current task, a pending action or a deliberately selected final
deliverable still needs it; the per-artifact rules are in the contract. `annotated.png` and
`ocr-input.png` are rebuildable intermediates and go first. A saved observation never authorizes a
later action: `click.py` always rechecks the current identity and refuses captures older than
`settings /click/max_capture_age_seconds` (60 seconds by default).

## Failed Captures

A failed capture may leave partial artifacts. JSON is written to `<name>.tmp` and then replaced
atomically, so a failure can leave `capture.json.tmp` or `elements.json.tmp` behind. Confirm the
writer has stopped and read the failure receipt before removing them; never rename staging bytes
into a final artifact or treat the capture as successful. Retry in a new capture directory.
