# CLI contract + element JSON schema

The agent-facing contract. All coordinates are **physical pixels**; `center` is already absolute
(screenshot-internal coord + region origin). Act only through a fresh identity check; never send
saved coordinates directly to an input API.

## `capture.py`, read the screen (default read-only)

```
python capture.py [options]
  --target       all | monitor:<idx> | window:"<title substr>" | hwnd:<int> | region:<l,t,w,h>
                 default: all  (whole virtual desktop)
  --layers       uia,ocr,vision   comma list (vision emits a not-bundled warning)
                 empty value: image-only capture; unsupported names fail before capture
  --ocr-engine   auto | winocr | rapidocr   (auto: Windows with winocr+Pillow -> winocr; otherwise -> rapidocr)
  --max-depth    UIA descent cap
  --clickable-only   keep only interactive elements
  --capture-id   new capture id ([a-z0-9][a-z0-9-]*), or a new folder directly beneath captures/
                 default: <utc yyyymmdd-hhmmss>-<8 hex>; --out-dir is an alias
  --allow-full-screen-fallback  explicitly allow invalid narrow targets to resolve to all
  --annotate     true|false   write Set-of-Mark PNG (needs Pillow)
  --summary-n    stdout summary rows (largest-area first)
  --json-stdout  also dump the full element list to stdout (default: only summary + paths)
```

A flag passed on one call wins for that call. `--layers`, `--ocr-engine`, `--max-depth`, `--annotate`
and `--summary-n` otherwise take the companion's `settings /capture` values; their defaults and
meanings are in [CONFIG.md](../../../CONFIG.md). An invalid companion setting returns
`config_invalid` before capture.

stdout (summary + artifact paths):

```json
{
  "ok": true,
  "backend": "mss|gdi",
  "dpi_awareness": "per_monitor_v2",
  "screenshot": "<abs>/screen.png",
  "annotated": "<abs>/annotated.png | null",
  "elements_json": "<abs>/elements.json",
  "capture_manifest": "<abs>/capture.json",
  "capture_id": "20261204-153012-1a2b3c4d",
  "capture": {"schema_version": 2, "captured_at": "Unix seconds",
              "requested_target": "window:<title>", "resolved_target": {"kind": "window"},
              "fallback_used": false},
  "monitor": {"index": 1, "origin": [0,0], "scale": 1.5, "physical_size": [2560,1600]},
  "counts": {"total": 142, "uia": 120, "ocr": 18, "vision": 0, "clickable": 63},
  "warnings": ["..."],
  "elements_summary": [ /* first summary-n elements, schema below */ ]
}
```

`ok:false` cases carry an `error` code: `invalid_target`, `target_not_found`,
`artifact_store_unavailable`, `dpi_awareness_unverified`, `capture_failed`,
`window_discovery_incomplete`, or
`no_interactive_desktop` (locked / Session-0).
Incomplete window enumeration or title retrieval returns `window_discovery_incomplete` before
capture; an explicit full-screen fallback does not override a failed discovery.
Invalid narrow targets do not take a screenshot. A vanished or changed window fails capture even
when full-screen fallback was allowed at initial target resolution. Black/occluded
captures still return `ok:true` but with a `capture: image is ~NN% black ...` warning, never a silent
blank.

## Element JSON schema (each element)

```json
{
  "id": 30,
  "type": "button|text|edit|menuitem|checkbox|list|pane|window|...",
  "label": "Seven",
  "name": "Seven",
  "automation_id": "num7Button",
  "class_name": "Button",
  "source": "uia|ocr|vision",
  "bbox": [x, y, w, h],
  "rect": [left, top, right, bottom],
  "center": [cx, cy],
  "enabled": true,
  "offscreen": false,
  "clickable": true,
  "patterns": ["Invoke"],
  "confidence": 1.0,
  "monitor": 1,
  "scale": 1.5,
  "origin": [0, 0],
  "captured_at": "Unix seconds",
  "capture_rect": [left, top, right, bottom],
  "identity": {"runtime_id": ["UIA integers"], "window_runtime_id": ["UIA integers"],
               "window": {"hwnd": "integer", "pid": "integer",
                          "process_started": "Windows creation FILETIME", "rect": [l,t,r,b]}}
}
```

