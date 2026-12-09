#requires -Version 5.1
<#
.SYNOPSIS
    hand_bob release pipeline (the only allowed way to produce a package).
.DESCRIPTION
    1. Check version consistency: release.json / gradle.properties mod_version /
       HandBobMetadata.MOD_VERSION
    2. Stage by include whitelist; generate 版本信息.md
    3. Fail-closed scan: local paths / workspace name / stage names / internal tool
       names / TODO
    4. Zip into dist/
.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File tools\release\make_release.ps1
#>
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path))
Set-Location $project

function Fail([string]$msg) {
    Write-Host "[release] 拒绝出包：$msg" -ForegroundColor Red
    exit 1
}

# ---- 1. version consistency ----
$release = Get-Content 'release.json' -Raw -Encoding UTF8 | ConvertFrom-Json
$version = [string]$release.version
$props = @{}
Get-Content 'gradle.properties' -Encoding UTF8 | ForEach-Object {
    if ($_ -match '^\s*([^#=]+?)\s*=\s*(.*)$') { $props[$matches[1]] = $matches[2] }
}
$gradleVersion = $props['mod_version']
$metaSrc = Get-Content 'src\main\java\org\ibeet\handbob\HandBobMetadata.java' -Raw -Encoding UTF8
$codeVersion = ([regex]::Match($metaSrc, 'MOD_VERSION\s*=\s*"([^"]+)"')).Groups[1].Value
if ($gradleVersion -ne $version) { Fail "gradle.properties mod_version=$gradleVersion != release.json $version" }
if ($codeVersion -ne $version) { Fail "HandBobMetadata.MOD_VERSION=$codeVersion != release.json $version" }
Write-Host "[release] 版本一致：$version"

# ---- 2. staging ----
$staging = Join-Path 'dist' "_staging_$version"
if (Test-Path $staging) { Remove-Item $staging -Recurse -Force }
New-Item -ItemType Directory -Force $staging | Out-Null

foreach ($item in $release.include) {
    $src = Join-Path $project ([string]$item)
    if (-not (Test-Path $src)) { Fail "include 项不存在：$item（先跑 build.cmd build）" }
    Copy-Item $src (Join-Path $staging (Split-Path -Leaf $src))
}

$versionInfo = @"
# 版本信息（Hand Bob）

- 版本：$version
- 打包时间：$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
- 依赖：Minecraft $($release.dependencies.minecraft) / NeoForge $($release.dependencies.neoforge)
- 游戏侧目录名：$($release.dir_name)
- 许可证：$($release.license)
"@
Set-Content -Path (Join-Path $staging '版本信息.md') -Value $versionInfo -Encoding UTF8

# ---- 3. fail-closed scan ----
$forbiddenText = @($release.scan.forbidden_in_text_files)
$forbiddenJar = @($release.scan.forbidden_in_jar_entries)

Get-ChildItem $staging -File | ForEach-Object {
    $file = $_
    if ($file.Extension -eq '.jar') {
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $zip = [System.IO.Compression.ZipFile]::OpenRead($file.FullName)
        try {
            foreach ($entry in $zip.Entries) {
                foreach ($pat in $forbiddenJar) {
                    if ($entry.FullName -like "*$pat*") {
                        Fail "jar 条目命中内部路径：$($entry.FullName)（模式 $pat）"
                    }
                }
            }
        } finally {
            $zip.Dispose()
        }
    } else {
        $lines = Get-Content $file.FullName -Encoding UTF8
        for ($i = 0; $i -lt $lines.Count; $i++) {
            foreach ($pat in $forbiddenText) {
                if ($lines[$i] -like "*$pat*") {
                    Fail "$($file.Name) 第 $($i + 1) 行命中禁词：$pat"
                }
            }
        }
    }
}
Write-Host "[release] 扫描通过"

# ---- 4. zip ----
New-Item -ItemType Directory -Force 'dist' | Out-Null
$zipPath = Join-Path 'dist' "hand_bob-$version.zip"
if (Test-Path $zipPath) { Remove-Item $zipPath -Force }
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory(
    (Resolve-Path $staging).Path, (Join-Path (Resolve-Path 'dist') "hand_bob-$version.zip"))
Remove-Item $staging -Recurse -Force
Write-Host "[release] 出包：$zipPath"
