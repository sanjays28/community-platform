"""Brand for templates, emails and PDFs (ADR-0005).

The product name is never written in code: it comes from config/.
"""

from __future__ import annotations

from app.core.config_loader import Brand, get_config

BRAND_NAME_PLACEHOLDER = "{{brand_name}}"


def get_brand(society_id: str | None = None) -> Brand:
    """The brand for the platform.

    `society_id` is reserved for partner white label (wave 2 or 3) and is not used yet.
    """
    return get_config().brand


def fill_brand_template(text: str, brand: Brand | None = None) -> str:
    """Fill {{brand_name}} in a message template from the loader.

    Other placeholders are left for their own service.
    """
    return text.replace(BRAND_NAME_PLACEHOLDER, (brand or get_brand()).product.name)
