from constants import DOMAIN
from core.models import StartLinkData


def build_url(data: StartLinkData, style, wide) -> str:
    return (f"{DOMAIN}/pd/{data.pid}.html"
            f"?dwvar_{data.pid}_style={style}"
            f"&dwvar_{data.pid}_width={wide}")
