# Публикация релиза 1.3.9 / 发布 1.3.9 到 GitHub

> Полная инструкция для исполнителя (китайский): [`HANDOFF.md`](HANDOFF.md)
> Полный гайд по самой программе (китайский): [`README.zh-CN.md`](README.zh-CN.md)

## Самый быстрый путь / 最快路径

```powershell
$env:GH_TOKEN = "ghp_xxx"          # token со scope repo / 需要 repo 权限
python tools\publish_release.py    # создаёт репозиторий, пушит, публикует релиз с ассетами
```

Скрипт идемпотентен: существующий репозиторий/релиз/ассет переиспользуется.

Всё уже собрано в `release/`:

| Файл | Что это |
|---|---|
| `Open_AG_Patcher_Windows.exe` | Готовый exe (Windows x64, onefile, манифест UAC), версия 1.3.9 |
| `Open_AG_Patcher_1.3.9_src.zip` | Исходники, запуск без `pip install` |
| `SHA256SUMS.txt` | Контрольные суммы |
| `RELEASE_NOTES_1.3.9.md` | Текст релиза (RU + CN) — вставить в описание |

## Вариант A: через веб-интерфейс

1. Запушьте исходники (без `release/` — он в `.gitignore`):

```bash
cd AvenCores-open-antigravity-patcher
git add -A
git commit -m "fix(manager): support Antigravity 2.40.0 disp32 gate encoding (1.3.9)"
git push origin main
```

2. Откройте `https://github.com/trustybird/AvenCores-open-antigravity-patcher/releases/new`
3. **Choose a tag** → создайте тег `v1.3.9` (target: `main`), заголовок `Open AG Patcher 1.3.9`.
4. Описание: скопируйте содержимое `RELEASE_NOTES_1.3.9.md`.
5. **Attach binaries** → перетащите из `release/`: `Open_AG_Patcher_Windows.exe`, `Open_AG_Patcher_1.3.9_src.zip`, `SHA256SUMS.txt`.
6. **Publish release**.

## Вариант B: через `gh` CLI

```bash
cd AvenCores-open-antigravity-patcher
git add -A && git commit -m "release: 1.3.9" && git push origin main
git tag v1.3.9 && git push origin v1.3.9

gh release create v1.3.9 \
  "release/Open_AG_Patcher_Windows.exe" \
  "release/Open_AG_Patcher_1.3.9_src.zip" \
  "release/SHA256SUMS.txt" \
  --title "Open AG Patcher 1.3.9" \
  --notes-file RELEASE_NOTES_1.3.9.md
```

## Проверка после публикации / 发布后自检

```bash
gh release view v1.3.9            # assets на месте?
sha256sum -c SHA256SUMS.txt       # суммы совпадают
```

- Скачайте `Open_AG_Patcher_Windows.exe` со страницы релиза и запустите: должен запросить UAC и показать меню `v1.3.9`.
- На Antigravity 2.40.0 пункт `[2]` должен писать `patched`, а не `gate signature not found (unsupported version?)`.

## Пересборка с нуля / 重新构建

```bash
cd source
pip install pyinstaller
build_windows.bat        # Windows, либо команда ниже
# python -m PyInstaller --onefile --uac-admin --clean --noupx --icon=icon.ico \
#   --name=Open_AG_Patcher_Windows --version-file=version.txt \
#   --paths=vendor --hidden-import=packaging --hidden-import=packaging.version main.py
```

---

## 中文速查

1. `git add -A && git commit -m "fix(manager): 2.40.0 disp32 gate (1.3.9)" && git push`
2. 打标签 `v1.3.9` 并推送
3. 新建 Release，标题 `Open AG Patcher 1.3.9`，描述直接用 `RELEASE_NOTES_1.3.9.md`
4. 上传三个附件：exe、源码 zip、SHA256SUMS.txt
5. 发布后用 `gh release view v1.3.9` 与 `sha256sum -c` 交叉核验
