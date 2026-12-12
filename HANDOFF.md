# HANDOFF — 交给执行 AI 的交接文档

> 交接对象：负责把 **Open AG Patcher 1.3.9** 上传到 GitHub 的 AI / 操作者。
> 本机已把**代码、构建、打包、本地 git 提交**全部做完，**唯一没做的是联网推送**（本机没有任何 GitHub 凭据）。
> 路径一律用绝对路径，直接照抄即可。

---

## 1. 一句话任务

把 `C:\Users\29656\Documents\deepseek-harness\default-workspace\AvenCores-open-antigravity-patcher` 这个**已经 init + commit + tag 的本地仓库**推到 GitHub，并把 `release/` 里的 4 个文件挂成 `v1.3.9` 的 Release 附件。

---

## 2. 当前状态（已核实）

| 项 | 值 |
|---|---|
| 仓库根目录 | `C:\Users\29656\Documents\deepseek-harness\default-workspace\AvenCores-open-antigravity-patcher` |
| git 状态 | 已 `git init -b main`，工作区干净，59 个跟踪文件 |
| 提交 | `db386b5` — `fix(manager): support Antigravity 2.40.0 disp32 gate encoding; release 1.3.9`（root commit） |
| 标签 | `v1.3.9`（轻量 tag，已指向 db386b5） |
| 远端 | 无（`origin` 未配置，等你加） |
| 本地 git 身份 | `user.name=AvenCores`、`user.email=avencores@users.noreply.github.com`（可改） |
| 关键本地配置 | `http.sslBackend=openssl`（**必须保留**，原因见 §6.1） |
| gh CLI | **未安装** |
| 凭据 | **无**：无 `~/.git-credentials`、GCM 无账号、`~/.ssh` 只有 `known_hosts`、`GH_TOKEN`/`GITHUB_TOKEN` 均为空 |

### 发布资产（`release/`，已生成并校验）

| 文件 | 说明 |
|---|---|
| `Open_AG_Patcher_Windows.exe` | 8,953,118 字节，SHA256 `4d0163523850a73112dd4b96e00caea6afd3f714ecf9e406683c06fbbe95030e`（**固定不变**） |
| `Open_AG_Patcher_1.3.9_src.zip` | 源码包，约 27 万字节；**哈希以 `release/SHA256SUMS.txt` 为准** |
| `RELEASE_NOTES_1.3.9.md` | Release 描述正文（可不上传） |
| `SHA256SUMS.txt` | 上面两行的权威校验和，随每次 `pack_release.py` 重算 |

> 为什么源码 zip 的哈希不在本文写死：zip 里装着 `HANDOFF.md` / `README.zh-CN.md` 这些文档，只要文档改一个字 zip 哈希就变（自引用死循环）。**任何校验都以 `release/SHA256SUMS.txt` 与 GitHub Release 页面上的实际文件为准。**

exe 元数据已核对：`ProductVersion=1.3.9`、`FileVersion=1.3.9`、`FileDescription=Open AG Patcher`、内嵌 `requireAdministrator` 清单、图标已打。
源码 zip 是干净包（61 条目，无 `build/dist/release/__pycache__`，含 `source/vendor/packaging`，解压即可 `python source/main.py`）。

---

## 3. 阻塞点：需要一份 GitHub 凭据

三选一，任选其一即可解除阻塞（**不要在本机尝试交互式 `gh auth login`**，没有 gh，且浏览器回调在沙箱里走不通）：

1. **PAT（推荐）**：一个有 `repo` 权限的 classic token（`ghp_...`）或 fine-grained token（需 *Contents: read/write* + *Administration: read/write*，用于建仓库）。
2. **已经建好的空仓库地址 + 可推送凭据**：例如 `https://<user>:<token>@github.com/<user>/AvenCores-open-antigravity-patcher.git`。
3. **网页手动上传**：见 §5.3，不需要任何本机凭据。

---

## 4. 路径 A：一条命令发完（推荐）

```powershell
$py = "C:\Users\29656\AppData\Local\Programs\Python\Python312\python.exe"
$env:GH_TOKEN = "ghp_xxxxxxxxxxxxxxxx"          # repo 权限
cd C:\Users\29656\Documents\deepseek-harness\default-workspace\AvenCores-open-antigravity-patcher
& $py tools\publish_release.py
```

`tools/publish_release.py` 会依次做（幂等，可重复跑）：

