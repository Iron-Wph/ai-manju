# AI 漫剧项目状态

> 最后更新：2026-08-25  
> 状态：MVP 流水线可用，三部正式成片已归档  
> 远程仓库：`https://github.com/Iron-Wph/ai-manju.git`  
> 发布分支：`main`

## 当前结果

| 项目 | 剧集 | 镜头 | 正式成片 | 时长 | QC |
|---|---|---:|---|---:|---|
| `demo` | 《零点来信》 | 12 | `projects/demo/renders/E001_final.mp4` | 60.04 s | 通过 |
| `life_copy_bookshop` | 《海风替你翻页》 | 15 | `projects/life_copy_bookshop/renders/E001_final.mp4` | 95.04 s | 通过 |
| `life_copy_boundaries` | 《都可以先生》 | 17 | `projects/life_copy_boundaries/renders/E001_final.mp4` | 143.54 s | 通过 |
| `plan_probe` | 《零点来信》规划探针 | 12 | 无 | - | 非成片项目 |

当前完整归档规模约 487 MB，主要是 `projects/` 中的视频、音频、分镜与渲染片段。

## 主产物完整性

| 文件 | 大小 | SHA-256 |
|---|---:|---|
| `projects/demo/renders/E001_final.mp4` | 35.10 MB | `ce8882bb8adbc142ed404f159875f8f687cef3f6d5711fdcd970e359484a6d57` |
| `projects/life_copy_bookshop/renders/E001_final.mp4` | 22.51 MB | `717b184a16dd37ad76ee4a8891c2623e3197f45203794a673af13aa9315e3c67` |
| `projects/life_copy_boundaries/renders/E001_final.mp4` | 36.73 MB | `495c0f645e1770f67a6d7a12f781cf7776785ab68811a1bd8a999dac9f3c1306` |

## 最近完成

- 实现《都可以先生》17 镜头因果剧本及 100/100 结构化脚本质量门。
- 为童年、成年、老年阶段建立 8 个角色锚点。
- 生成 17 个 Agnes 分镜，其中 6 个重点镜头使用 Agnes 图生视频。
- 配音从 Windows SAPI 升级为 4 种 Edge 中文神经网络声线。
- 基础语速调整为 `--pace 22`，48 句实际语速为 +14% 至 +45%。
- 《都可以先生》成片为 1080×1920、24 fps、H.264 + AAC，音频峰值 -0.7 dB。
- 修复 Agnes 外部 CDN 下载时错带 API Bearer Header 导致的 401 问题。
- 增加生活副本同步命令，未变镜头可保留已生成资产。

## 当前验证基线

- `python -m pytest`：17/17 通过。
- `python -m compileall -q manju`：通过。
- 三部正式成片的 `reports/E001_qc.json`：均通过。
- 《都可以先生》人工抽查：开场、女儿演出、高潮拒绝与老年结尾通过，字幕未越界。

## 已知限制与风险

- Edge TTS 是网络服务，批量生成可能触发临时限流；已实现退避重试。
- Agnes 图像/视频生成会消耗额度，且远程 URL 不应被当作永久存储。
- 《都可以先生》只有 6/17 个真实图生视频镜头，其余使用轻微推拉的分镜静帧。
- 143.54 秒是完整剧情版；如要做抖音投放，可另建 60–90 秒精剪版，不要覆盖当前正式成片。
- 公开仓库含第三方短视频参考归档，对外分发或商业化前需复核版权和平台条款。

## 建议下一步

1. 保留 143.54 秒完整版，建立独立的 60–90 秒投放剪辑配置。
2. 将叙事口播与角色对白分开进行听感 A/B，保留当前 Edge 版作为基线。
3. 若预算允许，优先动态化转折和人物反应镜头，而不是平均重生全部 17 镜。
4. 为新剧集复用因果质量门、角色锚点和单镜头可恢复状态。

## 进度记录

### 2026-08-25

- 已将完整项目迁移至 GitHub `main` 分支。
- 首个完整归档提交为 `2546a60`，共保存 535 个文件。
- GitHub 已接收 459 个唯一 LFS 对象，上传量约 521 MB。
- 将视频、音频、图片和 SQLite 状态库纳入 Git LFS。
- 新增 Agent 交接规范、项目状态与迁移文档。
