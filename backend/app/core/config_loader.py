"""Loads and validates config/ once at start-up (ADR-0005, config spec section 4).

The folder is APP_CONFIG_DIR if set, otherwise config/ at the repository root, found from
this file's location (never from the current working directory). A failed validation raises
ConfigError with every problem listed, so a bad configuration stops the process at start-up.
The same rules run in CI through scripts/config/validate_config.py.
Contrast, partner and asset checks stay in CI.
"""

from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

Language = Literal["en", "kn", "hi", "ta", "te", "ml", "mr", "bn"]
Module = Literal[
    "plt", "res", "gate", "fin", "com", "hlp", "fac", "stf", "gov", "iot", "mkt", "anl", "bld"
]
_EMAIL = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
_DOMAIN = r"^[a-z0-9.-]+\.[a-z]{2,}$"
_FEATURE_KEY = r"^[a-z]+\.[a-z0-9_]+$"
_PACKAGE = r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+$"
_BUNDLE = r"^[A-Za-z0-9.-]+$"


class ConfigError(Exception):
    """The configuration is invalid. `problems` lists every problem found."""

    def __init__(self, problems: list[str]) -> None:
        self.problems = problems
        plural = "" if len(problems) == 1 else "s"
        super().__init__(
            f"Invalid configuration ({len(problems)} problem{plural}):\n- " + "\n- ".join(problems)
        )


class _Strict(BaseModel):
    """Refuses unknown fields.

    The JSON metadata keys $schema and $comment are named explicitly where a file allows them.
    """

    model_config = ConfigDict(extra="forbid", populate_by_name=True, frozen=True)


# --- brand.json --------------------------------------------------------------------------------


class Product(_Strict):
    name: str = Field(min_length=2, max_length=40)
    short_name: str = Field(min_length=2, max_length=20)
    tagline: str = Field(max_length=90)
    description: str = Field(max_length=200)


class Company(_Strict):
    legal_name: str | None
    gstin: str | None = Field(pattern=r"^[0-9]{2}[A-Z0-9]{13}$")
    registered_address: str | None
    website: str | None


class Support(_Strict):
    email: str = Field(pattern=_EMAIL)
    phone: str | None
    whatsapp: str | None
    hours: str


class Domains(_Strict):
    app: str = Field(pattern=_DOMAIN)
    api: str = Field(pattern=_DOMAIN)
    docs: str = Field(pattern=_DOMAIN)
    dev_app: str = Field(pattern=_DOMAIN)
    dev_api: str = Field(pattern=_DOMAIN)
    staging_app: str = Field(pattern=_DOMAIN)


class Messaging(_Strict):
    email_from_name: str = Field(min_length=2)
    email_from_address: str = Field(pattern=_EMAIL)
    sms_sender_id: str | None = Field(pattern=r"^[A-Z]{6}$")
    whatsapp_display_name: str | None


class MobileApp(_Strict):
    app_name: str = Field(min_length=1, max_length=30)
    android_package: str | None = Field(pattern=_PACKAGE)
    ios_bundle_id: str | None = Field(pattern=_BUNDLE)


class Mobile(_Strict):
    deep_link_scheme: str | None = Field(pattern=r"^[a-z][a-z0-9+.-]*$")
    resident: MobileApp
    guard: MobileApp


class Legal(_Strict):
    privacy_path: str = Field(pattern=r"^/")
    terms_path: str = Field(pattern=r"^/")


class Assets(_Strict):
    logo: str
    logo_mark: str
    favicon: str
    app_icon_source: str
    email_header: str


class Brand(_Strict):
    schema_: str | None = Field(default=None, alias="$schema")
    product: Product
    former_names: list[str]
    company: Company
    support: Support
    domains: Domains
    messaging: Messaging
    mobile: Mobile
    legal: Legal
    assets: Assets

    @field_validator("former_names")
    @classmethod
    def _former_names(cls, names: list[str]) -> list[str]:
        if any(len(n) < 2 for n in names) or len(names) != len(set(names)):
            raise ValueError("former_names must be unique and at least 2 characters each")
        return names


# --- theme.json --------------------------------------------------------------------------------


