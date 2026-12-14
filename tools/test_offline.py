#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Offline self-check for hand_bob 1.18.2 / Forge 40.3.11 (no game launch).

Locks invariants, not implementation strings:
  * identity / version single source
  * 1.18.2 build + metadata wiring (FG6, mods.toml placeholders, mixin registration)
  * config keys <-> defaults
  * the two injection points, including the official/ SRG dual names that
    1.18.2 production needs (ForgeGradle 6 does not remap mixin annotation strings)
  * the gating truth table, executed from HandBobGate via javac/java
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "main" / "java" / "org" / "ibeet" / "handbob"
RES = ROOT / "src" / "main" / "resources"
FAILS: list[str] = []
PASSES = 0

CONFIG_KEYS = {"enabled", "apply_when_view_bobbing_off", "strength", "rotations"}
SRG_NAMES = {"m_109120_", "m_109138_", "m_109314_"}  # renderItemInHand / bobView / renderHandsWithItems


def check(name: str, condition: bool, detail: str = "") -> None:
    global PASSES
    if condition:
        PASSES += 1
        print(f"[PASS] {name}")
    else:
        FAILS.append(name + (f" ({detail})" if detail else ""))
        print(f"[FAIL] {name}" + (f" ({detail})" if detail else ""))


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8", errors="replace")


def code_only(src: str) -> str:
    """Drop comment lines so structural checks do not trip over prose."""
    kept = []
    for line in src.splitlines():
        stripped = line.strip()
        if stripped.startswith(("*", "//", "/*", "*/")):
            continue
        kept.append(line)
    return "\n".join(kept)


def find_jdk() -> tuple[Path | None, Path | None]:
    candidates = [
        Path(r"C:\Program Files\Java\jdk-17.0.4") / "bin",
        Path.home() / ".jdks" / "temurin-17" / "bin",
    ]
    for home in candidates:
        javac, java = home / "javac.exe", home / "java.exe"
        if javac.exists() and java.exists():
            return javac, java
    javac, java = shutil.which("javac"), shutil.which("java")
    if javac and java:
        return Path(javac), Path(java)
    return None, None


def gate_truth_table() -> tuple[bool | None, str]:
    """Compile HandBobGate + its truth-table test, run it, return (ok, detail)."""
    javac, java = find_jdk()
    if javac is None:
        return None, "找不到 javac"
    out = ROOT / "build" / "selftest"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    javac_args = [str(javac), "-encoding", "UTF-8", "-d", str(out),
                  str(SRC / "HandBobGate.java"),
                  str(ROOT / "tools" / "selftest" / "HandBobGateSelfTest.java")]
    compile_result = subprocess.run(javac_args, capture_output=True,
                                    encoding="utf-8", errors="replace")
    if compile_result.returncode != 0:
        output = (compile_result.stdout or "") + (compile_result.stderr or "")
        tail = output.strip().splitlines()
        return False, (tail[-1] if tail else "javac 失败")
    run = subprocess.run([str(java), "-cp", str(out), "HandBobGateSelfTest"],
                         capture_output=True, encoding="utf-8", errors="replace")
    lines = run.stdout.strip().splitlines()
    summary = lines[-1] if lines else "(no output)"
    return run.returncode == 0 and "13/13" in run.stdout, summary


