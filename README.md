# 🔑 Open AG Patcher 2.40（纯中文说明）

> **原始项目 / 引用地址：<https://github.com/trustybird/AvenCores-open-antigravity-patcher>**
> 本仓库是它的修复与中文重写版：<https://github.com/Karifura/AvenCores-open-antigravity-patcher>
> 当前版本：**2.40** · 发布说明：[`RELEASE_NOTES_2.40.md`](RELEASE_NOTES_2.40.md)

Open AG Patcher 是一个本地命令行补丁器：在字节/文本层面修改 Antigravity 各组件的校验逻辑，让 `Antigravity 2.0`、`Antigravity IDE`、`Antigravity CLI (agy)`、以及 VS Code 的 `google.google-antigravity` 扩展解除区域锁与授权校验。
**所有改动都可回滚**：打补丁前自动生成备份，菜单里的 RESTORE 分支可逐项还原。

---

## ⭐ 功能

- 自动搜索已安装的 Antigravity 2.0、Antigravity IDE、Antigravity CLI（`agy`）、VS Code 扩展，覆盖标准安装路径与 Windows 注册表。
- **启动时自动检查更新**，也可在菜单 TOOLS → `9` 手动检查。
- **Antigravity CLI 补丁**：去掉 `Eligibility Check` 提示屏，x86-64 / ARM64 双架构按字节签名匹配，带备份与回滚。
- **Antigravity Manager（`language_server`）补丁**：把授权校验改成 `hasValidAuth=true`，同样按字节签名匹配、双架构支持。
- **VS Code 扩展补丁**：在 `extension.js` 中注入 guard，阻止扩展重新下载并覆盖已打补丁的二进制；同时关闭 release 通道变更检查（`isChannelChanged -> false`），并顺带对 `~/.gemini/bin/antigravity` 应用 CLI 补丁。
- 支持 Linux（`/usr/share/antigravity-ide`、`dpkg`/`rpm`/`package.json` 取版本）与 macOS（`/Applications`、`~/Applications` 的 `.app`，改完 `main.js` 后 ad-hoc 重签名）。
- 修改前自动备份；POSIX 平台用 `tempfile.mkstemp` + `os.replace` 原子替换，运行中的进程不会阻塞写入（不出现 `ETXTBSY`），保留可执行位与属主，拒绝处理符号链接（`source/patcher/utils/atomic.py`）。
- 彩色输出；Windows 上自动请求 UAC，Linux 上提示 `sudo`。
- 打补丁前校验最低版本（IDE ≥ `2.1.1`、Antigravity 2.0 ≥ `2.5.0`）。
- 能识别「已经打过补丁」，并询问是否重复应用。

---

## 🆕 2.40 更新要点

- **修复 Antigravity 2.40.0 报「找不到门签名（不支持的版本？）」**：2.40 把令牌装载编译成 `disp32` 形式
  （`48 8b 94 24 90 00 00 00` = `mov rdx,[rsp+0x90]`），旧签名里的短格式 `48 8b <reg> 24` 一次都匹配不上，于是报 `gate signature not found (unsupported version?)` 并中止。
  - `MANAGER_GATE_X64` 现在同时覆盖两种编码：2.40 的新签名 + 旧短签名（2.15–2.39）作为独立子门，老版本照旧可打。
  - 补丁语义不变：`cmp byte [rax+8],0` → `mov byte [rax+8],1`，即 6 字节 `c6 40 08 01 90 90`；严格唯一性校验与「不唯一就安全放弃」的行为保留，**没有硬编码偏移**。
  - 已在 `Antigravity 2.40.0`（`language_server.exe`，219.8 MB）上验证：打补丁前显示未打补丁 → 打补丁后显示已打补丁 → 从备份回滚后与原文件逐字节一致。
- **`packaging` 依赖已内置**（`source/vendor/packaging`），纯净 Python 环境无需 `pip install` 即可运行。
- 版本号：`2.40`。

---

## 🚀 使用方法