def _check_color_tree(tree: dict[str, Any], where: str) -> None:
    for key, node in tree.items():
        if not isinstance(node, dict):
            raise ValueError(f"{where}.{key} must be a colour token or a group")
        if "$value" in node or "$type" in node:
            value = node.get("$value")
            if set(node) != {"$type", "$value"} or node["$type"] != "color":
                raise ValueError(f"{where}.{key} must have exactly $type color and $value")
            if not (
                isinstance(value, str)
                and len(value) == 7
                and value.startswith("#")
                and all(c in "0123456789abcdefABCDEF" for c in value[1:])
            ):
                raise ValueError(f"{where}.{key} must be a #RRGGBB colour")
        else:
            _check_color_tree(node, f"{where}.{key}")


class Mode(_Strict):
    enabled: bool
    color: dict[str, Any]

    @field_validator("color")
    @classmethod
    def _color(cls, tree: dict[str, Any]) -> dict[str, Any]:
        _check_color_tree(tree, "color")
        return tree


class Modes(_Strict):
    light: Mode
    dark: Mode


class ContrastPair(_Strict):
    fg: str
    bg: str
    min_ratio: float = Field(ge=3)


class ThemeChecks(_Strict):
    contrast_pairs: list[ContrastPair] = Field(min_length=1)


class Theme(_Strict):
    schema_: str | None = Field(default=None, alias="$schema")
    modes: Modes
    typography: dict[str, Any]
    space_px: list[int]
    radius_px: dict[str, int]
    elevation: dict[str, str] | None = None
    breakpoints_px: dict[str, int]
    touch_target_min_px: int = Field(ge=44)
    checks: ThemeChecks


# --- locales.json, plans.json ------------------------------------------------------------------


class Currency(_Strict):
    code: Literal["INR"]
    symbol: str
    grouping: Literal["indian"]


class Locales(_Strict):
    schema_: str | None = Field(default=None, alias="$schema")
    default: Language
    enabled: list[Language] = Field(min_length=1)
    available: list[Language]
    currency: Currency
    timezone: str


class Plan(_Strict):
    code: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    label: str
    modules: list[Module]
    price_per_unit_paise: int | None = Field(ge=0)
    minimum_paise: int | None = Field(ge=0)
    public: bool
    limits: dict[str, int | None]


class Plans(_Strict):
    schema_: str | None = Field(default=None, alias="$schema")
    trial_days: int = Field(ge=0)
    grace_days: int = Field(ge=0)
    plans: list[Plan] = Field(min_length=1)


# --- features.json, presets.json (ADR-0007) ----------------------------------------------------


class Addon(_Strict):
    price_per_unit_paise: int = Field(ge=0)
    trial_days: int = Field(ge=0, le=90)


class Feature(_Strict):
    key: str = Field(pattern=_FEATURE_KEY)
    module: Module
    kind: Literal["module", "capability", "rollout"]
    wave: Literal["W1", "W2", "W3", "W4"]
    default: bool
    description: str = Field(min_length=5)
    requires: list[str]
    self_service: bool
    off_behaviour: Literal["immediate", "end_of_period"]
    addon: Addon | None


class Features(_Strict):
    schema_: str | None = Field(default=None, alias="$schema")
    comment: str | None = Field(default=None, alias="$comment")
    features: list[Feature]


class Preset(_Strict):
    code: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    label: str
    description: str
    unit_types: list[Literal["flat", "villa", "plot", "shop", "office", "other"]] = Field(
        min_length=1
    )
    default_billing_basis: Literal[
        "flat", "carpet_area", "super_built_up_area", "plot_area", "bhk_table", "manual_weight"
    ]
    features_on: list[str]
    features_off: list[str]
    default_locales: list[Language] | None = Field(default=None, min_length=1)


class Presets(_Strict):
    schema_: str | None = Field(default=None, alias="$schema")
    default: str
    presets: list[Preset] = Field(min_length=1)


class Config(_Strict):
    brand: Brand
    theme: Theme
    locales: Locales
    plans: Plans
    features: Features
    presets: Presets


_FILES: dict[str, type[BaseModel]] = {
    "brand": Brand,
    "theme": Theme,
    "locales": Locales,
    "plans": Plans,
    "features": Features,
    "presets": Presets,
}


