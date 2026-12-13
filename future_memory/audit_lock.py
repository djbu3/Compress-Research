"""Abort on a stale anonymous review after regeneration."""
from lib9 import *
import hashlib
def require_masks(*paths):
    expected=read('natural/mask_digests.json')
    for p in paths:
        if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=expected[p]:
            raise ValueError(f'{p} changed. Blindly re-review affected items before using any saved decisions.')
