# PaperRadar

PaperRadar（LLM & Agent 可复现论文与开源权重雷达）每日抓取 Hugging Face Daily Papers 与 arXiv，拦截只有 “Coming Soon” README 的空壳仓库，并在静态看板中展示通过真开源校验的论文、代码和权重。

- 线上站点：https://paperradar.apps.grok.bot
- RSS：https://paperradar.apps.grok.bot/feed.xml
- 代码仓库：https://github.com/Nexus-LYH/ReproRadar

## 真开源规则

一篇论文必须满足以下至少一项才会被收录：

- GitHub 仓库公开可访问，且包含足够的代码文件，或排除 README / LICENSE / 图片后仍有至少 2 个有效文件。无代码且 README 含 `coming soon`、`will be released`、`stay tuned`、`under construction` 的仓库会被丢弃。
- Hugging Face 模型权重大于 10 MB，或存在可用 Space Demo，或数据集含有效数据文件。

可商用协议包括 MIT、Apache-2.0、BSD、ISC、MPL-2.0、Unlicense、CC-BY-4.0、CC0-1.0。GPL / AGPL / NC / Llama / Gemma 等记为受限。未声明协议记为 unknown。

## 架构

```mermaid
flowchart LR
  HF[HF Daily Papers / Hub] --> Pipeline[Python 管道]
  Arxiv[arXiv API] --> Pipeline
  GitHub[GitHub REST] --> Pipeline
  Pipeline --> Cache[(data/radar.db)]
  Pipeline --> JSON[papers.json / index.json / feed.xml]
  JSON --> UI[React 静态看板]
  UI --> Host[GitHub Pages / Vercel / 静态托管]
```

## 本地运行

需要 Python 3.11+ 与 Node.js 20+。

```bash
python3 -m pip install -r pipeline/requirements.txt
cp .env.example .env
python3 pipeline/main.py --skip-llm --limit 30

cd frontend
npm install
npm run dev
```

如果本机已安装 `uv`：

```bash
cd pipeline
uv sync --extra dev
uv run python main.py --dry-run --limit 5
```

配置 `LLM_API_KEY` 后，去掉 `--skip-llm` 即可生成工程向结构化摘要。未配置时使用降级摘要，`param_vram` 固定为“论文未明确提及”。已成功处理的论文写入 `data/radar.db`，再次运行不会重复生成摘要。

## 测试与构建

```bash
cd pipeline && python3 -m pytest -q
cd frontend && npm run build
```

## GitHub Secrets

| 名称 | 必需 | 说明 |
| --- | --- | --- |
| `LLM_API_KEY` | 建议配置 | OpenAI 兼容接口密钥 |
| `LLM_BASE_URL` | 可选 | 默认 `https://api.openai.com/v1` |
| `LLM_MODEL` | 可选 | 默认 `gpt-4o-mini` |
| `HF_TOKEN` | 可选 | Hugging Face Hub 令牌 |
| `WEBHOOK_URL` | 可选 | 飞书 / 企业微信 / Telegram 日报地址 |
| `GITHUB_TOKEN` | 自动注入 | Actions 内置，用于提高 GitHub API 限额 |

工作流每天 UTC 01:00（北京时间 09:00）运行，也可手动 `workflow_dispatch`。GitHub Pages 需要在仓库 Settings → Pages 中选择 GitHub Actions。

## 开源协议

本仓库使用 MIT License。

## 目录

```
docs/                 产品与验收文档
pipeline/             Python 采集、校验、摘要与导出
data/radar.db         SQLite 增量缓存
frontend/             React + Vite 静态看板
frontend/public/data  papers.json 与 index.json
frontend/public/feed.xml
```
