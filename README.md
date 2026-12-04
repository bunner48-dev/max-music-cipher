# Max Music cipher registry

Player config table that the Max Music Android app downloads to decipher YouTube stream
signatures when YouTube rotates its player, without an APK update.

- `registry/player_configs.json` — `{ "schemaVersion": 1, "players": { "<hash>": { "sig", "nClass", "sts" } } }`.
  Every hash is a plain entry (no aliases).
- `scripts/sync.py` — merges upstream tables into the registry. The `Sync registry` workflow runs
  it every six hours and commits any change.

## Sources

- The table bundled with [Metrolist](https://github.com/MetrolistGroup/Metrolist) (GPL-3.0).
- [ZemerTeam/zemer-cipher](https://github.com/ZemerTeam/zemer-cipher) (GPL-3.0).

## License

GPL-3.0, see [LICENSE](LICENSE).
