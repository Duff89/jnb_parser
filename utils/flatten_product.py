from core.models import StartLinkData
from utils.build_url import build_url


def flatten_products(products: list[StartLinkData]) -> list[dict]:
    rows = []
    seen = set()

    for data in products:
        available_wides = [w for w in data.wides if w.has_stock]
        available_styles = data.styles

        for style in available_styles:
            for wide in available_wides:
                for size in data.sizes:

                    key = (
                        data.pid,
                        style.style_id,
                        wide.title,
                        size.title,
                    )

                    if key in seen:
                        continue

                    seen.add(key)

                    row = {
                        "url": build_url(data, style.style_id, wide.title),
                        "pid": data.pid,
                        "name": data.name,
                        "price": data.price,
                        "old_price": data.old_price,

                        "style": style.title,
                        "style_id": style.style_id,
                        "variant_id": style.variant_id,

                        "wide": wide.title,
                        "size": size.title,
                        "has_stock": size.has_stock,
                    }

                    rows.append(row)

    return rows