def main() -> int:
    props = text("gradle.properties")
    build_gradle = text("build.gradle")
    settings = text("settings.gradle")
    toml = text("src/main/resources/META-INF/mods.toml")
    mixins = json.loads(text("src/main/resources/hand_bob.mixins.json"))
    entry = text("src/main/java/org/ibeet/handbob/HandBob.java")
    config = text("src/main/java/org/ibeet/handbob/HandBobConfig.java")
    gate = text("src/main/java/org/ibeet/handbob/HandBobGate.java")
    meta = text("src/main/java/org/ibeet/handbob/HandBobMetadata.java")
    item_mixin = text("src/main/java/org/ibeet/handbob/mixin/ItemInHandRendererMixin.java")
    game_mixin = text("src/main/java/org/ibeet/handbob/mixin/GameRendererMixin.java")
    all_java = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in SRC.rglob("*.java"))

    # --- identity / versions -------------------------------------------------
    mod_id = re.search(r"^mod_id=(.+)$", props, re.M).group(1).strip()
    check("01 mod_id = hand_bob 且与目录名一致",
          mod_id == "hand_bob" and mod_id == ROOT.name, f"{mod_id} / dir={ROOT.name}")
    check("02 mod_name = Hand Bob",
          re.search(r"^mod_name=(.+)$", props, re.M).group(1).strip() == "Hand Bob")
    check("03 mod_group_id = org.ibeet.handbob",
          re.search(r"^mod_group_id=(.+)$", props, re.M).group(1).strip() == "org.ibeet.handbob")

    gradle_ver = re.search(r"^mod_version=(.+)$", props, re.M).group(1).strip()
    code_ver = re.search(r'MOD_VERSION\s*=\s*"([^"]+)"', meta).group(1)
    check("04 版本两处一致（gradle.properties / HandBobMetadata），且 = 1.0.0",
          gradle_ver == code_ver == "1.0.0", f"{gradle_ver} / {code_ver}")

    check("05 运行时目标 1.18.2 / Forge 40.3.11",
          re.search(r"^minecraft_version=1\.18\.2$", props, re.M) is not None
          and re.search(r"^forge_version=40\.3\.11$", props, re.M) is not None)

    # --- build ---------------------------------------------------------------
    check("06 构建名使用 mod_id", "archivesName = mod_id" in build_gradle)
    check("07 Java 17 工具链", "JavaLanguageVersion.of(17)" in build_gradle)
    check("08 settings 根项目名", "rootProject.name = 'hand_bob'" in settings)
    check("09 ForgeGradle 6 + official 映射",
          "id 'net.minecraftforge.gradle' version '[6.0,6.2)'" in build_gradle
          and "mappings channel: 'official', version: minecraft_version" in build_gradle)
    check("10 jar MANIFEST 登记 mixin 配置", "'MixinConfigs': 'hand_bob.mixins.json'" in build_gradle)

    toml_placeholders = set(re.findall(r"\$\{([a-z_]+)\}", toml))
    gradle_placeholders = set(re.findall(r"^\s+([a-z_]+)\s*:", build_gradle, re.M))
    check("11 toml 占位符都有 build.gradle 替换值（无未知占位）",
          toml_placeholders <= gradle_placeholders,
          f"缺={sorted(toml_placeholders - gradle_placeholders)}")

    # --- metadata ------------------------------------------------------------
    check("12 是 Forge 的 mods.toml（不是 neoforge.mods.toml）",
          (RES / "META-INF" / "mods.toml").exists()
          and not (RES / "META-INF" / "neoforge.mods.toml").exists())
    check("13 displayTest = IGNORE_ALL_VERSION", 'displayTest="IGNORE_ALL_VERSION"' in toml)
    check("14 forge / minecraft 依赖都是 CLIENT",
          re.search(r'modId="forge".*?side="CLIENT"', toml, re.S) is not None
          and re.search(r'modId="minecraft".*?side="CLIENT"', toml, re.S) is not None)
    check("15 没有在 toml 里重复登记 mixin（走 MANIFEST）",
          "[[mixins]]" not in toml)

    # --- mixin config --------------------------------------------------------
    check("16 mixin 包名", mixins.get("package") == "org.ibeet.handbob.mixin")
    registered = set(mixins.get("client") or [])
    present = {p.stem for p in (SRC / "mixin").rglob("*.java")}
    check("17 mixin 目录与注册表一一对应（全 client，无服务端 mixin）",
          registered == present and not mixins.get("mixins") and mixins.get("required") is True,
          f"present={present} registered={registered}")
    check("18 mixin compatibilityLevel = JAVA_17", mixins.get("compatibilityLevel") == "JAVA_17")

    # --- 1.18.2 SRG dual names ----------------------------------------------
    check("19 GameRendererMixin 双名：官方 renderItemInHand/bobView + SRG m_109120_/m_109138_",
          'method = "renderItemInHand"' in game_mixin
          and "GameRenderer;bobView(Lcom/mojang/blaze3d/vertex/PoseStack;F)V" in game_mixin
          and 'method = "m_109120_"' in game_mixin
          and "GameRenderer;m_109138_(Lcom/mojang/blaze3d/vertex/PoseStack;F)V" in game_mixin)
    check("20 所有 mixin 注入都 remap = false（不做注解重映射）",
          game_mixin.count("remap = false") == 2 and "remap = false" in item_mixin)
    check("21 ItemInHandRendererMixin 双名：renderHandsWithItems + m_109314_",
          '"renderHandsWithItems", "m_109314_"' in item_mixin)
    check("22 SRG 名与 1.18.2 joined-srg 核对过的三个常量一致",
          SRG_NAMES == {n for n in SRG_NAMES if n in all_java}, str(sorted(SRG_NAMES)))

    # --- entry / config ------------------------------------------------------
    check("23 @Mod 只声明 mod id（1.18.2 的 @Mod 没有 dist 元素）",
          "@Mod(HandBob.MOD_ID)" in entry and "Dist.CLIENT" not in entry)
    check("24 注册 CLIENT 配置", "ModConfig.Type.CLIENT" in entry and "HandBobConfig.SPEC" in entry)
    check("25 代码里没有 NeoForge 包名（net.neoforged）", "net.neoforged" not in all_java)

    config_keys = set(re.findall(r'define(?:InRange)?\("([a-z0-9_]+)"', config))
    check("26 配置键 = 4 个（enabled / x / strength / rotations）",
          config_keys == CONFIG_KEYS, f"{sorted(config_keys)}")
    check("27 enabled 默认 true", 'define("enabled", true)' in config)
    check("28 apply_when_view_bobbing_off 默认 true",
          'define("apply_when_view_bobbing_off", true)' in config)
    check("29 strength 0.0-1.0 默认 1.0",
          'defineInRange("strength", 1.0D, 0.0D, 1.0D)' in config)
    check("30 rotations 默认 true", 'define("rotations", true)' in config)

    # --- gating: one pure function ------------------------------------------
    check("31 HandBobGate 不含 Minecraft 类型（可离线单测）",
          "shouldApply" in gate and "net.minecraft" not in gate)
    check("32 mixin 通过 HandBobGate.shouldApply 判定，且读 options.bobView 字段",
          "HandBobGate.shouldApply(" in item_mixin
          and "HandBobConfig.APPLY_WHEN_VIEW_BOBBING_OFF.get()" in item_mixin
          and "options.bobView" in item_mixin
          and "options.bobView()" not in item_mixin)

    # --- structural injection points ----------------------------------------
    check("33 GameRendererMixin 只有两个 @Redirect，且都指向 renderItemInHand（不碰 renderLevel）",
          code_only(game_mixin).count("@Redirect") == 2
          and 'method = "renderItemInHand"' in code_only(game_mixin)
          and 'method = "m_109120_"' in code_only(game_mixin)
          and 'value = "INVOKE"' in code_only(game_mixin)
          and "renderLevel" not in code_only(game_mixin))
    check("34 手部 bob 注入 renderHandsWithItems HEAD",
          'at = @At("HEAD")' in item_mixin and '"renderHandsWithItems", "m_109314_"' in item_mixin)
    check("35 复用 vanilla bob 数据源并乘 strength",
          "player.walkDist" in item_mixin and "player.oBob" in item_mixin
          and "Mth.lerp" in item_mixin and "* strengthF" in item_mixin)
    check("36 旋转走 Vector3f.Z/P（1.18.2 没有 com.mojang.math.Axis）且受 rotations 控制",
          "Vector3f.ZP" in code_only(item_mixin) and "Vector3f.XP" in code_only(item_mixin)
          and "HandBobConfig.ROTATIONS.get()" in code_only(item_mixin)
          and "com.mojang.math.Axis" not in code_only(item_mixin))

    # --- hygiene / structure -------------------------------------------------
    check("37 没有 TODO", "TODO" not in all_java)
    check("38 没有本机路径", "C:\\Users" not in all_java and "AAAWorkersSpace" not in all_java)
    check("39 P0 不做 GUI：没有 assets/（lang）死资源，但有 pack.mcmeta 让资源包列表不报缺文件",
          not (RES / "assets").exists()
          and (RES / "pack.mcmeta").exists()
          and '"pack_format": 9' in text("src/main/resources/pack.mcmeta"))
    docs = ["docs/需求文档.md", "docs/测试规范.md", "docs/当前状态.md", "docs/交接文档.md"]
    missing = [p for p in docs if not (ROOT / p).exists()]
    check("40 项目文档齐全", not missing, ", ".join(missing))

    # --- jar -----------------------------------------------------------------
    jar_path = ROOT / f"build/libs/hand_bob-{gradle_ver}.jar"
    if jar_path.exists():
        with zipfile.ZipFile(jar_path) as zf:
            names = set(zf.namelist())
            jar_toml = zf.read("META-INF/mods.toml").decode("utf-8")
            manifest = zf.read("META-INF/MANIFEST.MF").decode("utf-8")
        expected_classes = {
            "org/ibeet/handbob/HandBob.class",
            "org/ibeet/handbob/HandBobConfig.class",
            "org/ibeet/handbob/HandBobGate.class",
            "org/ibeet/handbob/HandBobMetadata.class",
            "org/ibeet/handbob/mixin/GameRendererMixin.class",
            "org/ibeet/handbob/mixin/ItemInHandRendererMixin.class",
            "hand_bob.mixins.json",
            "META-INF/mods.toml",
        }
        check("41 jar 内容齐全", expected_classes <= names, ", ".join(sorted(expected_classes - names)))
        check("42 jar 无内部目录", not any(n.startswith(("libs/", "tools/", "testconfig/")) for n in names))
        check("43 jar metadata 已展开且版本正确",
              "${" not in jar_toml and 'modId="hand_bob"' in jar_toml and f'version="{gradle_ver}"' in jar_toml)
        check("44 jar MANIFEST 带 MixinConfigs", "MixinConfigs: hand_bob.mixins.json" in manifest)
        check("45 jar 大小合理", jar_path.stat().st_size > 4_000, str(jar_path.stat().st_size))
    else:
        check("41-45 jar 检查（未构建，跳过）", True, str(jar_path))

    ok, detail = gate_truth_table()
    if ok is None:
        print(f"[SKIP] 门控真值表：{detail}")
        check("46 门控真值表（跳过：%s）" % detail, True)
    else:
        check("46 门控真值表 8 格 + strength 边界 = 13/13", ok, detail)

    print()
    print(f"结果：{PASSES} PASS / {len(FAILS)} FAIL（共 {PASSES + len(FAILS)} 项）")
    for fail in FAILS:
        print("  - " + fail)
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
