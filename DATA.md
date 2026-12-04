# Private Capture Storage

<!-- generated:languages -->
**English** | [简体中文](DATA_CN.md)
<!-- /generated:languages -->

Captures are real screen pixels and UI observations, so they are written only to a private,
versioned companion repository and never to this repository or a temporary directory. The storage
tree is [layout.json](layout.json): code asks for a node by address and the tree decides the path.
Capture fields, action checks and error receipts are in the
[CLI and element schema](skills/screen-vision/reference/schema.md).

## Initializing Storage

The tool stays uninitialized until a capture is needed. Before the first capture:

1. Create a private remote for the companion (for example `screen-vision-config`) and clone it.
   The remote must be private before any real capture lands in it.
2. Install `jsonschema` from [requirements.txt](requirements.txt) and the `fleet_guards` package
   that resolves the companion: clone [fleet-guards](https://github.com/DaizeDong/fleet-guards),
   record it with `git config --global fleet.guards <checkout>`, then run
   `pip install -e "$(git config --get fleet.guards)"`.
3. Run `python skills/screen-vision/scripts/config_cli.py init --config-dir <companion clone>`. It
   writes the resolver marker, the configuration stamp and `.gitignore`; every setting starts at
   its default ([CONFIG.md](CONFIG.md)).
4. Point the tool at it with `SCREEN_VISION_CONFIG=<companion clone>`, or clone it as the sibling
   `screen-vision-config` of this repository, which the resolver accepts once it proves it is this
   tool's companion. There is no home-directory or in-repository fallback. The old
   `SCREEN_VISION_DATA_DIR` is refused; set `SCREEN_VISION_CONFIG` to the companion root instead.

## Layout

<!-- generated:layout -->
Generated from `layout.json`. Code asks for an address; the tree decides the path.

- `config/`: owner-written settings, never written by the skill
  - `settings.json` `settings`: Capture defaults (layers, OCR engine, UIA depth, annotation, summary size) and the action freshness bound; overrides only (validated by `config.schema.json` document `settings`).
- `data/`: everything else the skill keeps
  - `captures/{capture}/` `captures`: One folder per capture: the frame and what was observed in it. Kept while a task, a pending action or a chosen deliverable needs it; a saved capture never authorizes a later action.
    - `screen.png` `capture-frame`: The captured frame, in physical pixels of the resolved target.
    - `elements.json` `capture-elements`: Every UIA and OCR element observed in the frame, with ids, rectangles and identity; click.py reads it.
    - `capture.json` `capture-manifest`: The capture receipt: requested and resolved scope, time, backend, monitor, counts and warnings; written last, so its presence marks a complete capture.
    - `annotated.png` `capture-annotated`: Optional numbered Set-of-Mark view of the frame; can be redrawn from the frame and elements.
- local, `%LOCALAPPDATA%/skill-local/screen-vision-<id8>/`: losable caches, logs and scratch
  - `ocr-input/{capture}.png` `ocr-input`: The cropped, masked image the OCR stage reads, one per capture; an intermediate that is never versioned and can be deleted once the capture is done.

Skeleton: `.companion`, `.skill-config.json`, `README.md`, `.gitignore`.
<!-- /generated:layout -->

## What a Capture Checks

Storage admission is path-only: no Git or GitHub call runs at capture time, and keeping DATA out
of public repositories is the job of the commit and push hooks. Before any pixel is read, a
capture requires that the companion sits outside this tool's worktree, that the new capture folder
does not exist yet, and that every output path is owned by a declared node, with no `.git`
component and no symlink or junction on its path. A missing or refused companion is an error; the
capture does not fall back elsewhere.

Each capture creates `data/captures/<id>/`, where the id is the UTC time plus a random suffix
(`20261204-153012-1a2b3c4d`). `--capture-id` may name a different new id: lower-case letters,
digits and hyphens. Captures made before release 2.0.0 keep their `run-<hex>` folders.

## Retention

Keep a capture folder while the current task, a pending action or a deliberately selected final
deliverable still needs it. `annotated.png` can be redrawn from the frame and elements, so it goes first. The
OCR input is machine-local and losable: delete it once the capture is done. A saved observation
never authorizes a later action: `click.py` always rechecks the current identity and refuses
captures older than `settings /click/max_capture_age_seconds` (60 seconds by default).

## Failed Captures

A failed capture may leave a partial folder. JSON is written to `<name>.tmp` and then replaced
atomically, so a failure can leave `capture.json.tmp` or `elements.json.tmp` behind, and
`capture.json` is missing. Confirm the writer has stopped and read the failure receipt before
removing them; never rename staging bytes into a final artifact or treat the capture as
successful. Retry with a new capture id.
