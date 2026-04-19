import re


def extract_pid_from_url(url: str) -> str | None:
    """Extract product_id (pid) from url"""
    match = re.search(r'/pd/[^/]+/([^/.]+)\.html', url)
    return match.group(1) if match else None