def _cross_file_problems(config: Config) -> list[str]:
    """Mirrors the cross-file rules of validate_config.py and packages/config/src/rules.ts."""
    problems: list[str] = []
    loc, feats, plans, presets = (
        config.locales,
        config.features.features,
        config.plans.plans,
        config.presets,
    )

    if loc.default not in loc.enabled:
        problems.append(f"locales: default {loc.default} is not enabled")
    if not set(loc.enabled) <= set(loc.available):
        problems.append("locales: enabled languages must be a subset of available")

    keys = [f.key for f in feats]
    for key in sorted(set(keys)):
        if keys.count(key) > 1:
            problems.append(f"features: duplicate key {key}")
    codes = [p.code for p in plans]
    if len(codes) != len(set(codes)):
        problems.append("plans: duplicate plan code")
    for plan in plans:
        if "plt" not in plan.modules:
            problems.append(f"plans: {plan.code} must include the plt module")
        if plan.public and plan.price_per_unit_paise is None:
            problems.append(f"plans: public plan {plan.code} needs a price")

    by_key = {f.key: f for f in feats}
    for feature in by_key.values():
        for required in feature.requires:
            if required not in by_key:
                problems.append(f"features: {feature.key} requires unknown feature {required}")
        if feature.kind == "module" and feature.key != f"{feature.module}.module":
            problems.append(
                f"features: module feature {feature.key} must be named {feature.module}.module"
            )
        if feature.module == "plt" and feature.kind == "module":
            problems.append("features: the plt module is core and cannot be a switchable feature")

    cycles: set[tuple[str, ...]] = set()

    def visit(key: str, path: list[str]) -> None:
        if key in path:
            cycles.add(tuple(sorted(path[path.index(key) :])))
            return
        feature = by_key.get(key)
        for required in feature.requires if feature else []:
            visit(required, [*path, key])

    for key in by_key:
        visit(key, [])
    for loop in sorted(cycles):
        problems.append(f"features: dependency cycle between {', '.join(loop)}")

    plan_modules = {m for p in plans for m in p.modules}
    for feature in by_key.values():
        if (
            feature.kind == "module"
            and feature.module not in plan_modules
            and feature.addon is None
        ):
            problems.append(
                f"features: module {feature.key} is in no plan and is not an add-on, "
                "so no society could ever get it"
            )

    preset_codes = [p.code for p in presets.presets]
    if presets.default not in preset_codes:
        problems.append(f"presets: default {presets.default} is not a preset")
    if len(preset_codes) != len(set(preset_codes)):
        problems.append("presets: duplicate preset code")
    for preset in presets.presets:
        for key in [*preset.features_on, *preset.features_off]:
            if key not in by_key:
                problems.append(f"presets: {preset.code} refers to unknown feature {key}")
        both = sorted(set(preset.features_on) & set(preset.features_off))
        if both:
            problems.append(f"presets: {preset.code} switches {', '.join(both)} both on and off")
        for lang in preset.default_locales or []:
            if lang not in loc.available:
                problems.append(f"presets: {preset.code} uses unavailable language {lang}")
    return problems


def default_config_dir() -> Path:
    """APP_CONFIG_DIR if set, else config/ at the repository root (found from this file)."""
    override = os.environ.get("APP_CONFIG_DIR")
    if override:
        return Path(override)
    return Path(__file__).resolve().parents[3] / "config"


def load_config(directory: Path | None = None) -> Config:
    """Read and validate every platform file. Raises ConfigError listing every problem."""
    root = directory if directory is not None else default_config_dir()
    models: dict[str, BaseModel] = {}
    problems: list[str] = []
    for name, model in _FILES.items():
        path = root / "platform" / f"{name}.json"
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            problems.append(f"{name}: cannot read {path} ({exc})")
            continue
        try:
            models[name] = model.model_validate(raw)
        except ValidationError as exc:
            for error in exc.errors():
                where = "/".join(str(p) for p in error["loc"]) or "/"
                problems.append(f"{name}: {error['msg']} at {where}")
    if problems:
        raise ConfigError(problems)
    config = Config.model_validate(models)
    rules = _cross_file_problems(config)
    if rules:
        raise ConfigError(rules)
    return config


@lru_cache(maxsize=1)
def get_config() -> Config:
    """The configuration of this process, read once and cached (never read per request)."""
    return load_config()
