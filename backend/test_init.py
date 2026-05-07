from services.ai_config import init_ai
try:
    init_ai()
    print("Success")
except Exception as e:
    import traceback
    traceback.print_exc()
