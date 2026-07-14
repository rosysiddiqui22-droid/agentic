#!/usr/bin/env python3
"""Render a branded competitor-analysis PDF from a data JSON file and brand.json."""
import argparse
import base64
import json
import pathlib

import jinja2
from weasyprint import HTML

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_BRAND = REPO_ROOT / "assets" / "brand" / "brand.json"
TEMPLATE_DIR = pathlib.Path(__file__).resolve().parent / "templates"


def load_json(path: pathlib.Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def logo_data_uri(brand: dict) -> str:
    logo_path = REPO_ROOT / brand["logo"]
    svg_bytes = logo_path.read_bytes()
    b64 = base64.b64encode(svg_bytes).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def render(data: dict, brand: dict, output_path: pathlib.Path) -> None:
    env = jinja2.Environment(loader=jinja2.FileSystemLoader(str(TEMPLATE_DIR)), autoescape=True)
    template = env.get_template("report.html.j2")
    html = template.render(brand=brand, logo_uri=logo_data_uri(brand), **data)
    HTML(string=html, base_url=str(REPO_ROOT)).write_pdf(str(output_path))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, type=pathlib.Path, help="Path to report data JSON")
    parser.add_argument("--brand", type=pathlib.Path, default=DEFAULT_BRAND, help="Path to brand.json")
    parser.add_argument("--output", required=True, type=pathlib.Path, help="Path to write the PDF")
    args = parser.parse_args()

    data = load_json(args.data)
    brand = load_json(args.brand)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    render(data, brand, args.output)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
