from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.core import config_loader
from app.core.config_loader import ConfigError, default_config_dir, get_config, load_config
from app.main import app
from tests.config_helpers import REAL_CONFIG_DIR, copy_config, edit, neutral_name


@pytest.fixture(autouse=True)
def fresh_cache() -> Iterator[None]:
    get_config.cache_clear()
    yield
    get_config.cache_clear()


def expect_problem(config_dir: Path, phrase: str) -> None:
    with pytest.raises(ConfigError) as caught:
        load_config(config_dir)
    assert phrase in "\n".join(caught.value.problems)


def test_w1_s0_06_loads_and_validates_the_real_config() -> None:
    config = load_config(REAL_CONFIG_DIR)
    assert len(config.features.features) > 10
    assert config.brand.product.name
    assert config.locales.default in config.locales.enabled


def test_w1_s0_06_default_folder_comes_from_the_code_location_not_the_working_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("APP_CONFIG_DIR", raising=False)
    monkeypatch.chdir(tmp_path)
    assert default_config_dir() == REAL_CONFIG_DIR
    assert load_config().brand.product.name


def test_w1_s0_06_app_config_dir_overrides_the_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_CONFIG_DIR", "/somewhere/else")
    assert default_config_dir() == Path("/somewhere/else")


def test_w1_s0_06_changing_product_name_changes_what_is_loaded(tmp_path: Path) -> None:
    config_dir = copy_config(tmp_path)
    name = neutral_name()

    def rename(brand: Any) -> None:
        brand["product"]["name"] = name
        brand["product"]["short_name"] = name

    edit(config_dir, "platform/brand.json", rename)
    assert load_config(config_dir).brand.product.name == name


