#!/usr/bin/env python3
"""Save and diff weekly competitor snapshots so the report can show what changed.

Snapshot JSON shape:
{
  "competitors": [
    {"name": str, "price_point": str, "notable_offerings": [str, ...]},
    ...
  ]
}
"""
import argparse
import json
import pathlib
import re
from datetime import date

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SNAPSHOTS_DIR = REPO_ROOT / "data" / "market_snapshots"


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def business_dir(business: str) -> pathlib.Path:
    d = SNAPSHOTS_DIR / slugify(business)
    d.mkdir(parents=True, exist_ok=True)
    return d


def load_latest(business: str) -> dict | None:
    latest_path = business_dir(business) / "latest.json"
    if not latest_path.exists():
        return None
    with open(latest_path, encoding="utf-8") as f:
        return json.load(f)


def save_snapshot(business: str, snapshot: dict) -> pathlib.Path:
    d = business_dir(business)
    dated_path = d / f"{date.today().isoformat()}.json"
    with open(dated_path, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, indent=2)
    latest_path = d / "latest.json"
    with open(latest_path, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, indent=2)
    return dated_path


def diff_snapshots(old: dict | None, new: dict) -> list[str]:
    if old is None:
        return []
    changes = []
    old_by_name = {c["name"]: c for c in old.get("competitors", [])}
    new_by_name = {c["name"]: c for c in new.get("competitors", [])}

    for name in new_by_name:
        if name not in old_by_name:
            changes.append(f"New competitor spotted: {name}")
    for name in old_by_name:
        if name not in new_by_name:
            changes.append(f"{name} no longer appears in the tracked landscape")

    for name, new_c in new_by_name.items():
        old_c = old_by_name.get(name)
        if not old_c:
            continue
        old_price = old_c.get("price_point")
        new_price = new_c.get("price_point")
        if old_price and new_price and old_price != new_price:
            changes.append(f"{name} changed pricing: {old_price} -> {new_price}")

        old_offerings = set(old_c.get("notable_offerings", []))
        new_offerings = set(new_c.get("notable_offerings", []))
        for added in new_offerings - old_offerings:
            changes.append(f"{name} added: {added}")
        for removed in old_offerings - new_offerings:
            changes.append(f"{name} appears to have dropped: {removed}")

    return changes


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["save", "diff"])
    parser.add_argument("--business", required=True, help="Business name, used to namespace snapshots")
    parser.add_argument("--data", required=True, type=pathlib.Path, help="Path to current snapshot JSON")
    args = parser.parse_args()

    with open(args.data, encoding="utf-8") as f:
        new_snapshot = json.load(f)

    if args.action == "diff":
        old_snapshot = load_latest(args.business)
        changes = diff_snapshots(old_snapshot, new_snapshot)
        print(json.dumps(changes, indent=2))
    elif args.action == "save":
        path = save_snapshot(args.business, new_snapshot)
        print(f"Saved snapshot to {path}")


if __name__ == "__main__":
    main()
