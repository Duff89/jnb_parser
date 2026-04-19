from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Size:
    title: str
    has_stock: bool


@dataclass
class Style:
    title: str  # GREY MATTER with INKWELL
    style_id: str  # M1080G14
    variant_id: str  # M1080G14-B-07
    selected: bool


@dataclass
class Wide:
    title: str
    selected: bool
    has_stock: bool


@dataclass
class StartLinkData:
    url: str
    pid: Optional[str]
    name: Optional[str]
    price: Optional[str]
    old_price: Optional[str]
    images: list[str] = field(default_factory=list)
    styles: list[Style] = field(default_factory=list)
    sizes: list[Size] = field(default_factory=list)
    wides: list[Wide] = field(default_factory=list)

    selected_style_id: Optional[str] = None
    selected_wide_id: Optional[str] = None


@dataclass
class ResponseData:
    url: str
    html: str
    status_code: Optional[int] = None