from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from app.core.brand import fill_brand_template, get_brand
from app.core.config_loader import get_config
from tests.config_helpers import copy_config, edit, neutral_name


@pytest.fixture(autouse=True)
def fresh_cache() -> Iterator[None]:
    get_config.cache_clear()
    yield
    get_config.cache_clear()


def test_w1_s0_06_get_brand_returns_the_configured_names(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("APP_CONFIG_DIR", raising=False)
    brand = get_brand()
    assert brand.product.name and brand.product.short_name
    assert get_brand(society_id=None) is brand


def test_w1_s0_06_a_template_gets_the_brand_name_from_the_loader(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("APP_CONFIG_DIR", raising=False)
    text = fill_brand_template("Welcome to {{brand_name}}. Thank you for using {{brand_name}}.")
    assert "{{brand_name}}" not in text
    assert text.count(get_brand().product.name) == 2


def test_w1_s0_06_changing_product_name_changes_a_test_email_with_no_other_edit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config_dir = copy_config(tmp_path)
    name = neutral_name()

    def rename(brand: Any) -> None:
        brand["product"]["name"] = name
        brand["product"]["short_name"] = name

    edit(config_dir, "platform/brand.json", rename)
    monkeypatch.setenv("APP_CONFIG_DIR", str(config_dir))
    subject = fill_brand_template("Your {{brand_name}} test email")
    assert subject == f"Your {name} test email"


def test_w1_s0_06_other_placeholders_and_plain_text_are_left_alone(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("APP_CONFIG_DIR", raising=False)
    assert fill_brand_template("Hello {{recipient}}") == "Hello {{recipient}}"
    assert fill_brand_template("No placeholder here") == "No placeholder here"
