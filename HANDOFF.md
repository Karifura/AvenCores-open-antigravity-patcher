# 交接文档 —— Open AG Patcher 2.40

> 原始项目（引用地址）：<https://github.com/trustybird/AvenCores-open-antigravity-patcher>
> 本仓库（已发布）：<https://github.com/Karifura/AvenCores-open-antigravity-patcher>
> 发布页：<https://github.com/Karifura/AvenCores-open-antigravity-patcher/releases/tag/v2.40>
> 本地路径：`C:\Users\29656\Documents\deepseek-harness\default-workspace\AvenCores-open-antigravity-patcher`

这份文档写给接手维护的 AI/操作者：现状是什么、改了什么、怎么重建、怎么再发版。

---

## 1. 一句话现状

代码已修好（Antigravity 2.40.0 的 `disp32` 门签名），exe 已重建（`ProductVersion=2.40`），源码包已打好，仓库与 `v2.40` Release 已在线，4 个附件齐全。

## 2. 这次修复的根因（不要改回去）

Antigravity **2.40.0** 的 `language_server.exe`（219.8 MB）一打补丁就报
`gate signature not found (unsupported version?)`。原因是 2.40 把「读令牌」那段从短格式地址改成了 `disp32`：

```
80 78 08 00                  cmp  byte [rax+8], 0
74 2d                        je   <skip>
48 8b 94 24 90 00 00 00      mov  rdx, [rsp+0x90]     ← 2.40 用 disp32
48 89 50 60                  mov  [rax+0x60], rdx
```

旧签名写死 `48 8b <reg> 24`（1 字节偏移），在 2.40 一次都匹配不上。

`source/patcher/manager/patcher.py` 里现在是这样：

- `MANAGER_GATE_X64`（2.40 编码，主门）
  - 未打补丁：`\x80\x78\x08\x00\x74.\x48\x8b\x94\x24\x90\x00\x00\x00\x48\x89\x50\x60`
  - 已打补丁：`\xc6\x40\x08\x01\x90\x90\x48\x8b\x94\x24\x90\x00\x00\x00\x48\x89\x50\x60`
  - 写入：`6 字节 c6 40 08 01 90 90`（`cmp byte [rax+8],0` → `mov byte [rax+8],1`，即 `hasValidAuth=true`），`offset=0`
- `MANAGER_GATE_X64_SHORT`（旧短签名，2.15–2.39 照旧可打）作为额外子门挂在同一目标上。

**必须保留**：严格唯一性校验 + 不唯一就安全放弃 + **没有硬编码偏移**。改签名时不要引入固定 offset。

## 3. 版本号的两处来源（必须同步）

| 位置 | 现在的值 | 作用 |
|---|---|---|
| `source/patcher/constants.py` | `VERSION = "2.40"` | 界面标题、About、更新检查 |
| `source/version.txt` | `filevers/prodvers=(2, 40, 0, 0)`、`FileVersion/ProductVersion='2.40'` | exe 文件属性 |

`tools/pack_release.py` 的 `read_version()` 会先读 `constants.py` 的 `VERSION`（正则），读不到才回退 `version.txt` 三元组，所以源码包名跟着 `VERSION` 走。

改版本时：改这两处 → 重建 exe → 重新打包 → 改 `tools/publish_release.py` 的 `TAG/VERSION/ASSETS` → 重发。

## 4. 目录速览

```
AvenCores-open-antigravity-patcher/
├─ README.md                纯中文说明（含引用地址）
├─ RELEASE_NOTES_2.40.md    Release 正文（纯中文）
├─ GITHUB_RELEASE.md        发版流程（纯中文）
├─ HANDOFF.md               本文档
├─ Open_AG_Patcher.cmd      免安装启动器（cd source && python main.py）
├─ LICENSE                  GPL-3.0（保留原作者版权）
├─ source/
│  ├─ main.py               入口（已加 vendor 引导）
│  ├─ version.txt           exe 版本资源
│  ├─ build_windows.bat     onefile + UAC 清单构建
│  ├─ icon.ico
│  ├─ vendor/packaging/     内置依赖，干净环境免 pip install
│  └─ patcher/
│     ├─ constants.py       版本、最小支持版本、下载地址
│     ├─ manager/patcher.py ← 本次修复的核心
│     ├─ ide/ cli/ vscode/  其余三个目标
│     └─ utils/             console（横幅）、update（更新检查）、backup 等
├─ tools/
│  ├─ pack_release.py       生成 release/（exe 副本 + 源码包 + 校验和 + 说明）
│  └─ publish_release.py    建仓库 → 推 main → 推标签 → 建 Release → 传附件
└─ release/                 发布件（exe / src.zip / SHA256SUMS.txt / notes）
```

## 5. 重建与再发版（最短路径）

```powershell
cd AvenCores-open-antigravity-patcher\source
python -m PyInstaller --onefile --uac-admin --clean --noupx --icon=icon.ico `
  --name=Open_AG_Patcher_Windows --version-file=version.txt `
  --paths=vendor --hidden-import=packaging --hidden-import=packaging.version main.py

cd ..
python tools\pack_release.py

git add -A
git commit -m "release: 2.40"
git tag v2.40
$env:GH_TOKEN = "ghp_你的令牌"
python tools\publish_release.py
```

细节与手动网页发布路径见 [`GITHUB_RELEASE.md`](GITHUB_RELEASE.md)。

## 6. 踩过的坑（别再踩）

1. **onefile 的 exe 不要在沙箱/受限环境里跑冒烟测试**：解 `VCRUNTIME140.dll` 到临时目录会被拒（`fopen: Permission denied`）。要验证就用 `--onedir` 产物，或用 `python source\main.py` 直接跑。
2. **PowerShell 直接管道捕获子进程输出会失败**：报 `Access to the path '\\.\pipe\LOCAL\dotnet_...' is denied`。用 `Start-Process -Wait -RedirectStandardOutput/-RedirectStandardError`，或 `cmd /c "... > log 2>&1"`。
3. **git push 遇 schannel 证书吊销检查失败**：用 `git -c http.sslBackend=openssl push`（`publish_release.py` 已内置）。
4. **令牌只放环境变量**：不要写进 `.git/config`、不要提交、不要写进文档。仓库里 `git remote` 必须是 `https://github.com/Karifura/AvenCores-open-antigravity-patcher.git`（无凭据）。
5. **GitHub 令牌页面可能要求 sudo 二次确认**：若弹框，需账号本人输入口令，AI 不要代填。

## 7. 验收清单

- [x] `get_status`（2.40 副本）== 未打补丁
- [x] `do_patch_manager`（副本）→ 已打补丁，改动 6 字节
- [x] `do_restore_manager`（副本）→ 未打补丁，回滚后与原文件逐字节一致
- [x] 已打补丁的 2.40 二进制识别为 `patched`，不是 `unknown`
- [x] exe `ProductVersion=2.40 / FileVersion=2.40`，横幅显示 `v2.40`
- [x] Release `v2.40` 在线，4 个附件 uploaded，正文纯中文
