# Open AG Patcher 2.40

> 原始项目（引用地址）：<https://github.com/trustybird/AvenCores-open-antigravity-patcher>
> 本仓库：<https://github.com/Karifura/AvenCores-open-antigravity-patcher>

## 本次修复：Antigravity 2.40.0 报「找不到门签名（不支持的版本？）」

在 Antigravity **2.40.0** 中，`language_server.exe`（219.8 MB）一打补丁就中止，提示
`gate signature not found (unsupported version?)`。原因是 2.40 把「读取令牌」这一小段编译成了
`disp32` 形式：

```
80 78 08 00                  cmp  byte [rax+8], 0
74 2d                        je   <skip>
48 8b 94 24 90 00 00 00      mov  rdx, [rsp+0x90]     ← 2.40 用 disp32 偏移
48 89 50 60                  mov  [rax+0x60], rdx
```

而旧的管理器门签名写死了短格式 `48 8b <reg> 24`（只有 1 字节偏移），在 2.40 上一次都匹配不上，
于是补丁器判定「不支持的版本」并退出。

## 改了什么（`source/patcher/manager/patcher.py`）

`MANAGER_GATE_X64` 换成同时覆盖两种编码的双签名（未打补丁 + 已打补丁各一份）：

- 未打补丁：`80 78 08 00 74 . 48 8b 94 24 90 00 00 00 48 89 50 60`
- 已打补丁：`c6 40 08 01 90 90 48 8b 94 24 90 00 00 00 48 89 50 60`

旧的短签名保留为 `MANAGER_GATE_X64_SHORT` 并挂到额外子门，所以 2.15–2.39 照样能打。
补丁语义完全没变：仍是把 `cmp byte [rax+8],0` 改成 `mov byte [rax+8],1`
（6 字节 `c6 40 08 01 90 90`，即 `hasValidAuth = true`）。
严格唯一性校验与「不唯一就安全放弃」的行为一并保留，**没有任何硬编码偏移**。

## 其他

- `packaging` 依赖打入发布包（`source/vendor/packaging`），纯净 Python 环境免 `pip install`。
- 版本号统一为 **2.40**（程序菜单标题、exe 文件属性、源码包命名）。

## 验证（Antigravity 2.40.0，`language_server.exe` 219.8 MB）

| 步骤 | 结果 |
|---|---|
| 打补丁前看状态 | `unpatched`（未打补丁） |
| 应用补丁 | `patched`，命中 `0x23be580`，写入 6 字节 |
| 从备份回滚 | `unpatched`，回滚后与原文件逐字节一致 |
| 再次识别 | 显示 `patched`，不再出现 `unknown` |

## 附件

- `Open_AG_Patcher_Windows.exe` — Windows x64 可执行文件（onefile，内嵌 UAC `requireAdministrator` 清单）
- `Open_AG_Patcher_2.40_src.zip` — 源码包（解压后 `python source/main.py` 即可运行，无需装依赖）
- `SHA256SUMS.txt` — 校验和

使用前请先完全退出 Antigravity IDE / Antigravity 2.0；打完补丁若想还原，菜单 RESTORE 区（`5`–`8`）逐项回滚。
