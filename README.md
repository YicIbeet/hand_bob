# 手部摇晃（Hand Bob）

同一模组支持多个 Minecraft 版本，**一个版本一条长期分支**：

| 游戏版本 | 加载器 | 分支 | 状态 |
|---|---|---|---|
| 1.21.1 | NeoForge 21.1.x | [`main`](https://github.com/YicIbeet/hand_bob/tree/main) | ✅ 正式版 1.0.0 |
| 1.18.2 | Forge 40.3.11 | `1.18.2`（本页） | ✅ 正式版 1.0.0 |

- 下载走 [Releases](https://github.com/YicIbeet/hand_bob/releases)，**一个游戏版本一条 Release**。
- 每条分支的根目录就是该版本的完整工程。
- 本分支正式版：[`v1.0.0-1.18.2`](https://github.com/YicIbeet/hand_bob/releases/tag/v1.0.0-1.18.2)。

---

**Minecraft 1.18.2 / Forge 40.3.11** 的纯客户端模组：第一人称手部摇晃由本模组配置控制，
原版「视角摇晃」仍然控制世界相机。

- 安装说明：[docs_release/安装说明.md](docs_release/安装说明.md)
- 状态：[docs/当前状态.md](docs/当前状态.md)

## 配置

`config/hand_bob-client.toml`（改文件保存后即时生效）；装了 Configured 时，也可以在
**Mods → Hand Bob → Config** 里修改。

| 键 | 默认 | 含义 |
|---|---|---|
| `enabled` | `true` | 手部总开关；`false` = 手部完全不晃（连原版手部 bob 也砍掉） |
| `apply_when_view_bobbing_off` | `true` | 原版视角摇晃关闭时是否应用手部 bob；视角摇晃打开时该键不参与 |
| `strength` | `1.0` | 手部振幅倍率，0–1 |
| `rotations` | `true` | 是否保留原版 Z/X 旋转；`false` = 只平移 |

## 行为

手部晃动 = `enabled && (原版视角摇晃开 || apply_when_view_bobbing_off) && strength > 0`。

世界相机始终由原版「视角摇晃」控制；第三人称、攻击、使用物品、切物品、受伤倾斜保持原版。

## 构建

JDK 17 + ForgeGradle 6；`build.cmd` 复用本机已解包的 Gradle 8.14.2（`services.gradle.org` 不可达）。

```powershell
.\build.cmd build              # -> build/libs/hand_bob-1.0.0.jar
python -X utf8 tools\test_offline.py   # 离线自检 46 项（含门控真值表 13/13）
```

## License

MIT — see [LICENSE](LICENSE).
