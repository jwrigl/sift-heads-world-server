"""Pydantic model for the Sift Heads World save-state schema.

Derived from decompiled AS2 (frame_27's `_root.x = Number(_root.x)` coercion list
after `loadVariablesNum(".../load.php?submit=1", 0, "POST")`, cross-checked against
frame_42's trace() dump for submit=2, which confirmed the same field set plus `user_id`).
"""

from typing import Annotated

from pydantic import BeforeValidator, create_model


def _coerce_int(v):
    """AS2 sends unset numeric fields as '' or the literal string 'NaN'
    (Number(undefined) stringified), instead of omitting them."""
    if isinstance(v, int):
        return v
    if isinstance(v, str):
        v = v.strip()
        if v == "" or v.lower() in ("nan", "undefined"):
            return 0
        try:
            return int(float(v))
        except ValueError:
            return 0
    return 0


LenientInt = Annotated[int, BeforeValidator(_coerce_int)]

_NAMED_FIELDS = {
    # identity / login
    "user_id": (str, ""),
    "reaction": (str, "Success"),  # DefineSprite_738/frame_50 gates login on this
    # signup-flow echo fields (harmless to include on load.php too)
    "errors_nb": (LenientInt, 0),
    "error_1": (str, ""),
    "error_2": (str, ""),
    "error_3": (str, ""),
    "error_4": (str, ""),
    "restart_frame": (LenientInt, 2),
    # core progress
    "energy": (LenientInt, 100),
    "checkpoint_lvl": (LenientInt, 0),
    "bonus_unlocked": (LenientInt, 0),
    "airport_unlocked": (LenientInt, 0),
    "chicago_unlocked": (LenientInt, 0),
    "palermo_unlocked": (LenientInt, 0),
    "shanghai_unlocked": (LenientInt, 0),
    "tokyo_unlocked": (LenientInt, 0),
    "stpetersburg_unlocked": (LenientInt, 0),
    "cash": (LenientInt, 0),
    "wp": (LenientInt, 0),
    "clothes": (LenientInt, 0),
    "perso": (LenientInt, 0),
    "act_playing": (LenientInt, 1),
}

_GENERATED_FIELDS = {}
for i in range(1, 21):
    _GENERATED_FIELDS[f"ob_{i}"] = (LenientInt, 0)
for i in range(1, 11):
    _GENERATED_FIELDS[f"ob_11_{i}"] = (LenientInt, 0)
    _GENERATED_FIELDS[f"ob_20_{i}"] = (LenientInt, 0)
for i in range(1, 15):
    _GENERATED_FIELDS[f"wp_{i}"] = (LenientInt, 0)
    _GENERATED_FIELDS[f"wp_ammo_{i}"] = (LenientInt, 0)
    _GENERATED_FIELDS[f"wp_mag_{i}"] = (LenientInt, 0)
for i in range(1, 11):
    _GENERATED_FIELDS[f"item_{i}"] = (LenientInt, 0)

SaveState = create_model("SaveState", **_NAMED_FIELDS, **_GENERATED_FIELDS)
