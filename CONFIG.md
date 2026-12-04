# Configuration

Everything screen-vision reads from its private companion. The schema is [config.schema.json](config.schema.json); the blocks below are generated from it, layout.json and the migrations, and the prose around them covers workflows.

To upgrade a companion after a release, run `python skills/screen-vision/scripts/config_cli.py migrate`, read the plan, then rerun it with `--apply` and commit in the companion.

## First Setup

<!-- generated:config-setup -->
Discovery: `--config-dir`, then `SCREEN_VISION_CONFIG`, then `SCREEN_VISION_DATA_DIR` when it ends in `data`, then a proven sibling `screen-vision-config`.

```bash
python skills/screen-vision/scripts/config_cli.py init --config-dir <private-clone>
python skills/screen-vision/scripts/config_cli.py doctor
```
<!-- /generated:config-setup -->

## Documents

<!-- generated:config-documents -->
| Document | Path | Shape | Activity |
|---|---|---|---|
| `settings` | `config/settings.json` | single | always active |
<!-- /generated:config-documents -->

## Fields

<!-- generated:config-fields -->
### `settings`

| Pointer | Type | Default | Scope | Override | Description |
|---|---|---|---|---|---|
| `/capture` | group | always active | | | What capture.py reads and writes when a flag is not passed. |
| `/capture/layers` | array of string | `["uia", "ocr"]` | per-user | `--layers` | Element layers to collect, in order; an empty list captures only the image. |
| `/capture/ocr_engine` | string: `"auto"`, `"winocr"`, `"rapidocr"` | `"auto"` | per-machine | `--ocr-engine` | OCR engine for text the accessibility tree does not expose; auto picks winocr on Windows when it and Pillow are installed, otherwise rapidocr. |
| `/capture/max_depth` | integer | `50` | shared | `--max-depth` | How deep the UIA walk descends below the captured window. |
| `/capture/annotate` | boolean | `true` | per-user | `--annotate` | Write the numbered Set-of-Mark annotated.png beside the capture (needs Pillow). |
| `/capture/summary_n` | integer | `30` | per-user | `--summary-n` | How many elements, largest first, the printed summary lists; elements.json always holds all of them. |
| `/click` | group | always active | | | What click.py --confirm accepts before it acts. |
| `/click/max_capture_age_seconds` | number | `60` | shared |  | Oldest capture an action may use; an older or future-dated capture is refused and must be retaken. |

- `/capture/layers`: On the command line the flag takes a comma list such as uia,ocr. vision only emits a not-bundled warning until a backend is supplied (reference/backends.md).
- `/click/max_capture_age_seconds`: Read only on --confirm; a preview never checks freshness. Raising it widens the window in which the screen can change between capture and action.
<!-- /generated:config-fields -->

## Assets

<!-- generated:config-assets -->
No assets are declared.
<!-- /generated:config-assets -->

## Secrets

<!-- generated:config-secrets -->
No secrets are declared.
<!-- /generated:config-secrets -->

## Environment

<!-- generated:config-env -->
| Variable | Type | Description |
|---|---|---|
| `DISPLAY` | string | Read on Linux to tell whether an X display is available for capture. |
| `WAYLAND_DISPLAY` | string | Read on Linux to detect Wayland, which can block silent capture. |
<!-- /generated:config-env -->

## Versions

<!-- generated:config-versions -->
- Schema 1 (transform): Adopt config.schema.json; capture.py and click.py read their defaults from settings, and a data-only companion gains config/settings.json.
- Schema 2 (layout): Adopt layout.json: the companion follows one tree with a description on every node; captures keep their folders, the OCR intermediate moves to the machine-local root, and the placeholder goes.
<!-- /generated:config-versions -->