1. 先完全关闭 Antigravity IDE 或 Antigravity 2.0。
2. 以管理员身份运行补丁器（脚本会在需要时自行请求提权）。
3. 在菜单中选择操作：

| 菜单项 | 说明 |
|---|---|
| **PATCH** | |
| `1` Antigravity IDE patch | 修改 `main.js`，绕过区域锁（`isGoogleInternal`） |
| `2` Antigravity 2.0 patch | 修改 `language_server` 二进制（Antigravity Manager） |
| `3` Antigravity CLI (agy) patch | 修改 `agy` / `agy.exe`（解锁 agy 工具） |
| `4` Antigravity VS Code Patch | 修改 `google.google-antigravity` 的 `extension.js` + `~/.gemini/bin/antigravity`（需先打好第 2 项） |
| **RESTORE** | |
| `5` Antigravity IDE | 从备份还原 `main.js` |
| `6` Antigravity 2.0 | 从备份还原 `language_server` |
| `7` Antigravity CLI | 从备份还原 `agy` / `agy.exe` |
| `8` Antigravity VS Code extension | 从备份还原 `extension.js`（及 `~/.gemini/bin` 下的二进制） |
| **TOOLS** | |
| `9` Check for updates | 到 GitHub 检查新版本 |
| `10` Open GitHub repository | 浏览器打开项目主页 |
| `11` Select custom path | 手动指定应用目录或文件（IDE / 2.0 / CLI / VS Code 扩展） |
| `12` About program | 显示程序与作者信息 |
| **`0` Exit** | 退出 |

从源码运行：

```bash
python main.py
```

指定路径运行（适用于路径非默认、或自动搜索不到的情况）：

```bash
# Windows
python main.py "C:\Users\<用户名>\AppData\Local\Programs\Antigravity IDE"
python main.py "C:\Users\<用户名>\AppData\Local\Programs\Antigravity\resources\bin\language_server.exe"
python main.py "C:\Users\<用户名>\AppData\Local\agy\bin\agy.exe"

# Linux
python main.py /usr/share/antigravity-ide
python main.py /opt/Antigravity/resources/bin/language_server
python main.py /usr/local/bin/agy

# macOS
python3 main.py "/Applications/Antigravity IDE.app"
python3 main.py "/Applications/Antigravity.app"
python3 main.py /usr/local/bin/agy
```

> 若 `main.js` 或 `language_server` 就在脚本旁边，可省略路径，会自动发现。

### 🍎 macOS 补充

官方 Release 只提供 Windows 产物，macOS 请从源码运行或自行构建：

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r source/requirements.txt
python3 source/main.py "/Applications/Antigravity.app"
```

自行构建后：

```bash
cd source/dist
chmod +x Open_AG_Patcher_macOS
sudo ./Open_AG_Patcher_macOS
xattr -dr com.apple.quarantine Open_AG_Patcher_macOS   # 被 Gatekeeper 拦住时
```

打完补丁后 `.app` 会自动 ad-hoc 重签名（`codesign --force --deep --sign -`），确认方法：

```bash
codesign -dv /Applications/Antigravity.app 2>&1 | grep Signature
# 期望：Signature=adhoc
```

---

## ❓ 具体改了什么

| 目标 | 改动 |
|---|---|
| Antigravity IDE | `main.js` 中 `resetIsTierGCPTos(),this.XXX.isGoogleInternal` → `resetIsTierGCPTos(),true`；随后清理 VS Code 缓存目录（`CachedData`、`Code Cache/js`）强制重编译 |
| Antigravity 2.0（`language_server`） | `cmp byte [rax+8],0` → `mov byte [rax+8],1`（6 字节 `c6 40 08 01 90 90`），即 `hasValidAuth=true`；2.40.0 的 `disp32` 编码由新签名覆盖 |
| Antigravity CLI（`agy`） | 按字节签名跳过 eligibility 校验分支，x86-64 / ARM64 各一套 |
| VS Code 扩展 | `extension.js` 注入「已打补丁则不再下载覆盖」的 guard + `isChannelChanged -> false` |
| 所有目标 | 修改前写 `<文件名>.agybak` / `.vscodebak` / `.idebak` 等备份；RESTORE 分支逐项还原 |

---

## 🔍 搜索与识别逻辑

- **Antigravity IDE**：Windows 走注册表 + 默认安装目录；Linux 走 `/usr/share/antigravity-ide` 并用 `dpkg` / `rpm` / `package.json` 取版本；macOS 走 `.app` 内 `package.json`。
- **Antigravity 2.0**：定位 `resources/bin/language_server(.exe)`。
- **Antigravity CLI**：`~/.agy/bin/agy`、`~/.gemini/bin/antigravity` 及 PATH。
- **VS Code 扩展**：`~/.vscode/extensions/google.google-antigravity-*`。
- **已打补丁检测**：先匹配「已打补丁」签名，命中即显示 `already patched`，不会重复写入；两个签名都匹配不到时明确报「找不到签名（不支持的版本？）」，绝不盲写。

---

## 🛡️ 权限

- **Windows**：自动请求 UAC（发布版 exe 内嵌 `requireAdministrator` 清单）。
- **Linux/macOS**：需要写系统目录时提示用 `sudo` 重跑。

---

## 🛠️ 从源码构建

```bash
cd source
pip install -r requirements.txt        # packaging（已内置 vendor 时可跳过）
pip install pyinstaller

