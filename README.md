# screen-vision

Capture a desktop window and read UI elements with physical-pixel coordinates through accessibility data and OCR. Verified actions are optional.

[![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-orange?style=flat)](https://docs.anthropic.com/en/docs/claude-code)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Accessibility-first](https://img.shields.io/badge/Reads-UIA%20%2B%20OCR-green?style=flat)](skills/screen-vision/reference/backends.md)
[![Read-only default](https://img.shields.io/badge/Click-opt--in%20%2F%20dry--run-green?style=flat)](skills/screen-vision/reference/schema.md)
[![Languages](https://img.shields.io/badge/Languages-EN%20%2F%20CN-blue?style=flat)](#languages)
[![Roadmap](https://img.shields.io/badge/Roadmap-v0.1.1-purple?style=flat)](ROADMAP.md)
[![Built with skill-smith](https://img.shields.io/badge/Built%20with-skill--smith-blueviolet?style=flat)](https://github.com/DaizeDong/skill-smith)

[English](README.md) | [中文版](README_CN.md)

---

## Design Philosophy

The accessibility tree exposes names, states and geometry for controls that participate in
Windows UI Automation. Reading that structure avoids estimating those properties from pixels.
OCR fills the uncovered text regions; it does not turn an OCR box into verified action authority.
Custom-drawn controls and incomplete accessibility trees remain explicit limits.

Coordinates are useful only in the right context. The tool verifies effective DPI awareness,
records the owning process and window, and re-resolves the saved UIA identity before an action.
This can require a new capture after a layout change or after the capture expires. Refusing a
stale target is preferable to applying an action to a different control.

Capture and action are separate commands. Capture first checks that its destination is the configured private companion because
screen pixels can contain personal data; action defaults to a dry run and needs explicit confirmation.
Synthetic checks exercise those decisions. Native input, monitor scaling and platform permissions
require their own desktop acceptance.

[Read the full design philosophy](PHILOSOPHY.md).

## Scope

This CLI skill performs one capture/parse/return invocation without a resident
MCP server. Its three commands are:

- `probe.py`: report DPI, monitor geometry and available backends.
- `capture.py`: write a screenshot and structured elements with physical-pixel
  coordinates, plus optional Set-of-Mark annotation.
- `click.py`: preview or explicitly execute an action by element ID, preferring
  UIA `Invoke` and allowing a verified physical fallback.

Use it for desktop, native, Win32, WinUI, Electron, game and remote-desktop
windows. Use Playwright for web DOM access and image tools for image creation or
editing.

Windows capture has a stdlib GDI/PNG path. Verified actions require fresh Windows UIA identity
through `uiautomation`. WinOCR image OCR requires both `winocr` and `Pillow`; RapidOCR is the
alternative OCR path. `Pillow` also provides annotation.

## Install

```
/plugin install github:DaizeDong/screen-vision
```

Or clone manually:

```bash
git clone https://github.com/DaizeDong/screen-vision.git ~/.claude/plugins/screen-vision
```

Companion storage checks come from the `fleet_guards` package. Clone
[fleet-guards](https://github.com/DaizeDong/fleet-guards), record it with
`git config --global fleet.guards <checkout>`, then run `pip install -e "$(git config --get fleet.guards)"`.
Contributors also run `git config core.hooksPath .githooks` so commits and pushes go through the
privacy hooks.

Recommended backends (optional, the tool degrades without them):

```bash
pip install uiautomation mss pillow            # elements + fast capture + annotation
pip install winocr pillow                      # OCR (Windows-native, Pillow required), or:
pip install rapidocr-onnxruntime               # OCR (cross-platform)
```

## Config

Select an existing private companion with `SCREEN_VISION_CONFIG`, or its exact
`data/` directory with `SCREEN_VISION_DATA_DIR`. Storage
selection goes through the fleet_guards resolver: DATA_DIR, CONFIG, then a proven sibling
`screen-vision-config`. Clear inherited
DATA_DIR before switching CONFIG. Installation can remain uninitialized.

Capture checks paths only: the data directory must exist outside this worktree and
every artifact must be a declared leaf. Each run uses a new directory directly beneath
`data/captures/`. [DATA.md](DATA.md) defines initialization, output admission and
recovery of failed JSON staging.

## Quick start

> "Use screen-vision to read the buttons on screen and click Save."

```bash
python skills/screen-vision/scripts/probe.py
python skills/screen-vision/scripts/capture.py --target 'window:Calculator' --clickable-only
python skills/screen-vision/scripts/click.py --elements-json <path> --id 30            # dry-run
python skills/screen-vision/scripts/click.py --elements-json <path> --id 30 --confirm  # actuate
```

## How to invoke

Trigger words: *take a screenshot and read the buttons, what UI elements are on screen, find the X
button and give coordinates, click the OK button in this desktop app, read the screen, GUI automation
beyond the browser.*

## Capture output and action validation

Each run writes `screen.png`, optional `annotated.png`, `elements.json`, and `capture.json`.
The manifest records requested and resolved scope, capture time and artifact paths.

A narrow target that is invalid or missing returns an error without a screenshot. Scope expands
only with `--allow-full-screen-fallback`, and that choice is recorded in the manifest.
Title discovery must finish successfully for every visible window; incomplete enumeration,
failed title reads or changed titles reject discovery before a match can be selected.

All action methods re-resolve the saved UIA runtime identity inside its owning window and verify
process creation time, element properties and geometry. Captures expire for action after 60 seconds.
Coordinate fallback also checks the current hit target. OCR-only or old records cannot authorize a
click. `recapture_required` means inspect and capture again; `action_outcome_unknown` means inspect
the application result before retrying. Dry-run remains the default and does not touch UIA.

## Limitations

- The implementation is **Windows-first**. macOS uses the native Screen Recording permission
  preflight, then MSS geometry; it does not require X11 environment variables. Linux uses display
  session variables and MSS. Native macOS/Linux capture and OCR still require live acceptance.
  Their accessibility layers (atomacos / AT-SPI) are not wired. Wayland can block silent capture.
- UIA blind spots (Chromium/Electron without `--force-renderer-accessibility`, Qt, Canvas, games)
  need the OCR fallback; the heavy vision backend (OmniParser / grounding VLM) is a deferred,
  user-supplied stub (AGPL weights are not bundled, see [backends](skills/screen-vision/reference/backends.md)).
- Reading an elevated (UAC) window requires running Python elevated too.

## Acknowledgements and Citation

Built with [skill-smith](https://github.com/DaizeDong/skill-smith) v0.2.0. The scaffold and conformance checks come from skill-smith (MIT); screen-vision keeps its own [LICENSE](LICENSE). To cite screen-vision, use [CITATION.cff](CITATION.cff) ("Cite this repository" on GitHub).

## Languages

English (`README.md`, authoritative) · 中文 (`README_CN.md`)

## Roadmap · Contributing · License

See [ROADMAP.md](ROADMAP.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [LICENSE](LICENSE) (MIT).
