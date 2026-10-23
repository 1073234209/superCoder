def greeting(name: str) -> str:
    return "你好，" + (name.strip() or "访客")
