def detect_images(url: str) -> bool:
    """If image is not link - it's animation"""
    return "http" in url