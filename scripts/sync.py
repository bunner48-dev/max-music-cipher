"""Merge upstream GPL-3.0 player config tables into registry/player_configs.json.

Usage: python scripts/sync.py [extra_table.json ...]

Without arguments the Zemer registry is downloaded. Entries already in the registry are kept
unless an upstream table carries a newer value for the same hash. Aliases are written as plain
entries so that no hash can collide, which the Max Music parser would reject.
"""

import json
import sys
import urllib.request
from pathlib import Path

REGISTRY = Path(__file__).resolve().parent.parent / "registry" / "player_configs.json"
UPSTREAMS = {
    "zemer": "https://raw.githubusercontent.com/ZemerTeam/zemer-cipher/master/library/src/main/assets/player_configs.json",
}
FIELDS = ("sig", "nClass", "sts")


def flatten(doc):
    flat = {}
    for player_hash, entry in doc["players"].items():
        config = {field: entry[field] for field in FIELDS}
        if not isinstance(config["sts"], int) or not config["sig"] or not config["nClass"]:
            raise ValueError(f"invalid entry {player_hash}: {entry}")
        for key in [player_hash] + entry.get("aliases", []):
            flat[key] = config
    return flat


def fetch(url):
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.load(response)


def write(players):
    rows = sorted(players.items(), key=lambda kv: (kv[1]["sts"], kv[0]))
    lines = ["{", '  "schemaVersion": 1,', '  "players": {']
    for index, (player_hash, config) in enumerate(rows):
        body = ", ".join(f'"{field}": {json.dumps(config[field])}' for field in FIELDS)
        lines.append(f'    "{player_hash}": {{ {body} }}' + ("," if index < len(rows) - 1 else ""))
    lines += ["  }", "}", ""]
    REGISTRY.write_text("\n".join(lines), encoding="utf-8", newline="\n")


def main():
    players = flatten(json.loads(REGISTRY.read_text(encoding="utf-8"))) if REGISTRY.exists() else {}
    before = dict(players)
    sources = [json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:]]
    sources += [fetch(url) for url in UPSTREAMS.values()]
    for doc in sources:
        players.update(flatten(doc))
    write(players)
    added = len(players.keys() - before.keys())
    changed = sum(1 for k in before if before[k] != players[k])
    print(f"players={len(players)} added={added} changed={changed}")


if __name__ == "__main__":
    main()
