def hash_content(data: str) -> str:
    h = 14695981039346656037

    prime = 1099511628211

    mask = 0xFFFFFFFFFFFFFFFF

    for byte in data.encode("utf-8"):
        h ^= byte
        h = (h * prime) & mask

    return format(h, "016x")