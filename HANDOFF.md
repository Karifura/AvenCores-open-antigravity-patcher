# 交接文档 —— Open AG Patcher 2.41

> 原始项目（引用地址）：<https://github.com/trustybird/AvenCores-open-antigravity-patcher>
> 本仓库（已发布）：<https://github.com/Karifura/AvenCores-open-antigravity-patcher>
> 发布页：<https://github.com/Karifura/AvenCores-open-antigravity-patcher/releases/tag/v2.41>
> 本地路径：`C:\Users\29656\Documents\deepseek-harness\default-workspace\AvenCores-open-antigravity-patcher`

这份文档写给接手维护的 AI / 操作者：现状是什么、怎么改版本、怎么重建、怎么再发版。

**写作纪律**：对外文档（README / 发布说明）只描述效果——「能解除 Antigravity 登录时的地区限制」，**不写实现方式、不写字节、不写定位细节**。实现细节只留在代码与提交历史里。

---

## 1. 一句话现状

已适配 Antigravity **2.41.1**（旧版本继续兼容）

## 2. 本次适配做了什么（仅内部记录，不写进对外文档）

- 2.40.0 改了后台服务里一段判定代码的编码方式，旧版工具因此判定「不支持的版本」而中止。
- 2.41.1 再次改了同一段编码：`has_valid_auth` 判定后的 token 挂载改为从栈上取两个字段写到 `[rax+0x60]` 与 `[rax+0x68]`，`je` 位移也从 0x2d 变成 0x47。旧门控匹配不上，因此新增独立子门 `MANAGER_GATE_X64_241`（通配 disp32），2.15–2.40 的三个旧子门原样保留。
- `source/patcher/manager/patcher.py` 里相应新增了覆盖新编码的匹配，并把旧编码保留为独立子门，所以 2.15–2.40 仍可处理。
- 处理效果与旧版一致：把「未通过」的判定结果改为「通过」，改写的 6 字节为 `c6 40 08 01 90 90`（`mov byte[rax+8],1; nop; nop`）。
- **必须保留**：匹配唯一性校验 + 不唯一就安全放弃 + 不引入任何硬编码偏移。
- 验证记录（2.41.1 实机二进制）：新门控唯一命中 1 处；副本上打补丁后状态回读为 patched；从备份还原与原文件哈希一致。
- CLI（`agy.exe` 1.2.16）资格屏门控也变了：旧门控匹配不上，新增 `CLI_GATE_X64_216`（`CLI_GATE` 的 MultiGate 首项），两个 `je` 改为 NOP。验证：副本上 4 字节变化、状态回读 patched、还原哈希一致。
- IDE 2.10.0：`main.js` 的 `resetIsTierGCPTos(),<x>.isGoogleInternal` 模式仍然唯一命中 1 处，无需改动。
- VS Code 扩展 1.14.0：bundle 被重新压缩，旧锚点全失效。新增 v2 锚（在 `patcher/vscode/patcher.py`）：PART1 用 `appendLine("[INSTALL] Checking Antigravity releases...")` 捕获接收者名后注入；PART2 用 `let <flag>=sa&&Ud&&a&&!Mi&&!g;` 改成 `let <flag>=false;`。打完补丁的 1.14.0 扩展通过 `node --check`。
- ARM64 未适配：2.41.1 的 arm64 `language_server`（Linux arm64 包）里旧 ARM64 门控 0 命中，且没有 `Eligibility check failed:` 字符串，新门控形态未定位。ARM64 用户目前会得到「不支持的版本」的安全放弃。

修改这类逻辑时的自检顺序：先只读扫描（确认唯一命中）→ 在副本上处理 → 校验状态回读 → 从备份还原 → 逐字节比对原文件。

## 3. 版本号的两处来源（必须同步）

| 位置 | 现在的值 | 作用 |
|---|---|---|
| `source/patcher/constants.py` | `VERSION = "2.41"` | 界面标题、关于页、更新检查 |
| `source/version.txt` | `filevers/prodvers=(2, 41, 0, 0)`、`FileVersion/ProductVersion='2.41'` | exe 文件属性 |

`tools/pack_release.py` 的 `read_version()` 先读 `constants.py` 的 `VERSION`，读不到才回退 `version.txt`，所以源码包名跟着 `VERSION` 走。改版本时三处一起改：上面两处 + `tools/publish_release.py` 的 `TAG / VERSION / ASSETS`。

## 4. 目录速览

```
AvenCores-open-antigravity-patcher/
├─ README.md                对外说明（纯中文，只写效果）
├─ RELEASE_NOTES_2.41.md    Release 正文（纯中文，只写效果）
├─ GITHUB_RELEASE.md        发版流程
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
│     ├─ manager/patcher.py ← 2.41 适配所在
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
git commit -m "release: 2.41"
git tag -f v2.41
$env:GH_TOKEN = "ghp_你的令牌"
python tools\publish_release.py
```

已存在的 Release 不会被重建，附件也不会被覆盖：改完说明后要更新正文用 `PATCH /repos/{owner}/{repo}/releases/{id}`，换附件先删旧附件再上传。细节与手动网页发布路径见 [`GITHUB_RELEASE.md`](GITHUB_RELEASE.md)。

## 6. 踩过的坑（别再踩）

1. **onefile 的 exe 不要在受限环境里跑冒烟测试**：解 `VCRUNTIME140.dll` 到临时目录会被拒（`fopen: Permission denied`）。要验证就用 `--onedir` 产物，或直接 `python source\main.py`。
2. **PowerShell 直接管道捕获子进程输出会失败**：报 `Access to the path '\\.\pipe\LOCAL\dotnet_...' is denied`。用 `Start-Process -Wait -RedirectStandardOutput/-RedirectStandardError`，或 `cmd /c "... > log 2>&1"`。
3. **git push 遇 schannel 证书吊销检查失败**：用 `git -c http.sslBackend=openssl push`（`publish_release.py` 已内置）。
4. **令牌只放环境变量**：不要写进 `.git/config`、不要提交、不要写进文档。`publish_release.py` 用 `push -u` 后会把令牌写进 `branch.main.remote`，发完必须执行
   `git config branch.main.remote origin && git config branch.main.merge refs/heads/main` 清掉。
5. **GitHub 令牌页面可能要求 sudo 二次确认**：若弹框，需账号本人输入口令，AI 不要代填。
6. **文档别写实现细节**：对外文字只讲效果，避免任何签名、偏移、字节序列的描述。

## 7. 验收清单

- [x] 未处理状态识别正确
- [x] 执行处理成功，可回读为「已处理」
- [x] 从备份还原后与原文件逐字节一致
- [x] 已处理的目标再次识别显示「已处理」，不是「未知」
- [x] exe `ProductVersion=2.41 / FileVersion=2.41`，横幅显示 `v2.41`
- [x] Release `v2.41` 在线，4 个附件 uploaded，正文纯中文且不含实现细节
