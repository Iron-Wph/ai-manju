# 完整迁移手册

本项目使用 Git 保存代码和文本，使用 Git LFS 保存视频、音频、图片及 SQLite 状态库。
仅执行普通 `git clone` 但没有安装 Git LFS，可能只得到大文件指针。

## 1. 新机器前置条件

- Windows 11。
- Git for Windows 和 Git LFS。
- Python 3.11 或更高版本。
- `ffmpeg` 和 `ffprobe` 已加入 `PATH`。
- 需要新增 Agnes 素材时，准备有效的 `AGNES_API_KEY`。

## 2. 克隆并恢复大文件

```powershell
git lfs install
git clone https://github.com/Iron-Wph/ai-manju.git
Set-Location .\ai-manju
git lfs pull
git lfs ls-files
```

若已经克隆但本地视频只有几百字节，在仓库根目录重新执行 `git lfs pull`。

## 3. 建立 Python 环境

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

`.venv/` 不进入 Git，但所有直接 Python 依赖都已记录在 `pyproject.toml`。

## 4. 配置 Agnes

持久写入当前 Windows 用户环境变量：

```powershell
[Environment]::SetEnvironmentVariable(
  "AGNES_API_KEY",
  "你的密钥",
  "User"
)
```

设置后重新打开终端。不要将真实密钥写入 `.env.example`、`README.md`、日志或提交信息。

## 5. 验证恢复

```powershell
python -m pytest
python -m compileall -q manju
ffprobe -v error -show_entries format=duration `
  -of default=noprint_wrappers=1 `
  .\projects\life_copy_boundaries\renders\E001_final.mp4
```

应得到 17 项测试通过，《都可以先生》时长约为 143.54 秒。

可选执行 SHA-256 完整性校验：

```powershell
Get-FileHash -Algorithm SHA256 `
  .\projects\life_copy_boundaries\renders\E001_final.mp4
```

期望值：

```text
495c0f645e1770f67a6d7a12f781cf7776785ab68811a1bd8a999dac9f3c1306
```

其余正式成片的校验值在 `PROJECT_STATUS.md` 中。

## 6. 恢复开发上下文

Agent 或开发者应按顺序阅读：

1. `AGENTS.md`
2. `PROJECT_STATUS.md`
3. `README.md`
4. 目标项目的 `episodes/E001/episode.json`
5. 目标项目的 `reports/E001_generation_manifest.json` 和 `reports/E001_qc.json`

《都可以先生》的交付细节位于：

```text
projects/life_copy_boundaries/reports/E001_交付说明.md
```

## 7. 后续推送

```powershell
git status --short
git add --all
git commit -m "<type>(<scope>): <subject>"
git push
```

新增媒体扩展名时，先检查 `.gitattributes` 是否已由 LFS 管理，再提交大文件。