# Windows（或直接双击 source/build_windows.bat）
pyinstaller --onefile --uac-admin --icon=icon.ico --name="Open_AG_Patcher_Windows" \
  --noupx --clean --version-file=version.txt \
  --paths=vendor --hidden-import=packaging --hidden-import=packaging.version main.py

# Linux
pyinstaller --onefile --icon=icon.ico --name="Open_AG_Patcher_Linux" \
  --hidden-import=packaging --hidden-import=packaging.version main.py

# macOS (Universal2)
pyinstaller --onefile --name="Open_AG_Patcher_macOS" --target-arch universal2 \
  --hidden-import=packaging --hidden-import=packaging.version main.py
```

打包发布物（exe + 源码 zip + 校验和）：

```bash
python tools/pack_release.py     # 产物写入 release/
```

---

## 📁 项目结构

- `source/main.py` — 入口：权限检查后交给 CLI。
- `source/patcher/`
  - `constants.py` — 全局常量、正则/字节签名、版本号
  - `cli.py` — 菜单与输入处理
  - `utils/` — 控制台着色、提权、POSIX 权限、哈希、原子替换（`atomic.py`）
  - `ide/` — Antigravity IDE（`main.js`）搜索与补丁
  - `agy/` — Antigravity CLI（`agy`/`agy.exe`）搜索与字节补丁
  - `manager/` — Antigravity Manager（`language_server`）搜索与字节补丁
  - `vscode/` — VS Code 扩展（`extension.js`）与 `~/.gemini/bin` 补丁
- `source/vendor/packaging/` — 内置依赖，免 `pip install`
- `source/build_windows.bat` — 一键 Windows 构建
- `source/icon.ico`、`source/version.txt` — 图标与版本资源
- `tools/pack_release.py` — 发布包生成；`tools/publish_release.py` — 一键发布到 GitHub
- `test-agy/` — CLI 相关测试脚手架

---

## ⚙️ 环境要求

- Python 3.x（3.10+ 推荐）
- 依赖：`packaging`（已内置，可不用装）
- 系统：Windows / Linux / macOS
- 最低版本：Antigravity 2.0 ≥ `2.5.0`，Antigravity IDE ≥ `2.1.1`

---

## 📜 许可与出处

GPL-3.0，全文见 [`LICENSE`](LICENSE)。

- 原始项目（引用地址）：<https://github.com/trustybird/AvenCores-open-antigravity-patcher>
- 部分实现参考 [eligibility-antigravity-patcher](https://github.com/QNIX-Dev/eligibility-antigravity-patcher)（MIT）

保留原作者权利与出处；本次修改仅补充 Antigravity 2.40.0 的 `disp32` 门签名兼容与中文文档。
