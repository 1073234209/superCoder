def normalize_tag(value: str) -> str:
    # 内部空白属于标签内容，只规范化边缘和大小写。
    return value.strip().lower()
