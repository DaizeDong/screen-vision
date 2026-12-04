# Changelog

All notable changes to this project are documented here (Keep a Changelog style).

## [2.0.2] - 2026-12-04

### Fixed

- Refreshed the vendored config loader and CLI from skill-smith v4.2.1: `config_cli.py migrate` accepts a `*` pattern in the last segment of a `data_moves` source, and the loader marks nodes under a pinned data node so a pinned config document passes the config check.

## [2.0.1] - 2026-12-04

### Fixed
- `SCREEN_VISION_DATA_DIR` is refused with a rename instruction to `SCREEN_VISION_CONFIG`, as schema 2 requires; the vendored `skill_config.py` no longer honours it.

### Added
- `config_cli.py migrate --inventory-local` records this machine's untracked companion and machine-local files (path, size, sha256, never values) in `.git/skill-migrate/`; `--apply` also writes `plan.json`, pre-images and a progress log there; `--apply --local-only` moves the recorded files after another machine pulls a migrated companion; `--finish` deletes the workspace.

## [2.0.0] - 2026-12-04

### Changed

- The companion follows `layout.json`, one tree with a description on every node; `storage.contract.json` is gone. Code asks for a node by address through `fleet_guards.runtime.layout`.
- Captures are `data/captures/<id>/` units (frame, elements, receipt, optional annotation). New ids are the UTC time plus a random suffix; `--capture-id` names one (`--out-dir` stays as an alias). Older `run-<hex>` folders keep their paths.
- The masked OCR input moves to the machine-local root (`ocr-input` node) and is never versioned.
- The stored `capture.json` names its files relative to the capture folder and records `capture_id`; stdout keeps absolute paths.
- `SCREEN_VISION_DATA_DIR` is refused; point `SCREEN_VISION_CONFIG` at the companion root.
- Vendored config loader v2.

### Upgrade

Config schema 2. Run `config_cli.py migrate`, then `--apply`, regenerate the companion README with skill-smith's `companion_readme.py`, and commit in the companion.

## [1.1.2] - 2026-12-02

### Added

- Simplified Chinese copies of the reader documents: README_CN.md, PHILOSOPHY_CN.md and DATA_CN.md, each with an English and Simplified Chinese switcher at the top. `.skill-profile.json` records `creator_language` as `zh-CN` and pairs PHILOSOPHY.md and DATA.md.

### Changed

- README install and documentation lists are generated blocks, rendered in both languages.

## [1.1.1] - 2026-12-02

### Fixed

- The vendored configuration loader reads binary secret files without failing, and the `migrate` undo command removes moved directories recursively.

## [1.1.0] - 2026-12-02

### Added

- `config.schema.json` defines the settings the skill reads: `settings /capture` (layers, OCR engine, UIA depth, annotation, summary size) and `settings /click/max_capture_age_seconds`. A flag passed on one call still wins for that call.
- `CONFIG.md`, generated from the schema, the storage contract and the migrations, and a vendored loader and owner CLI (`skills/screen-vision/scripts/config_cli.py`: `where`, `init`, `set`, `unset`, `show`, `doctor`, `migrate`).
- Migration `0 -> 1` stamps a data-only companion and gives it `config/settings.json`; run `config_cli.py migrate`, then `migrate --apply --previous-release <installed release>` and commit in the companion.

### Changed

- `capture.py` and `click.py --confirm` load and validate the companion configuration first; an invalid or unmigrated companion returns `config_invalid`. Defaults are unchanged.
- `jsonschema>=4.17` is now required.
- The selection record is `.skill-profile.json`; `config.contract.json` is removed. The README carries the generated badge row.

## [1.0.1] - 2026-12-02

### Changed
- SKILL.md states each design rule as a short imperative and links PHILOSOPHY.md for the reasons and rejected alternatives.
- The README links the design philosophy, private storage guide and roadmap; storage setup, admission checks, retention and failed-capture recovery are in DATA.md.

## [1.0.0] - 2026-12-01

Changes since `a487204`; earlier history is in git.

### Changed
- An invalid, missing or ambiguous narrow target (`window:`, `hwnd:`, `monitor:`, `region:`) returns an error without a screenshot. Full-screen fallback happens only with `--allow-full-screen-fallback`, and `capture.json` records both the requested and the resolved scope.
- Window title discovery must read every visible window's title completely; an incomplete or changing enumeration rejects the match.
- Capture and click require verified per-monitor DPI awareness and stop with `dpi_awareness_unverified` otherwise.
- OCR runs on a cropped, masked `ocr-input.png` that excludes named UIA Text rectangles, and is skipped when UIA covers the captured region.
- Every action re-resolves the saved UIA runtime identity in its owning window and checks process creation time, element properties and geometry. Captures older than 60 seconds return `recapture_required`; an uncertain dispatch returns `action_outcome_unknown`. OCR-only records cannot authorize an action, and a physical fallback also checks the current hit target.
- Captures are written only to `data/captures/<new run>/` of a private companion, resolved by `fleet_guards` from `SCREEN_VISION_DATA_DIR`, `SCREEN_VISION_CONFIG` or a sibling `screen-vision-config` clone. Missing storage fails before any pixel is read; there is no in-repo or temporary-directory output.
- `probe.py` separates installed backends from session readiness, returns nonzero when physical coordinates cannot be verified, and reports a GPU query timeout as unknown instead of absent.

### Removed
- The `SCREEN_VISION_CONFIG_DIR` alias.
- The implicit full-screen fallback for a malformed or missing target.
- Default output under the system temporary directory; capture needs a configured private companion.

## [0.1.1] - 2026-06-25
### Added
- `pure_ops.compute_ocr_regions()`, region-targeted OCR pre-filter (ARCH 1.5): split the captured
  region into UIA-empty sub-rects so OCR never blind-runs over the whole frame.
- `pure_ops.capture_with_retry()`, black-screen auto-retry (ARCH 1.3): re-grab a near-black frame,
  bounded by `max_attempts`.
- `capture.py` now wires both: black-frame re-grab on the L1 path, and OCR is skipped entirely when
  UIA already covers the captured region.
### Fixed
- `capture.py` malformed `--target` (e.g. `region:1,2,3`, `monitor:abc`, `hwnd:xyz`, zero/negative
  region) no longer raises an uncaught `ValueError` traceback; it degrades to full-screen with a
  warning and still emits ok JSON (exit 0), honoring the "never hard-crash" contract.
- Docs: `click.py` quickstart example now includes the required `--elements-json <path>` argument.

## [0.1.0] - 2026-06-25
### Added
- Initial release: accessibility-first desktop screen-vision skill (Windows-first).
- `capture.py`, DPI-aware screenshot + UIA element tree + OCR + IoU fusion → Set-of-Mark PNG and
  physical-pixel element JSON (read-only by default).
- `click.py`, opt-in, dry-run-by-default click by element id; UIA `Invoke`/`Toggle`/`Select` first,
  ctypes physical click fallback.
- `probe.py`, environment/capability self-check (DPI, monitors, backends).
- `_common.py`, stdlib-only floor: Per-Monitor-V2 arming, pure-ctypes GDI capture, stdlib PNG
  writer, monitor enumeration, ctypes click, capability probe.
- `tests/run_gate.py`, program-judgeable eval gate (8 checks; closed-loop click verified on
  Calculator: "7"×2 → display "77").
- Bilingual philosophy-first docs; reference shards `schema.md` + `backends.md`.
