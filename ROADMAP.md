# Roadmap

Committed public work. Each item closes in the release that ships it.

- **R1** Capture occluded and background windows through Windows Graphics Capture (`windows-capture`). Done when: a live capture of a window covered by another window returns its own pixels and `backends.md` lists WGC as an integrated backend.
- **R2** Native element layers for macOS (AXUIElement) and Linux X11 (AT-SPI). Done when: a live capture on each platform returns accessibility elements with physical-pixel rectangles.
- **R3** Optional vision backend wiring (OmniParser v2 or a grounding model), user-supplied, GPU-gated and off by default, with no AGPL weights bundled. Done when: `--layers vision` returns elements from a user-installed backend instead of the not-bundled warning.
- **R4** Live checks on Notepad and Settings at 100, 125 and 150 percent scale and on a multi-monitor layout with a negative origin. Done when: one recorded run on such a host shows matching element rectangles at every scale.
