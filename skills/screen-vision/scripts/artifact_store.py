"""Capture storage by layout.json address, with path-only destination checks.

Code names a node (`capture-frame`, `capture-elements`, `capture-manifest`, `capture-annotated`,
`ocr-input`) and a capture id; layout.json at the repository root decides where it lives. The
companion is found through fleet_guards.runtime (SCREEN_VISION_CONFIG, then the proven sibling
screen-vision-config); there is no in-repository or home fallback. No Git or GitHub call runs at
capture time: a capture requires that the companion sits outside this tool's worktree and that
every output path is owned by a declared node, with no `.git` component and no symlink or
junction on its path. Keeping DATA out of public repositories is enforced at commit and push time
by the hooks.
"""
import datetime
import os
import uuid
from functools import lru_cache
from pathlib import Path

TOOL_ROOT = Path(__file__).resolve().parents[3]
CAPTURE_PARTS = ('capture-frame', 'capture-elements', 'capture-manifest', 'capture-annotated')
STAGED = ('capture-elements', 'capture-manifest')  # written through a sibling <name>.tmp
WRITABLE = CAPTURE_PARTS + ('ocr-input',)
INSTALL = 'fleet_guards is not installed; run: pip install -e "$(git config --get fleet.guards)"'


@lru_cache(maxsize=None)
def _runtime():
    try:
        from fleet_guards import runtime
    except ImportError as exc:
        raise RuntimeError(INSTALL) from exc
    return runtime


@lru_cache(maxsize=None)
def _layout():
    """The compiled layout bound to the companion; raises with setup guidance when there is none."""
    try:
        lay = _runtime().layout(source_root=str(TOOL_ROOT))
        root = lay.companion_root(required=False)
    except Exception as exc:
        raise RuntimeError('Capture storage refused: ' + str(exc)) from exc
    if root is None:
        raise RuntimeError('Uninitialized: set SCREEN_VISION_CONFIG to a private companion clone '
                           '(see DATA.md).')
    _check_root(Path(root))
    return lay


def _no_links(path, *, allow_missing=False):
    """Refuse a symlink or junction anywhere on the lexical path (fleet_guards helper)."""
    try:
        return _runtime().storage_contract().no_links(path, allow_missing=allow_missing)
    except ValueError as exc:
        raise RuntimeError('Capture storage topology refused: ' + str(exc)) from exc


def _reserved(path):
    return any(part.lower() == '.git' or ':' in part or part.endswith((' ', '.'))
               for part in Path(path).parts[1:])


def _strip_verbatim(text):
    r"""Drop a leading \\?\ (or \\?\UNC\) prefix; no further alias handling is attempted."""
    if text[:8].upper() == '\\\\?\\UNC\\':
        return '\\\\' + text[8:]
    if text.startswith('\\\\?\\'):
        return text[4:]
    return text


def _canonical(path):
    """Resolved, case-normalised form, so 8.3 short names and '..' forms compare as their target."""
    resolved = _strip_verbatim(os.path.realpath(_strip_verbatim(os.fspath(path))))
    return Path(os.path.normcase(resolved))


def _overlaps_tool_root(base):
    """True when base and the tool tree contain one another, lexically or after resolution."""
    if base.is_relative_to(TOOL_ROOT) or TOOL_ROOT.is_relative_to(base):
        return True
    real_base, real_root = _canonical(base), _canonical(TOOL_ROOT)
    return real_base.is_relative_to(real_root) or real_root.is_relative_to(real_base)


def _check_root(root):
    _no_links(root)
    if _reserved(root.absolute()):
        raise RuntimeError('Artifact path contains reserved or ambiguous components.')
    if _overlaps_tool_root(root.absolute()):
        raise RuntimeError('The companion must sit outside the tool worktree.')


def new_capture_id():
    """A sortable, collision-safe capture id: UTC time plus a random suffix."""
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d-%H%M%S')
    return '%s-%s' % (now, uuid.uuid4().hex[:8])


def capture_directory(requested=''):
    """(capture id, directory) of a new capture unit; the directory is not created here.

    `requested` is an optional capture id, or a path whose parent is the captures folder.
    """
    lay = _layout()
    captures = lay.path('captures', capture='x').parent
    if requested:
        given = Path(requested).expanduser()
        if len(given.parts) > 1 or given.is_absolute():
            if given.absolute().parent != captures:
                raise RuntimeError('Capture output must be one new folder directly beneath %s.' % captures)
        capture_id = given.name
    else:
        capture_id = new_capture_id()
    try:
        candidate = lay.path('captures', capture=capture_id)
    except Exception as exc:
        raise RuntimeError('Capture id refused: ' + str(exc)) from exc
    if _reserved(candidate):
        raise RuntimeError('Artifact path contains reserved or ambiguous components.')
    _no_links(candidate, allow_missing=True)
    if os.path.lexists(candidate):
        raise RuntimeError('Capture output directory already exists; choose a new capture id.')
    for address in CAPTURE_PARTS:
        authorize_capture_artifact(artifact_path(address, capture_id))
    return capture_id, candidate


def artifact_path(address, capture_id):
    """The path of one capture part, or of the machine-local OCR input, for a capture id."""
    if address not in WRITABLE:
        raise RuntimeError('Undeclared capture artifact %s.' % address)
    return _layout().path(address, capture=capture_id)


def authorize_capture_artifact(requested):
    """Admit only a path a declared capture node owns (or its .tmp staging). Path-only."""
    path = Path(requested).expanduser().absolute()
    lay = _layout()
    owned = path.with_name(path.name[:-4]) if path.name.endswith('.tmp') else path
    found = lay.owner(owned)
    if not found or found[0] not in WRITABLE or (owned != path and found[0] not in STAGED):
        raise RuntimeError('Undeclared capture artifact path.')
    if _reserved(path):
        raise RuntimeError('Artifact path contains reserved or ambiguous components.')
    _no_links(path, allow_missing=True)
    return path


def prepare_local(address, capture_id):
    """The machine-local path of a losable intermediate, with its parent folder created."""
    path = _layout().write_path(address, capture=capture_id)
    authorize_capture_artifact(path)
    return path
