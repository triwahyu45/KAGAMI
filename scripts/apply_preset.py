#!/usr/bin/env python3
"""Standalone stdlib game-character preset engine for KAGAMI."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = SKILL_ROOT / "assets" / "presets" / "catalog.json"
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def emit(payload: dict[str, Any], code: int = 0) -> int:
    print(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    return code


def resolve_preset(preset_id: str) -> tuple[Path, dict[str, Any]]:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    for entry in cat.get("presets", []):
        if entry.get("id") == preset_id:
            pdir = (SKILL_ROOT / entry["path"]).resolve()
            if SKILL_ROOT.resolve() not in pdir.parents:
                raise ValueError(f"preset path escapes skill root: {entry['path']}")
            return pdir, json.loads((pdir / "manifest.json").read_text(encoding="utf-8"))
    raise FileNotFoundError(f"unknown preset: {preset_id}")


def parse_delta(sets: list[str], delta_file: str | None) -> dict[str, Any]:
    delta: dict[str, Any] = {}
    if delta_file:
        raw = json.loads(Path(delta_file).read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError("delta file must be a JSON object")
        delta.update(raw)
    for item in sets:
        if "=" not in item:
            raise ValueError(f"invalid --set {item!r}; expected key=value")
        k, v = item.split("=", 1)
        delta[k.strip()] = v
    return delta


def validate(manifest: dict[str, Any], delta: dict[str, Any]) -> dict[str, Any]:
    schema = manifest["params"]
    unknown = sorted(set(delta) - set(schema))
    if unknown:
        raise ValueError(f"unknown knob(s): {', '.join(unknown)}; allowed: {', '.join(sorted(schema))}")
    eff: dict[str, Any] = {}
    for k, spec in schema.items():
        val = delta.get(k, spec["default"])
        t = spec["type"]
        if t == "string":
            if not isinstance(val, str):
                raise ValueError(f"{k} must be string")
            s = val.strip()
            if not (int(spec.get("min_length", 0)) <= len(s) <= int(spec.get("max_length", 10_000))):
                raise ValueError(f"{k} length out of range")
            eff[k] = s
        elif t == "hex_color":
            if not isinstance(val, str) or not HEX_RE.fullmatch(val.strip()):
                raise ValueError(f"{k} must be #RRGGBB (got {val!r})")
            eff[k] = val.strip().lower()
        elif t == "enum":
            if val not in spec["choices"]:
                raise ValueError(f"{k} must be one of {spec['choices']} (got {val!r})")
            eff[k] = val
        else:
            raise ValueError(f"unsupported param type: {t}")
    return eff


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Apply a pinned KAGAMI character preset.")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--preset")
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--set", dest="sets", action="append", default=[])
    ap.add_argument("--delta")
    ap.add_argument("--out")
    ap.add_argument("--preview", action="store_true")
    args = ap.parse_args(argv)

    if args.list:
        return emit({"v": 1, "ok": True, "presets": json.loads(CATALOG_PATH.read_text(encoding="utf-8"))["presets"]}, 0)
    if not args.preset:
        return emit({"v": 1, "ok": False, "err": "pass --list or --preset <id>"}, 2)
    try:
        pdir, manifest = resolve_preset(args.preset)
    except FileNotFoundError as exc:
        return emit({"v": 1, "ok": False, "err": str(exc)}, 3)
    except ValueError as exc:
        return emit({"v": 1, "ok": False, "err": str(exc)}, 2)
    if args.show:
        return emit({"v": 1, "ok": True, "id": manifest["id"], "params": manifest["params"]}, 0)
    if not args.out:
        return emit({"v": 1, "ok": False, "err": "--out <dir> is required"}, 2)
    try:
        eff = validate(manifest, parse_delta(args.sets, args.delta))
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        return emit({"v": 1, "ok": False, "err": str(exc)}, 2)

    out_html = (pdir / manifest["template"]).read_text(encoding="utf-8")
    for k, v in eff.items():
        out_html = out_html.replace(f"{{{{{k.upper()}}}}}", html.escape(str(v), quote=True))
    leftover = sorted(set(PLACEHOLDER_RE.findall(out_html)))
    if leftover:
        return emit({"v": 1, "ok": False, "err": f"unfilled placeholder(s): {leftover}"}, 5)

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    html_path = out_dir / manifest.get("output", "index.html")
    html_path.write_text(out_html, encoding="utf-8")
    sha = hashlib.sha256(out_html.encode("utf-8")).hexdigest()[:16]
    spec_path = out_dir / "character_spec.json"
    spec_path.write_text(json.dumps({"preset": manifest["id"], "effective": eff, "html_sha256": sha}, indent=2) + "\n", encoding="utf-8")
    payload: dict[str, Any] = {"v": 1, "ok": True, "preset": manifest["id"], "out": str(html_path), "spec": str(spec_path), "sha": sha}
    if args.preview:
        try:
            from playwright.sync_api import sync_playwright  # type: ignore
        except ImportError as exc:
            return emit({"v": 1, "ok": False, "err": str(exc)}, 3)
        png_path = out_dir / "preview.png"
        vp = manifest.get("viewport", {"width": 960, "height": 720})
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True)
            try:
                pg = b.new_page(viewport=vp, device_scale_factor=1)
                pg.goto(html_path.as_uri(), wait_until="load")
                pg.screenshot(path=str(png_path))
            finally:
                b.close()
        payload["preview"] = str(png_path)
    return emit(payload, 0)


if __name__ == "__main__":
    raise SystemExit(main())
