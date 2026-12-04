# screen-vision Design Philosophy

<!-- generated:languages -->
**English** | [简体中文](PHILOSOPHY_CN.md)
<!-- /generated:languages -->

screen-vision optimizes for one thing: when an agent acts on a desktop control, it acts on the
control it meant, at the coordinate the screen actually uses. Reading the screen is the cheap part;
a confident wrong answer about what is there, or a click that lands on a different control, is the
expensive one. Every principle below trades some convenience or coverage for that.

## What It Will Not Trade Away

- An observation never authorizes an action. Acting needs a separate command, an explicit
  `--confirm`, and a fresh identity check of the target.
- A failed or partial observation is reported as failed or partial, never as an empty screen.
- Real screenshots and UI observations stay in a private companion, and the masked OCR input in the
  skill's machine-local root; none goes into this repository or a temporary directory.

## Boundaries

screen-vision captures a window or region, reads its UI elements with physical-pixel coordinates
and, on request, acts on one element by id. It covers native Win32 and WinUI apps, Electron, games
and remote desktops. A web page's DOM belongs to Playwright, which reads it directly instead of
through pixels. Image generation and editing are out of scope. Logins, payments, 2FA and
destructive confirmations stay with the human.

## Principles

### Accessibility Data First, OCR for the Rest

Windows UI Automation publishes names, control types, states and rectangles, so reading it avoids
estimating them from pixels, which shifts with themes, fonts and resolution. This follows the
hybrid UIA plus vision pattern of Microsoft UFO2. OCR runs only on the pixels outside named, visible
UIA Text rectangles: those rectangles are masked and cropped away, and an OCR box overlapping a UIA
box above IoU 0.10 is discarded. A container's name or AutomationId does not suppress OCR of its
interior, because it does not expose the text inside. Rejected alternative: pixel or template
matching as the primary path (the SikuliX style), which breaks on every theme, resolution or font
change and is kept as OCR fallback only.

### The Model Picks an Id, the Script Owns the Coordinate

Capture returns a Set-of-Mark image and an element list that share numeric ids, the OmniParser
pattern. The agent chooses an id; `click.py` re-resolves that element's saved UIA runtime identity
in its owning window and prefers coordinate-free `Invoke`, `Toggle`, `Select` and `Expand`
patterns. A physical click is a fallback that needs the same verified identity plus a matching
current hit test. Rejected alternative: letting the model emit raw x and y, which turns every
spatial estimate and every stale layout into a misplaced click.

### Coordinates Are Valid Only in a Verified DPI Context

Windows virtualizes coordinates for a process without per-monitor DPI awareness: screenshots come
back stretched and UIA rectangles can read `(0,0,0,0)`. No fixed offset corrects this when monitor
scales differ. The shared core attempts Per-Monitor-V2 setup on import, then queries the effective
awareness, and capture or actions proceed only in a verified per-monitor mode; otherwise they stop
with `dpi_awareness_unverified`. Rejected alternative: assuming the setup call succeeded, or
scaling coordinates by a measured factor.

### A Stale Target Is Refused, Not Guessed

Layouts move between capture and action. An action requires a capture younger than the owner's
configured bound (60 seconds by default, never more than 600) and an unchanged process creation time, window, UIA runtime identity, element properties and geometry.
Any mismatch returns `recapture_required`, and an uncertain dispatch returns
`action_outcome_unknown` so the agent inspects the application before retrying. OCR-only records
can be read but never authorize an action, because text in pixels carries no identity. Rejected
alternative: replaying a saved coordinate, which acts on whatever control now sits there.

### Observation and Action Are Separate Commands

`capture.py` never acts. `click.py` previews by default, needs `--confirm` to dispatch, and refuses
disabled or offscreen targets. Keeping them apart means an agent can look at anything without that
look ever becoming permission to press something. Rejected alternative: a combined
find-and-click call, which makes every read a potential write.

### Narrow Scope, Bounded Work

Screen pixels can contain passwords and tokens, so capture targets a window, monitor or region,
and an invalid narrow target is an error before any pixel is read; full screen needs the explicit
`--allow-full-screen-fallback`. The UIA walk is likewise scoped to the target window, depth-limited
and held to a 12-second budget, and a partial tree is reported as partial. Rejected alternatives:
silently widening a bad target to the full screen, and walking the tree from the desktop root,
which takes tens of seconds and returns mostly irrelevant controls.

### Unavailable Means Said Out Loud

Missing libraries, near-black or occluded frames, locked desktops (`no_interactive_desktop`),
Wayland restrictions and unverified DPI appear as warnings or errors in the JSON, and `probe.py`
separates installed backends from what the current session can actually do. A near-black frame is
re-grabbed once before it is reported. Rejected alternative: returning an empty element list, which
an agent reads as "nothing is there".

### A Standard-Library Floor, Optional Backends

Windows GDI capture and the PNG writer use only the standard library, so the skill observes
something on any Windows host. Faster capture, UIA elements, OCR and annotation come from optional
packages that are probed and reported when absent. Verified actions are the exception: they always
need `uiautomation`, because an action without identity is the failure this skill exists to
prevent. The heavy vision layer (OmniParser or a grounding model) is user-supplied and off by
default. Rejected alternative: bundling OmniParser's AGPL-3.0 detection weights, which would bind
the whole skill to that license and to a GPU.
