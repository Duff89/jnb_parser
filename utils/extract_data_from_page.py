from selectolax.parser import HTMLParser

from core.models import Style, StartLinkData, Size, Wide
from utils.filter_images import detect_images
import html_selectors


def extract_data(url: str, html: str) -> StartLinkData:
    tree = HTMLParser(html)

    # ---------------- NAME ----------------
    name_node = tree.css_first(html_selectors.PRODUCT_NAME)
    name = name_node.text(strip=True) if name_node else None

    # ---------------- PRICE ----------------
    price_node = tree.css_first(html_selectors.PRODUCT_PRICE)
    price = price_node.attributes.get("content") if price_node else None

    old_price_node = tree.css_first(html_selectors.PRODUCT_PRICE_BEFORE_DISCOUNT)
    old_price = old_price_node.attributes.get("content") if old_price_node else None

    # ---------------- IMAGES ----------------
    images = [
        src
        for img in tree.css(html_selectors.PRODUCT_IMAGES)
        if (src := img.attributes.get("src"))
        and detect_images(src)
    ]

    # ---------------- STYLES ----------------
    styles = []
    selected_style_id = None

    for btn in tree.css(html_selectors.PRODUCT_STYLES):
        attrs = btn.attributes

        el = btn.css_first(".selected-assistive-text")
        selected = el is not None and "selected" in el.text()

        style_id = attrs.get("aria-describedby")

        if "selectable" not in attrs.get("class", ""):
            continue

        if "out of stock" in attrs.get("aria-label", "").lower():
            continue

        if selected:
            selected_style_id = style_id

        styles.append(
            Style(
                title=attrs.get("data-variation-value"),
                style_id=style_id,
                variant_id=attrs.get("data-variantid"),
                selected=selected,
            )
        )

    # ---------------- SIZES ----------------
    sizes = []

    for size in tree.css(html_selectors.PRODUCT_SIZES):
        attrs = size.attributes
        aria = attrs.get("aria-label", "").lower()

        sizes.append(
            Size(
                title=attrs.get("title"),
                has_stock="out of stock" not in aria
            )
        )

    # ---------------- WIDES ----------------
    wides = []
    selected_wide_id = None

    for wide in tree.css(html_selectors.PRODUCT_WIDES):
        attrs = wide.attributes

        el = wide.css_first(".selected-assistive-text")
        selected = el is not None and "selected" in el.text()

        wide_id = attrs.get("aria-describedby")

        # UI-фильтр (как ты и хотел)
        if "selectable" not in attrs.get("class", ""):
            continue

        if "out of stock" in attrs.get("aria-label", "").lower():
            continue

        if selected:
            selected_wide_id = wide_id

        wides.append(
            Wide(
                title=attrs.get("title"),
                selected=selected,
                has_stock="out of stock" not in attrs.get("aria-label", "").lower(),
            )
        )

    # ---------------- PID ----------------
    wrapper = tree.css_first(".product-wrapper")
    pid = wrapper.attributes.get("data-pid") if wrapper else None

    return StartLinkData(
        url=url,
        pid=pid,
        name=name,
        price=price,
        old_price=old_price,
        images=images,
        styles=styles,
        selected_style_id=selected_style_id,
        sizes=sizes,
        wides=wides,
        selected_wide_id=selected_wide_id,
    )