def test_w1_s0_06_config_is_read_once_and_cached(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[int] = []
    real = config_loader.load_config

    def counting(directory: Path | None = None) -> Any:
        calls.append(1)
        return real(directory)

    monkeypatch.setattr(config_loader, "load_config", counting)
    first = get_config()
    assert get_config() is first
    assert len(calls) == 1


def test_w1_s0_06_a_missing_required_brand_field_is_refused(tmp_path: Path) -> None:
    config_dir = copy_config(tmp_path)
    edit(config_dir, "platform/brand.json", lambda b: b["product"].pop("name"))
    expect_problem(config_dir, "brand")


def test_w1_s0_06_an_unknown_field_is_refused(tmp_path: Path) -> None:
    config_dir = copy_config(tmp_path)
    edit(config_dir, "platform/plans.json", lambda p: p.update({"surprise": True}))
    expect_problem(config_dir, "plans")


def test_w1_s0_06_the_schema_and_comment_keys_are_accepted() -> None:
    assert load_config(REAL_CONFIG_DIR).features.comment is not None


def test_w1_s0_06_a_missing_folder_is_refused_with_a_clear_message(tmp_path: Path) -> None:
    with pytest.raises(ConfigError) as caught:
        load_config(tmp_path / "nowhere")
    assert "cannot read" in str(caught.value)


def test_w1_s0_06_a_default_language_that_is_not_enabled_is_refused(tmp_path: Path) -> None:
    config_dir = copy_config(tmp_path)

    def change(locales: Any) -> None:
        locales["enabled"] = ["en"]
        locales["default"] = "kn"

    edit(config_dir, "platform/locales.json", change)
    expect_problem(config_dir, "default kn is not enabled")


def test_w1_s0_06_a_duplicate_feature_key_is_refused(tmp_path: Path) -> None:
    config_dir = copy_config(tmp_path)
    edit(
        config_dir, "platform/features.json", lambda f: f["features"].append(dict(f["features"][0]))
    )
    expect_problem(config_dir, "duplicate key")


def test_w1_s0_06_a_feature_that_requires_an_unknown_feature_is_refused(tmp_path: Path) -> None:
    config_dir = copy_config(tmp_path)
    edit(
        config_dir,
        "platform/features.json",
        lambda f: f["features"][0]["requires"].append("zzz.unknown"),
    )
    expect_problem(config_dir, "requires unknown feature zzz.unknown")


def test_w1_s0_06_a_feature_dependency_cycle_is_refused(tmp_path: Path) -> None:
    config_dir = copy_config(tmp_path)

    def change(features: Any) -> None:
        a, b = [x for x in features["features"] if x["kind"] == "capability"][:2]
        a["requires"] = [b["key"]]
        b["requires"] = [a["key"]]

    edit(config_dir, "platform/features.json", change)
    expect_problem(config_dir, "dependency cycle")


def test_w1_s0_06_the_plt_module_cannot_be_a_switchable_feature(tmp_path: Path) -> None:
    config_dir = copy_config(tmp_path)

    def change(features: Any) -> None:
        entry = dict(features["features"][0])
        entry.update({"key": "plt.module", "module": "plt", "kind": "module", "requires": []})
        features["features"].append(entry)

    edit(config_dir, "platform/features.json", change)
    expect_problem(config_dir, "plt module is core")


def test_w1_s0_06_a_plan_without_the_plt_module_is_refused(tmp_path: Path) -> None:
    config_dir = copy_config(tmp_path)
    edit(config_dir, "platform/plans.json", lambda p: p["plans"][0].update({"modules": ["res"]}))
    expect_problem(config_dir, "must include the plt module")


def test_w1_s0_06_a_public_plan_without_a_price_is_refused(tmp_path: Path) -> None:
    config_dir = copy_config(tmp_path)
    edit(
        config_dir,
        "platform/plans.json",
        lambda p: p["plans"][0].update({"public": True, "price_per_unit_paise": None}),
    )
    expect_problem(config_dir, "needs a price")


def test_w1_s0_06_a_module_that_no_plan_or_add_on_provides_is_refused(tmp_path: Path) -> None:
    config_dir = copy_config(tmp_path)

    def change(plans: Any) -> None:
        for plan in plans["plans"]:
            plan["modules"] = [m for m in plan["modules"] if m != "res"]

    edit(config_dir, "platform/plans.json", change)
    expect_problem(config_dir, "is in no plan and is not an add-on")


def test_w1_s0_06_a_preset_that_names_an_unknown_feature_is_refused(tmp_path: Path) -> None:
    config_dir = copy_config(tmp_path)
    edit(
        config_dir,
        "platform/presets.json",
        lambda p: p["presets"][0]["features_on"].append("zzz.unknown"),
    )
    expect_problem(config_dir, "unknown feature zzz.unknown")


def test_w1_s0_06_a_preset_that_switches_a_feature_both_on_and_off_is_refused(
    tmp_path: Path,
) -> None:
    config_dir = copy_config(tmp_path)

    def change(presets: Any) -> None:
        presets["presets"][0]["features_on"] = ["res.module"]
        presets["presets"][0]["features_off"] = ["res.module"]

    edit(config_dir, "platform/presets.json", change)
    expect_problem(config_dir, "both on and off")


def test_w1_s0_06_a_default_preset_that_does_not_exist_is_refused(tmp_path: Path) -> None:
    config_dir = copy_config(tmp_path)
    edit(config_dir, "platform/presets.json", lambda p: p.update({"default": "nope"}))
    expect_problem(config_dir, "default nope is not a preset")


def test_w1_s0_06_the_app_starts_with_a_good_config(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("APP_CONFIG_DIR", raising=False)
    with TestClient(app) as client:
        assert client.get("/v1/health").status_code == 200


def test_w1_s0_06_the_app_refuses_to_start_with_a_bad_config(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config_dir = copy_config(tmp_path)
    edit(config_dir, "platform/brand.json", lambda b: b["product"].pop("name"))
    monkeypatch.setenv("APP_CONFIG_DIR", str(config_dir))
    with pytest.raises(ConfigError):
        with TestClient(app):
            pass
