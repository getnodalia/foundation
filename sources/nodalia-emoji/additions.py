# SPDX-License-Identifier: OFL-1.1
"""Register newly designed masters here. Keys omit VS16. Keep ZWJ and modifiers."""
from signature import groups

custom = {}

def register(key, layers):
    k = key.replace("\ufe0f", "")
    if k not in groups or not layers or k in custom:
        raise ValueError(f"Unknown, empty or repeated emoji {k!r}")
    custom[k] = layers
