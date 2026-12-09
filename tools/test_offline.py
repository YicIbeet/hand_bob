#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Offline self-check for hand_bob (no game launch).

Locks invariants, not implementation strings:
  * identity / version single source (read from release.json, never hardcoded)
  * build + metadata wiring (toml placeholders, mixin registration, jar layout)
  * config keys <-> lang keys <-> defaults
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


def find_jdk() -> tuple[Path | None, Path | None]:
    home = Path.home() / ".jdks" / "temurin-21" / "bin"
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
    compile_result = subprocess.run(
        [str(javac), "-encoding", "UTF-8", "-d", str(out),
         str(SRC / "HandBobGate.java"),
         str(ROOT / "tools" / "selftest" / "HandBobGateSelfTest.java")],
        capture_output=True, text=True)
    if compile_result.returncode != 0:
        tail = (compile_result.stdout + compile_result.stderr).strip().splitlines()
        return False, (tail[-1] if tail else "javac 失败")
    run = subprocess.run([str(java), "-cp", str(out), "HandBobGateSelfTest"],
                         capture_output=True, text=True)
    lines = run.stdout.strip().splitlines()
    summary = lines[-1] if lines else "(no output)"
    return run.returncode == 0 and "13/13" in run.stdout, summary


def main() -> int:
    props = text("gradle.properties")
    release = json.loads(text("release.json"))
    version = str(release["version"])
    toml = text("src/main/resources/META-INF/neoforge.mods.toml")
    mixins = json.loads(text("src/main/resources/hand_bob.mixins.json"))
    build_gradle = text("build.gradle")
    entry = text("src/main/java/org/ibeet/handbob/HandBob.java")
    config = text("src/main/java/org/ibeet/handbob/HandBobConfig.java")
    gate = text("src/main/java/org/ibeet/handbob/HandBobGate.java")
    meta = text("src/main/java/org/ibeet/handbob/HandBobMetadata.java")
    item_mixin = text("src/main/java/org/ibeet/handbob/mixin/ItemInHandRendererMixin.java")
    game_mixin = text("src/main/java/org/ibeet/handbob/mixin/GameRendererMixin.java")
    lang_en = json.loads(text("src/main/resources/assets/hand_bob/lang/en_us.json"))
    lang_zh = json.loads(text("src/main/resources/assets/hand_bob/lang/zh_cn.json"))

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
    check("04 版本三处一致（gradle / release / HandBobMetadata，无字面量）",
          gradle_ver == release["version"] == code_ver,
          f"{gradle_ver} / {release['version']} / {code_ver}")

    check("05 运行时目标 21.1.244 / 编译基线 21.1.233",
          re.search(r"^neo_version=21\.1\.244$", props, re.M) is not None
          and re.search(r"^neo_version_compile=21\.1\.233$", props, re.M) is not None)

    # --- build ---------------------------------------------------------------
    check("06 构建名使用 mod_id", "archivesName = mod_id" in build_gradle)
    check("07 编译用 libs 白名单", "compileOnly fileTree(dir: 'libs'" in build_gradle)
    check("08 settings 根项目名", "rootProject.name = 'hand_bob'" in text("settings.gradle"))

    toml_placeholders = set(re.findall(r"\$\{([a-z_]+)\}", toml))
    gradle_placeholders = set(re.findall(r"^\s+([a-z_]+)\s*:", build_gradle, re.M))
    check("09 toml 占位符与 build.gradle 替换表完全一致（无未用占位）",
          toml_placeholders == gradle_placeholders,
          f"toml-only={toml_placeholders - gradle_placeholders} gradle-only={gradle_placeholders - toml_placeholders}")

    # --- metadata ------------------------------------------------------------
    check("10 displayTest = IGNORE_ALL_VERSION", 'displayTest="IGNORE_ALL_VERSION"' in toml)
    check("11 neoforge / minecraft 依赖都是 CLIENT",
          re.search(r'modId="neoforge".*?side="CLIENT"', toml, re.S) is not None
          and re.search(r'modId="minecraft".*?side="CLIENT"', toml, re.S) is not None)
    check("12 mixin 配置已登记", re.search(r'\[\[mixins\]\]\s*config="hand_bob\.mixins\.json"', toml) is not None)

    # --- mixin config --------------------------------------------------------
    check("13 mixin 包名", mixins.get("package") == "org.ibeet.handbob.mixin")
    registered = set(mixins.get("client") or [])
    present = {p.stem for p in (SRC / "mixin").rglob("*.java")}
    check("14 mixin 目录与注册表一一对应（全 client，无服务端 mixin）",
          registered == present and not mixins.get("mixins") and mixins.get("required") is True,
          f"present={present} registered={registered}")
    check("15 mixin compatibilityLevel = JAVA_21", mixins.get("compatibilityLevel") == "JAVA_21")

    # --- entry / config ------------------------------------------------------
    check("16 @Mod 只声明客户端", '@Mod(value = HandBob.MOD_ID, dist = Dist.CLIENT)' in entry)
    check("17 注册 CLIENT 配置", "ModConfig.Type.CLIENT" in entry and "HandBobConfig.SPEC" in entry)
    check("18 注册自动配置界面", "ConfigurationScreen::new" in entry)

    config_keys = set(re.findall(r'define(?:InRange)?\("([a-z0-9_]+)"', config))
    check("19 配置键 = 4 个（enabled / x / strength / rotations）",
          config_keys == CONFIG_KEYS, f"{sorted(config_keys)}")
    check("20 enabled 默认 true", 'define("enabled", true)' in config)
    check("21 apply_when_view_bobbing_off 默认 true",
          'define("apply_when_view_bobbing_off", true)' in config)
    check("22 strength 0.0-1.0 默认 1.0",
          'defineInRange("strength", 1.0D, 0.0D, 1.0D)' in config)
    check("23 rotations 默认 true", 'define("rotations", true)' in config)

    # --- gating: one pure function ------------------------------------------
    check("24 HandBobGate 不含 Minecraft 类型（可离线单测）",
          "shouldApply" in gate and "net.minecraft" not in gate)
    check("25 mixin 通过 HandBobGate.shouldApply 判定（不再内联三条 early-return）",
          "HandBobGate.shouldApply(" in item_mixin
          and "HandBobConfig.APPLY_WHEN_VIEW_BOBBING_OFF.get()" in item_mixin
          and "options.bobView().get()" in item_mixin
          and "if (!HandBobConfig.ENABLED.get())" not in item_mixin)

    # --- structural injection points ----------------------------------------
    check("26 GameRendererMixin 只砍 renderItemInHand 的手部 bobView",
          'method = "renderItemInHand"' in game_mixin
          and "bobView(Lcom/mojang/blaze3d/vertex/PoseStack;F)V" in game_mixin
          and 'value = "INVOKE"' in game_mixin)
    check("27 手部 bob 注入 renderHandsWithItems HEAD",
          'method = "renderHandsWithItems"' in item_mixin and 'at = @At("HEAD")' in item_mixin)
    check("28 复用 vanilla bob 数据源并乘 strength",
          "player.walkDist" in item_mixin and "player.oBob" in item_mixin
          and "Mth.lerp" in item_mixin and "* strengthF" in item_mixin)
    check("29 旋转受 rotations 控制（Z/X 各一次）",
          "Axis.ZP" in item_mixin and "Axis.XP" in item_mixin
          and "HandBobConfig.ROTATIONS.get()" in item_mixin)

    # --- lang: exactly one label + tooltip per config key --------------------
    expected_lang = {"hand_bob.configuration.title"}
    for key in CONFIG_KEYS:
        expected_lang |= {f"hand_bob.configuration.{key}", f"hand_bob.configuration.{key}.tooltip"}
    check("30 en_us 键集合与配置键一一对应", set(lang_en) == expected_lang,
          f"missing={sorted(expected_lang - set(lang_en))} extra={sorted(set(lang_en) - expected_lang)}")
    check("31 zh_cn 键集合与配置键一一对应", set(lang_zh) == expected_lang,
          f"missing={sorted(expected_lang - set(lang_zh))} extra={sorted(set(lang_zh) - expected_lang)}")

    # --- hygiene / structure -------------------------------------------------
    all_java = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in SRC.rglob("*.java"))
    check("32 没有 TODO", "TODO" not in all_java)
    check("33 没有本机路径", "C:\\Users" not in all_java and "AAAWorkersSpace" not in all_java)

    docs = [
        "docs/0.1.0-手部摇晃-计划.md",
        "docs/0.2.0-手部接管-计划.md",
        "docs/0.2.1-视角摇晃关闭时开关-计划.md",
        "docs/1.0.0-架构收敛-计划.md",
        "docs/当前状态.md",
        "docs/需求文档.md",
        "docs/测试规范.md",
        "docs/交接文档.md",
        "docs_release/安装说明.md",
    ]
    missing = [p for p in docs if not (ROOT / p).exists()]
    check("34 项目文档齐全", not missing, ", ".join(missing))

    # --- release metadata ----------------------------------------------------
    check("35 release.json mod_id / 目录名一致",
          release.get("mod_id") == "hand_bob" and release.get("dir_name") == "hand_bob")
    include_missing = [p for p in release.get("include", []) if not (ROOT / p).exists()]
    check("36 release include 的文件都存在", not include_missing, ", ".join(include_missing))
    check("37 release.json 没有无消费者字段 exclude", "exclude" not in release)
    check("38 死目录 testconfig/ 已删除", not (ROOT / "testconfig").exists())

    # --- jar / truth table ---------------------------------------------------
    jar_path = ROOT / f"build/libs/hand_bob-{version}.jar"
    if jar_path.exists():
        with zipfile.ZipFile(jar_path) as zf:
            names = set(zf.namelist())
            jar_toml = zf.read("META-INF/neoforge.mods.toml").decode("utf-8")
        expected_classes = {
            "org/ibeet/handbob/HandBob.class",
            "org/ibeet/handbob/HandBobConfig.class",
            "org/ibeet/handbob/HandBobGate.class",
            "org/ibeet/handbob/HandBobMetadata.class",
            "org/ibeet/handbob/mixin/GameRendererMixin.class",
            "org/ibeet/handbob/mixin/ItemInHandRendererMixin.class",
            "hand_bob.mixins.json",
            "META-INF/neoforge.mods.toml",
            "assets/hand_bob/lang/en_us.json",
            "assets/hand_bob/lang/zh_cn.json",
        }
        check("39 jar 内容齐全", expected_classes <= names, ", ".join(sorted(expected_classes - names)))
        check("40 jar 无内部目录", not any(n.startswith(("libs/", "tools/", "testconfig/")) for n in names))
        check("41 jar metadata 已展开且版本正确",
              "${" not in jar_toml and 'modId="hand_bob"' in jar_toml and f'version="{version}"' in jar_toml)
        check("42 jar 大小合理", jar_path.stat().st_size > 5_000, str(jar_path.stat().st_size))
    else:
        check("39-42 jar 检查（未构建，跳过）", True, str(jar_path))

    ok, detail = gate_truth_table()
    if ok is None:
        print(f"[SKIP] 门控真值表：{detail}")
        check("43 门控真值表（跳过：%s）" % detail, True)
    else:
        check("43 门控真值表 8 格 + strength 边界 = 13/13", ok, detail)

    print()
    print(f"结果：{PASSES} PASS / {len(FAILS)} FAIL（共 {PASSES + len(FAILS)} 项）")
    for fail in FAILS:
        print("  - " + fail)
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
