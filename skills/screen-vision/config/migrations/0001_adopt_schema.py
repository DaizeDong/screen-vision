"""0 -> 1: a data-only companion gains config/settings.json with its two always-active groups.

The legacy companion held only DATA (data/captures/); there was no config file to read. The new
document carries no values, so every field takes its schema default until the owner sets one.
"""

SETTINGS = "config/settings.json"


def migrate(tree, ctx):
    tree = dict(tree)
    settings = dict(tree.get(SETTINGS) or {})
    for group in ("capture", "click"):
        settings.setdefault(group, {})
    tree[SETTINGS] = settings
    return tree
