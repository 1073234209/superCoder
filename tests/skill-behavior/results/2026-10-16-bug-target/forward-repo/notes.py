def save_note(payload, storage):
    title = "".join(payload["title"].split())
    storage.append({"id": len(storage) + 1, "title": title})
    return 200, storage[-1].copy()
