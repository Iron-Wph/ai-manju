# Manju MVP

本地 AI 漫剧生产流水线：因果故事蓝图 → 情节节拍与分镜 → Agnes 角色与镜头图 →
Agnes 图生视频 → Edge 分角色情绪配音 → FFmpeg 合成与质检。

项目不仅保存代码，也保存角色锚点、分镜、配音、动态镜头、渲染中间件、
正式成片、生成清单和质检报告。二进制素材由 Git LFS 管理。

交接文档：

- [`AGENTS.md`](AGENTS.md)：后续 Agent 必读的工作约束、架构和交接流程。
- [`PROJECT_STATUS.md`](PROJECT_STATUS.md)：当前进度、已交付成片、验证结果和下一步。
- [`MIGRATION.md`](MIGRATION.md)：在新 Windows 机器上完整恢复项目的操作手册。

## 环境

- Windows 11
- Python 3.11+
- FFmpeg / ffprobe
- Git LFS
- 用户环境变量 `AGNES_API_KEY`

密钥不会写入项目文件。Windows 下若当前进程尚未继承用户环境变量，程序会从当前用户环境变量注册表读取。

## 安装

```powershell
git lfs install
git lfs pull
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest
```

## 快速体验

```powershell
python -m manju init-demo --project demo
python -m manju cast --project demo
python -m manju frames --project demo
python -m manju review --project demo
python -m manju animate --project demo
python -m manju voice --project demo
python -m manju render --project demo
python -m manju qc --project demo
```

结果位于：

```text
projects/demo/renders/E001_final.mp4
projects/demo/reports/E001_qc.json
```

## 人生副本 V2：因果驱动样稿

```powershell
python -m manju init-life-copy --project life_copy_boundaries
python -m manju script-qc --project life_copy_boundaries
python -m manju voice --project life_copy_boundaries --backend edge --pace 22
python -m manju script-preview --project life_copy_boundaries
```

《都可以先生》是原创的 17 镜头人生副本脚本。它用四轮逐级加重的
“触发—行为—短期收益—延迟代价”替代年龄流水账，并包含中点反噬、两难选择、
有现实损失的高潮和结尾行为验证。`script-preview` 会生成带完整多角色神经网络配音的
剧本审听视频，不消耗 Agnes 图像/视频额度。

审听通过后再生产正式画面：

```powershell
python -m manju cast --project life_copy_boundaries
python -m manju frames --project life_copy_boundaries
python -m manju review --project life_copy_boundaries
python -m manju animate --project life_copy_boundaries
python -m manju render --project life_copy_boundaries
python -m manju qc --project life_copy_boundaries
```

## 通用剧本

```powershell
python -m manju init --project my_story --script .\episode.txt
python -m manju plan --project my_story
```

`plan` 使用 Agnes 文本模型分两层生成 StoryDesign 和 Episode，并在本地执行 100 分
剧本质量门。低于 82 分或缺少核心因果字段时，自动重写最多两轮；仍不过线则停止，
不进入素材生成。

## 设计约束

- 视频任务按 `video_id` 异步轮询。
- 每镜保存因果、节拍、故事价值变化、紧张度和逐句声音导演信息。
- 配音默认使用 Edge 中文神经网络声线，按角色、情绪强度、语速、音调、响度和停顿生成；
  `--backend sapi` 可切换为 Windows 本地离线兜底。
- `--pace` 控制全片基础语速；每句仍会根据情绪自动增减，并保留逐句审计清单。
- 每个镜头独立生成和存档，可以单镜返工。
- 视频失败后仍可使用已审核静帧完成合成。
- 生成结果立即下载到本地，远程 URL 只作为来源记录。
- 最终视频固定带“AI生成内容”标识。

## 当前正式成片

- `projects/demo/renders/E001_final.mp4`：《零点来信》，60.04 秒。
- `projects/life_copy_bookshop/renders/E001_final.mp4`：《海风替你翻页》，95.04 秒。
- `projects/life_copy_boundaries/renders/E001_final.mp4`：《都可以先生》，143.54 秒。

三部成片均为 1080×1920、24 fps、H.264 + AAC，已通过项目内 QC。
