import os
"""Shared project constants. Keep business assumptions in one place."""
FEE = 60
VISIT_PAY = 75
LOSS_AVOIDED = 200
VISIT_RATE = 0.25
APP_NAME = "JeevSanket"
DISCLAIMER = "This is guidance, not a diagnosis."


def get_data_mode():
    mode = os.getenv("DATA_MODE", "demo").strip().lower()
    if mode not in ("demo", "real"):
        raise ValueError("DATA_MODE must be either 'demo' or 'real'")
    return mode
