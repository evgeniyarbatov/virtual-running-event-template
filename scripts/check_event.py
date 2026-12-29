#!/usr/bin/env python3
"""List what still belongs to the template, or disagrees between the event's files."""

import json
import re
import sys
from pathlib import Path
from typing import Any

import polyline
from geopy.distance import geodesic

TEMPLATE_VALUES = {
    "config.json": ["Exampleland", "Replace this text", "Update the start and finish points"],
    "terraform/variables.tf": ["vr-run.example.com"],
    "terraform/terraform.tf": ["virtual-running-event-template.tfstate"],
    "site/index.html": ["<title>Virtual Running Event</title>", "Template site for"],
}
ENDPOINT_TOLERANCE_KM = 5
DISTANCE_TOLERANCE = 0.02

Point = tuple[float, float]


def km(a: Point, b: Point) -> float:
    return float(geodesic(a, b).km)


def template_values(root: Path) -> list[str]:
    return [
        f"{name}: still has the template's {value!r}"
        for name, values in TEMPLATE_VALUES.items()
        for value in values
        if value in (root / name).read_text(encoding="utf-8")
    ]


def makefile_point(makefile: str, name: str) -> Point:
    match = re.search(rf"^{name}\s*=\s*([-\d.]+),\s*([-\d.]+)", makefile, re.MULTILINE)
    if match is None:
        raise ValueError(f"Makefile: {name} is not 'lat,lon'")
    return float(match[1]), float(match[2])


def route_problems(
    config: dict[str, Any], map_data: dict[str, Any], metadata: dict[str, Any], makefile: str
) -> list[str]:
    problems = []
    if config["event_polyline"] != map_data["polyline"]:
        problems.append("site/public/map.json: route differs from config.json, run `make render`")

    route = polyline.decode(config["event_polyline"])
    for name, end in (("START_POINT", route[0]), ("FINISH_POINT", route[-1])):
        away = km(makefile_point(makefile, name), end)
        if away > ENDPOINT_TOLERANCE_KM:
            problems.append(f"config.json: route ends {away:.0f} km from {name} in the Makefile")

    length = sum(km(a, b) for a, b in zip(route, route[1:], strict=False))
    total = float(metadata["total_distance"])
    if abs(length - total) > DISTANCE_TOLERANCE * length:
        problems.append(
            f"site/public/metadata.json: total_distance is {total:.0f} km, the route is {length:.0f} km"
        )
    stated = re.search(r"([\d,.]*\d)\s*km", config["event_subtitle"])
    if stated and abs(float(stated[1].replace(",", "")) - length) > DISTANCE_TOLERANCE * length:
        problems.append(f"config.json: subtitle says {stated[1]} km, the route is {length:.0f} km")
    if min(km(tuple(map_data["current_location"]), p) for p in route) > ENDPOINT_TOLERANCE_KM:
        problems.append(
            "site/public/map.json: current_location is off the route, run `make update`"
        )
    if int(metadata["start_time"]) >= int(metadata["finish_time"]):
        problems.append("site/public/metadata.json: finish_time is not after start_time")
    return problems


def main() -> int:
    root = Path(__file__).resolve().parents[1]

    def read(name: str) -> dict[str, Any]:
        data: dict[str, Any] = json.loads((root / name).read_text(encoding="utf-8"))
        return data

    problems = template_values(root) + route_problems(
        read("config.json"),
        read("site/public/map.json"),
        read("site/public/metadata.json"),
        (root / "Makefile").read_text(encoding="utf-8"),
    )
    print("\n".join(problems) or "Event files agree")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
