#!/usr/bin/env python3
"""Sanity checks for training-rules.v1.json. Run: python3 content/rules/validate.py"""
import json
import sys
from pathlib import Path

PATH = Path(__file__).with_name("training-rules.v1.json")
errors = []


def walk(node, path="$"):
    """Yield (path, key, value) for every key in nested dicts/lists."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield path, k, v
            yield from walk(v, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, f"{path}[{i}]")


def check_range(path, key, value):
    if (isinstance(value, list) and len(value) == 2
            and all(isinstance(x, (int, float)) for x in value)
            and value[0] > value[1]):
        errors.append(f"{path}.{key}: min > max {value}")


rules = json.loads(PATH.read_text(encoding="utf-8"))
sources = rules["sources"]
enums = rules["enums"]

for path, key, value in walk(rules):
    check_range(path, key, value)
    if key == "sources" and isinstance(value, list):
        for sid in value:
            if sid not in sources:
                errors.append(f"{path}: unknown source id '{sid}'")
    if key == "evidence" and isinstance(value, dict):
        if not value.get("sources") and value.get("level") != "app_heuristic":
            errors.append(f"{path}: evidence without sources must be level 'app_heuristic'")

# Every tier must define every goal, and every prescription must carry evidence.
for tier in enums["tiers"]:
    block = rules["prescriptions"].get(tier)
    if block is None:
        errors.append(f"prescriptions: missing tier '{tier}'")
        continue
    for goal in enums["goals"]:
        p = block.get(goal)
        if p is None:
            errors.append(f"prescriptions.{tier}: missing goal '{goal}'")
        elif "evidence" not in p:
            errors.append(f"prescriptions.{tier}.{goal}: no evidence")
        elif p.get("available") is False and p.get("fallback_goal") not in enums["goals"]:
            errors.append(f"prescriptions.{tier}.{goal}: bad fallback_goal")

# Sport muscle groups must be known muscles.
muscles = set(enums["muscle_groups"])
for name, sport in rules["sport_rules"]["sports"].items():
    for field in ("loads", "default_loads"):
        groups = sport.get(field)
        if isinstance(groups, list):
            for m in groups:
                if m not in muscles:
                    errors.append(f"sports.{name}.{field}: unknown muscle '{m}'")

# Readiness weights must sum to 1.
total = sum(i["weight"] for i in rules["readiness"]["inputs"])
if abs(total - 1.0) > 1e-9:
    errors.append(f"readiness.inputs: weights sum to {total}, expected 1.0")

# Unused sources are a smell.
used = {sid for _, k, v in walk(rules) if k == "sources" and isinstance(v, list) for sid in v}
for sid in sources:
    if sid not in used:
        errors.append(f"sources.{sid}: never cited")

if errors:
    print("FAIL")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print(f"OK: rules {rules['rules_version']}, {len(sources)} sources, all checks passed")
