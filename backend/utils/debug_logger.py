from config import settings

def debug_log(step: str, message: str):
    if settings.DEBUG_MODE:
        print(f"[{step}] → {message}")