1. `GET /user` → 拿到 `login`
2. `GET /repos/{login}/AvenCores-open-antigravity-patcher` → 不存在就 `POST /user/repos` 建公开仓库
3. `git push -u <带 token 的 url> main --force` + 推 `refs/tags/v1.3.9`
4. `POST /releases` → 用 `RELEASE_NOTES_1.3.9.md` 作为正文，建 `v1.3.9`（非草稿）
5. 逐个上传 4 个附件到 `upload_url`（已存在则跳过）

想换仓库名：`$env:REPO_NAME = "my-fork-name"`。
**跑完后立刻 `$env:GH_TOKEN = ""` 清掉环境变量**，不要写进任何文件。

---

## 5. 路径 B/C：手动推 + 手动发

### 5.1 纯 git 推送

```powershell
cd C:\Users\29656\Documents\deepseek-harness\default-workspace\AvenCores-open-antigravity-patcher

git -c http.sslBackend=openssl remote add origin https://github.com/<USER>/AvenCores-open-antigravity-patcher.git
git -c http.sslBackend=openssl push -u origin main
git -c http.sslBackend=openssl push origin refs/tags/v1.3.9
```

首次推送会要求账号密码 → 用户名填 GitHub 用户名，密码填 **PAT**（GitHub 早已不接受账号密码）。

### 5.2 gh CLI（若你愿意先装）

```powershell
winget install --id GitHub.cli -e
gh auth login --hostname github.com --git-protocol https --web
cd C:\Users\29656\Documents\deepseek-harness\default-workspace\AvenCores-open-antigravity-patcher
gh repo create AvenCores-open-antigravity-patcher --public --source . --remote origin --push
gh release create v1.3.9 "release/Open_AG_Patcher_Windows.exe" "release/Open_AG_Patcher_1.3.9_src.zip" "release/SHA256SUMS.txt" "release/RELEASE_NOTES_1.3.9.md" --title "Open AG Patcher 1.3.9" --notes-file RELEASE_NOTES_1.3.9.md
```

### 5.3 完全手动（不碰本机 git）

1. 在 GitHub 网页新建仓库 `AvenCores-open-antigravity-patcher`（Public，不要勾 README/.gitignore/license）。
2. 打开 `release/Open_AG_Patcher_1.3.9_src.zip` 解压，把里面的 `open-antigravity-patcher-1.3.9/` **内容**（不是外层目录）拖进网页 **Add file → Upload files**，提交到 `main`。
3. Releases → **Draft a new release** → tag 填 `v1.3.9` → 标题 `Open AG Patcher 1.3.9` → 描述粘贴 `RELEASE_NOTES_1.3.9.md` 全文。
4. 附件拖入：`Open_AG_Patcher_Windows.exe`、`Open_AG_Patcher_1.3.9_src.zip`、`SHA256SUMS.txt`。
5. Publish release。

> 注意：手动网页上传会丢掉 `db386b5` 这条提交历史与 `v1.3.9` tag 的 git 对象，但 Release 页面照样能用。优先选路径 A/B。

---

## 6. 环境坑（照做，别重新踩）

### 6.1 git 的 HTTPS 必须走 OpenSSL，否则 100% 失败

```text
fatal: unable to access 'https://github.com/...': schannel: AcquireCredentialsHandle failed:
SEC_E_NO_CREDENTIALS (0x8009030e) - 安全程序包没有可用的凭证
```

本机沙箱挡住了 Windows 凭据存储，schannel 拿不到客户端凭据。**所有 git 网络命令都加 `-c http.sslBackend=openssl`**（已写进仓库本地配置，`git -c` 只是保险）。加上之后 `git ls-remote https://github.com/trustybird/AvenCores-open-antigravity-patcher` 可以正常返回 refs（已实测）。

### 6.2 PowerShell 直接跑外部程序会撞命名管道拒绝

```text
ResourceUnavailable: 程序'cmd.exe'运行失败： Access to the path '\\.\pipe\LOCAL\dotnet_...' is denied.
[sandbox: file access denied under workspace-write mode]
```

把命令写进 `.cmd` 文件，再 `cmd /c "script.cmd > log 2>&1"`，最后读 log：