- `monitor` and `scale` describe the one monitor fully containing an element's physical rectangle.
  They are null, with a warning, for spanning, overlapping, partially outside or unknown geometry.
  Capture-wide monitor fields use the capture rectangle; `origin` remains the capture origin.
- `captured_at` records completion of the selected frame grab, after private output verification
  and after any retry. It does not include preflight time in the frame's action age.
- `identity` is null when strong window/process/UIA identity is unavailable. Such elements are
  readable but cannot authorize an action.
- `enabled` or `offscreen` is null when its UIA property query fails. Availability is then
  unverified, `confidence` is null, and the capture reports a warning. Such records cannot
  authorize actions. Unknown visibility does not suppress OCR. A failed bounds query omits
  that node with a warning while readable descendants are still collected.
- `source` distinguishes `uia` (structured data, confidence 1.0 when availability is verified),
  `ocr` (text only, engine confidence), and `vision` (optional backend, off by default).
- `ids` are assigned largest-area-first and are stable within a single capture; the Set-of-Mark
  `annotated.png` uses the same ids.
- OCR uses a private cropped/masked image in the machine-local `ocr-input` node excluding named UIA Text rectangles.
  Window/pane/AutomationId-only records do not count as text coverage. Crop offsets are translated
  into absolute physical coordinates. Duplicate OCR label/rectangle pairs are merged; fusion
  discards overlap (IoU > 0.10) only against the same proven text rectangles.

## `click.py`, opt-in click

```
python click.py --elements-json <path> --id <N>
  --button left|right|middle     default left
  --double                       double-click
  --dry-run | --confirm          DEFAULT dry-run (preview only)
  --method auto|invoke|coord     default auto: UIA Invoke/Toggle/Select first, physical coord fallback
```

stdout: `{"ok":true,"acted":false,"dry_run":true,"method":"preview","target":{id,label,center,...}}`
On `--confirm`: `method` becomes `invoke:Invoke` (coordinate-free) or `coord` (physical), `acted:true`.
Disabled, offscreen or unknown-availability elements are refused. Every method requires unchanged
window/process creation identity, UIA runtime IDs, properties, geometry and scope, and a capture age
from 0 up to `settings /click/max_capture_age_seconds` (60 by default, [CONFIG.md](../../../CONFIG.md)).
`--confirm` reads that bound from the companion first and returns `config_invalid` when it cannot.
Coordinate fallback also requires the current control under the newly computed center to match.
`recapture_required` always means zero dispatch; `action_outcome_unknown` reports `acted:null`
because the provider failed after dispatch began. Never automatically retry that outcome.
Right/middle/double actions use verified coordinates; `--method invoke` rejects these combinations.

## `probe.py`, environment self-check

`{platform, dpi_awareness, is_wayland, admin, interactive_desktop, libs{...}, monitors[...],
capabilities{screenshot, uia_elements, ocr, annotate, click_physical, click_invoke, vision_backend},
notes[...]}`, run it first to know which capabilities the host can actually deliver.
If physical coordinates cannot be verified, the probe returns `ok:false`, `coordinate_error`,
an empty monitor list and disabled capture/action capabilities, with exit code 1.

## First capture and safe checks

Select an existing private companion with `SCREEN_VISION_CONFIG`, or clone it as the proven
sibling `screen-vision-config`; there is no home fallback, and `SCREEN_VISION_DATA_DIR` is refused.
`--capture-id` must name a new capture; it cannot reuse an existing folder, even if empty. Capture
creates the folder exclusively. Every capture checks its concrete output paths (each owned by a
node of [layout.json](../../../layout.json)) before reading pixels.

Mandatory artifact write failures return nonzero `ok:false`, `error:artifact_write_failed`, the
intended `artifact` path and the original error detail. Complete JSON is staged before publication;
partial outputs may remain for inspection, but no successful `capture.json` is published on failure.
`capture.json` stores the same receipt as stdout, with `capture_id` and its file paths relative to
the capture folder (captures before release 2.0.0 stored absolute paths).

Atomic JSON writes stage `capture.json.tmp` and `elements.json.tmp` beside their final
artifacts. Successful replacement consumes staging. Failed writes or replacement may
leave staging bytes; they do not constitute successful captures. Wait for the writer
to stop, reconcile the failure receipt, then retry with a new capture id. Each stored file
is a node of [layout.json](../../../layout.json); retention is in [DATA.md](../../../DATA.md).
