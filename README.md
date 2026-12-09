# Hand Bob

Minecraft 1.21.1 / NeoForge 21.1.244 client-side mod.

First-person hand bobbing is driven by this mod's config. The vanilla
**View Bobbing** option still controls the world camera; the hand follows the
mod config when View Bobbing is on, and additionally follows
`apply_when_view_bobbing_off` when View Bobbing is off. With default values the
hand feel matches vanilla while the world still follows the vanilla option.

## Build

`libs/` is gitignored; the exact jar list and where to copy them from is in
[交接文档 §2](docs/交接文档.md).

```powershell
.\build.cmd build --offline          # 人用
.\tools\build-offline.cmd build      # 沙箱（项目内 .gradle-home）
```

## Offline checks

`python -X utf8 tools\test_offline.py` — includes the gating truth table
(`tools/selftest/`), so the 8 config combinations are executed, not grepped.

## Config

`config/hand_bob-client.toml`; keys and behavior matrix: [需求文档 §3~4](docs/需求文档.md).
The same options are available in **Mods -> Hand Bob -> Config**.

## License

MIT — see [LICENSE](LICENSE). Releases: `https://github.com/YicIbeet/hand_bob`.
