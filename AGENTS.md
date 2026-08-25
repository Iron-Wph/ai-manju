# AI 漫剧项目 Agent 交接指南

本文件是仓库内 Agent 的权威交接入口。目标是让新 Agent 不依赖历史对话，
也能恢复当前进度、找到资产、复现成片并安全继续开发。

## 每次开工前

1. 完整阅读本文件、`PROJECT_STATUS.md` 和 `README.md`。
2. 执行 `git status --short --branch`，将现有改动视为用户工作，不得擅自覆盖或删除。
3. 执行 `git lfs pull`，确认大文件不是 LFS 指针文本。
4. 在不更新素材时先复用 `projects/` 中的本地资产，不要重复消耗 Agnes 额度。
5. 需要 Agnes 时只检查 `AGNES_API_KEY` 是否存在，不得打印或写入密钥值。

## 项目目标

这是 Windows 本地 AI 漫剧 MVP，用结构化因果剧本驱动以下流水线：

```text
原始题材
  -> StoryDesign 与 Episode
  -> 脚本质量门
  -> 角色锚点图
  -> 9:16 分镜图
  -> 重点图生视频
  -> 分角色情绪配音
  -> FFmpeg 合成、字幕与 BGM
  -> ffprobe/QC 与交付报告
```

## 代码架构

- `manju/cli.py`：Typer CLI 入口。
- `manju/models.py`：Pydantic 项目、剧本、角色、镜头和 QC 数据模型。
- `manju/story.py`：脚本 100 分质量门与修改问题生成。
- `manju/agnes.py`：Agnes API 客户端、任务轮询、下载与请求指纹。
- `manju/pipeline.py`：从规划到渲染的流程编排。
- `manju/state.py`：SQLite 任务状态和远程生成记录。
- `manju/prompts.py`：文本、角色、分镜与动作提示词。
- `manju/voice.py`：Edge 神经网络配音及 Windows SAPI 离线备用。
- `manju/renderer.py`：FFmpeg 单镜头和整集合成，生成 ASS 字幕。
- `manju/qc.py`：ffprobe 媒体质检。
- `manju/review.py`：角色/分镜审核页。
- `manju/life_copy.py`：《都可以先生》的因果剧本与 17 镜头定义。
- `tests/`：故事、提示词、音频、渲染、状态和模型测试。

## 当前资产

`projects/` 是可迁移交付物，不是普通构建缓存，不得批量删除。

- `projects/demo/`：《零点来信》，12 镜，正式成片 60.04 秒。
- `projects/life_copy_bookshop/`：《海风替你翻页》，15 镜，正式成片 95.04 秒。
- `projects/life_copy_boundaries/`：《都可以先生》，17 镜，正式成片 143.54 秒。
- `projects/plan_probe/`：用于验证文本规划和状态恢复，没有正式成片。
- `research/`：AI 漫剧、“人生副本”类视频的调研、脚本方法和参考媒体归档。

更细的当前状态以 `PROJECT_STATUS.md` 为准。

## 生成模型与声音

- Agnes 文本：`agnes-2.0-flash`。
- Agnes 角色/分镜图：`agnes-image-2.1-flash`。
- Agnes 图生视频：`agnes-video-v2.0`，异步任务必须按 `video_id` 轮询。
- 默认配音：Edge 中文神经网络声线；`--backend sapi` 仅作离线备用。
- 《都可以先生》当前配音基础节奏是 `--pace 22`。

## 常用命令

```powershell
# 安装和回归测试
python -m pip install -e ".[dev]"
python -m pytest
python -m compileall -q manju

# 恢复或同步当前人生副本剧本
python -m manju sync-life-copy --project life_copy_boundaries
python -m manju script-qc --project life_copy_boundaries

# 重新配音、渲染和质检
python -m manju voice --project life_copy_boundaries --backend edge --pace 22
python -m manju render --project life_copy_boundaries
python -m manju qc --project life_copy_boundaries

# 仅在需要新资产时调用 Agnes
python -m manju cast --project life_copy_boundaries
python -m manju frames --project life_copy_boundaries
python -m manju review --project life_copy_boundaries
python -m manju animate --project life_copy_boundaries
```

## 数据与资产规则

- `episodes/E001/episode.json` 是每个项目的结构化剧本和资产引用源。
- `state/pipeline.sqlite3` 保存请求指纹、远程任务和恢复状态，应跟随仓库迁移。
- `assets/characters`、`assets/frames`、`assets/videos`、`assets/audio` 是可交付资产。
- `renders/` 保存正式成片、试听成片及 FFmpeg 工作片段；本仓库按“完整归档”政策保存。
- `reports/` 保存 QC、生成清单、配音导演参数和交付说明。
- 二进制文件必须继续由 `.gitattributes` 中的 Git LFS 规则管理。
- 更改镜头、配音或成片后，同步更新 Episode、report 和 `PROJECT_STATUS.md`。

## 质量门

代码或流程变更至少执行：

```powershell
python -m pytest
python -m compileall -q manju
```

成片变更还必须执行：

```powershell
python -m manju qc --project <project-name>
```

并人工抽查开场、中点、高潮、结尾、字幕安全区、人物年龄与角色一致性。

## 安全与发布

- 禁止提交 `.env`、API Key、Bearer Token、Cookie 或本机凭据。
- `.env.example` 只保留空值和公开 API Base URL。
- 远程仓库为公开仓库；`research/人生副本参考/` 含第三方参考媒体，
  商业发布、再分发或更换仓库可见性前必须复核权利。
- 最终成片保留“AI生成内容”标识。

## Agent 进度同步协议

完成实质性工作后，必须在同一次提交中：

1. 更新 `PROJECT_STATUS.md` 的日期、已完成项、测试结果、已知问题和下一步。
2. 如果产物变化，更新成片时长、QC 路径和 SHA-256。
3. 记录新增或替换的 Agnes 模型、配音后端及参数。
4. 说明哪些命令已实际执行，不得把“计划执行”写成“已通过”。
5. 使用 Conventional Commit，确保提交后仓库可测试、可恢复。

交接结尾至少留下：当前结果、证据路径、未完成项、阻塞原因和最小下一步命令。
