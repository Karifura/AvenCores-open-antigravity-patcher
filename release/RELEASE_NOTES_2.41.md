<div align="center">

# Open AG Patcher 2.41

**解除 Antigravity（反重力）登录时的地区限制**

[![Latest](https://img.shields.io/badge/latest-2.41-2ea043?style=flat-square)](https://github.com/Karifura/AvenCores-open-antigravity-patcher/releases/latest)
[![原始项目](https://img.shields.io/badge/原始项目-trustybird%2FAvenCores-1f6feb?style=flat-square)](https://github.com/trustybird/AvenCores-open-antigravity-patcher)

</div>

---

## 🎉 本次版本

针对 **Antigravity 2.41.1** 重新适配，四个目标全部覆盖：Antigravity 2.0 后台服务、Antigravity IDE、Antigravity CLI，以及 VS Code 扩展。此前版本在新版上会提示「不支持的版本」，处理无法继续；现在可以直接使用。

## ✅ 主要变化

- **支持 Antigravity 2.41.1**（Hub / 后台服务 `language_server`）—— 不再出现「不支持的版本」提示，可正常处理。
- **支持 Antigravity IDE 2.10.0** —— 主程序判定点已在新版上确认，流程不变。
- **支持 Antigravity CLI `agy` 1.2.16** —— 命令行资格判定已适配，可正常处理。
- **支持 VS Code 扩展 1.14.0** —— 扩展新版代码结构有变化，已重新适配并保持原有行为。
- **兼容旧版本** —— 之前的 Antigravity 版本依旧可以处理，无需更换工具。
- **界面全中文** —— 菜单、状态提示、错误信息均为中文。
- **安全可逆** —— 处理前自动备份，随时一键还原；还原后与原文件完全一致。

## 🎯 支持的目标

| 目标 | 说明 |
|---|---|
| Antigravity IDE | 桌面版主程序 |
| Antigravity 2.0 | 后台服务（`language_server`） |
| Antigravity CLI | 命令行工具 `agy` |
| VS Code 扩展 | Antigravity 编辑器扩展 |

## 📥 附件说明

| 文件 | 用途 |
|---|---|
| `Open_AG_Patcher_Windows.exe` | Windows x64 主程序，单文件免安装，运行时请求管理员权限 |
| `Open_AG_Patcher_2.41_src.zip` | 源码包，解压后 `python source/main.py` 即可运行，自带依赖 |
| `SHA256SUMS.txt` | 附件校验和 |
| `RELEASE_NOTES_2.41.md` | 本说明 |

## 🚀 使用步骤

1. 完全退出 Antigravity IDE / Antigravity 2.0（托盘图标也要退出）。
2. 运行 `Open_AG_Patcher_Windows.exe`，在 UAC 弹框中点「是」。
3. 按菜单选择要处理的目标，看到「已处理」即完成。
4. 重新打开 Antigravity，正常登录。

想回到原状：菜单 `5`–`8` 选择对应目标的还原项。

## 🍎 macOS 提示

处理后若系统拒绝启动应用，在终端执行一次本地重签名：

```bash
codesign --force --deep --sign - "/Applications/Antigravity.app"
```

## 🔎 已确认可用

在 **Antigravity 2.41.1** 上完成完整流程验证：

| 步骤 | 结果 |
|---|---|
| 处理前查看状态 | 未处理 |
| 执行处理 | 已处理 |
| 从备份还原 | 未处理，且与原文件逐字节一致 |
| 再次识别 | 正确显示已处理，不再显示「未知」 |

CLI `agy` 1.2.16 与 IDE 2.10.0 同样完成逐字节还原验证。

## 📜 许可与出处

- 原始项目（引用地址）：<https://github.com/trustybird/AvenCores-open-antigravity-patcher>
- 本仓库：<https://github.com/Karifura/AvenCores-open-antigravity-patcher>
- 遵循 **GPL-3.0**，保留原作者版权与署名。

<div align="center">

**用着顺手就给个 ⭐**

</div>