```powershell
Set-Content "$env:TEMP\run.cmd" "git ... 2>&1`r`necho done" -Encoding ascii
cmd /c "`"$env:TEMP\run.cmd`" > `"$env:TEMP\run.log`" 2>&1"
Get-Content "$env:TEMP\run.log"
```

### 6.3 Python / 构建环境

- 解释器：`C:\Users\29656\AppData\Local\Programs\Python\Python312\python.exe`（本机 3 个 Python 都没装 `packaging`，所以源码里 vendor 了一份）。
- PyInstaller 相关轮子被解压到 `C:\Users\29656\Documents\deepseek-harness\default-workspace\.builddeps`（pyinstaller 6.22.3、hooks-contrib、altgraph、pefile、pywin32-ctypes、setuptools），构建时用 `PYTHONPATH=.builddeps;source\vendor`。
- **不要试图在沙箱里跑 onefile 的 exe 做冒烟测试**：会把 `VCRUNTIME140.dll` 解到临时目录时被拒（`fopen: Permission denied`）。要验证就用 `--onedir` 产物跑（本次已用 onedir 验证：菜单显示 `v1.3.9`，正确识别 `Antigravity 2.0 / 2.40.0 / 219.8 MB`）。

---

## 7. 代码改动（发布内容的实质）

只有一个功能改动，位于 `source/patcher/manager/patcher.py:92-126`：

```python
MANAGER_GATE_X64 = Gate(
    rb"\x80\x78\x08\x00\x74.\x48\x8b\x94\x24\x90\x00\x00\x00\x48\x89\x50\x60",   # 2.40.0 未打补丁
    rb"\xc6\x40\x08\x01\x90\x90\x48\x8b\x94\x24\x90\x00\x00\x00\x48\x89\x50\x60", # 2.40.0 已打补丁
    b"\xc6\x40\x08\x01\x90\x90",
    offset=0,
    desc="hasValidAuth=true (x64)",
)
```

- 旧短格式签名保留为 `MANAGER_GATE_X64_SHORT`，通过 `MultiGate(MANAGER_GATE_X64, MANAGER_GATE_X64_SHORT)` 组合（即 `MANAGER_GATE_X64_ANY`），再与 ARM64 合成 `MANAGER_GATE`。
- 严格唯一性校验、「不唯一/找不到就安全放弃」、无固定偏移 —— 三条原有安全性质全部保留。
- 另：`source/main.py:4-6` 加了 `sys.path.insert(0, .../vendor)` 引导；`source/patcher/constants.py` 版本 → `1.3.9`；`source/version.txt` 同步 1,3,9,0。
- 已有验证：副本上 `unpatched → patched(6 字节，实际 5 个字节值变化，0x582 原值已是 08) → restore 后逐字节一致`；真实二进制当前处于 **已打补丁** 状态（`long_patched` 命中 1 次 @`0x23be580`，旁有 `language_server.exe.agybak`）。

**不要做的事**：不要再去给真实 `language_server.exe` 打补丁/回滚（已完成且正在使用）；不要提交 `release/*.exe|zip`（`.gitignore` 已排除，只作 Release 附件）；不要为了"看起来更新"乱改版本号（改了就得重构建 exe 与 zip）。

---

## 8. 验收清单（DoD）

发布完成后逐条打勾，并把结果回填到本文件末尾：

- [ ] `git ls-remote https://github.com/<USER>/AvenCores-open-antigravity-patcher` 能看到 `refs/heads/main` 与 `refs/tags/v1.3.9`
- [ ] 仓库首页能看到 `README.md`、`README.zh-CN.md`、`source/`、`tools/`
- [ ] `v1.3.9` Release 页面存在，标题 `Open AG Patcher 1.3.9`，正文是俄/中双语说明
- [ ] 三个附件在页面可下载：exe 为 `8,953,118` 字节，zip 与 `SHA256SUMS.txt` 大小与本地 `release/` 内文件一致
- [ ] 下载 `SHA256SUMS.txt` 与两个附件，本地 `Get-FileHash -Algorithm SHA256` 与文件内两行一致（exe 必须是 `4d0163…5030e`）
- [ ] 下载 exe 双击：弹 UAC，菜单标题行显示 `v1.3.9`，`Antigravity 2.0` 一栏显示 `already patched`（不是 `unknown`，更不是 `gate signature not found`）

---

## 9. 回滚 / 收尾

- 推送错了：`git -c http.sslBackend=openssl push origin --delete v1.3.9`，再在网页删 Release。
- 本地一切都可重来：`release/` 可由 `python tools/pack_release.py` 重建（需先有 `source/dist/Open_AG_Patcher_Windows.exe`；重建 exe 用 `source/build_windows.bat`）。
- 工作区里 `_smoketmp\_MEI00002aec2`（空目录）与 `pip.log` / `pip2.log` 是沙箱残留（被进程/ACL 占用），与发布无关，可忽略。

---

## 10. 回填区（执行者填写）

```text
执行时间：
使用路径：A / B / C
仓库地址：
Release 地址：
附件校验：exe OK?  zip OK?
exe 冒烟结果（版本行 / Antigravity 2.0 状态）：
遗留问题：
```
