"""Environment, tag enums, license rules, and placeholder markers."""

from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parent.parent

TAGS: tuple[dict[str, str], ...] = (
    {"slug": "agent-framework", "label": "Agent 框架与工具调用"},
    {"slug": "reasoning-alignment", "label": "推理与对齐"},
    {"slug": "llm-architecture", "label": "基础模型与架构"},
    {"slug": "long-context", "label": "长上下文"},
    {"slug": "rag-memory", "label": "RAG 与记忆机制"},
    {"slug": "inference-opt", "label": "推理加速与压缩优化"},
    {"slug": "small-local-llm", "label": "端侧与本地小模型"},
    {"slug": "eval-benchmark", "label": "评测与基准测试"},
)
TAG_SLUGS = frozenset(item["slug"] for item in TAGS)

COMMERCIAL_YES = frozenset(
    {
        "MIT",
        "Apache-2.0",
        "BSD-2-Clause",
        "BSD-3-Clause",
        "ISC",
        "MPL-2.0",
        "Unlicense",
        "CC-BY-4.0",
        "CC0-1.0",
    }
)
COMMERCIAL_RESTRICTED_MARKERS = (
    "CC-BY-NC",
    "GPL-3.0",
    "AGPL-3.0",
    "Llama-3",
    "Llama 3",
    "Gemma",
    "Qwen-Research",
    "Custom",
    "NC",
)

CODE_EXTENSIONS = frozenset({".py", ".ipynb", ".ts", ".js", ".cpp", ".cu", ".rs", ".go", ".sh"})
IMAGE_EXTENSIONS = frozenset({".png", ".jpg", ".jpeg", ".svg", ".gif", ".webp"})
PLACEHOLDER_PATTERNS = (
    "coming soon",
    "will be released",
    "stay tuned",
    "under construction",
    "code will be",
    "to be released",
)
INFERENCE_HINTS = (
    "inference",
    "predict",
    "demo",
    "gradio",
    "app.py",
    "vllm",
    "transformers",
)
WEIGHT_SUFFIXES = (".safetensors", ".bin", ".gguf", ".pt", ".onnx")
DATASET_SUFFIXES = (".parquet", ".jsonl", ".arrow", ".csv")
ARXIV_CATEGORIES = ("cs.AI", "cs.CL", "cs.LG", "cs.MA")
LLM_KEYWORDS = (
    "llm",
    "large language model",
    "language model",
    "agent",
    "rag",
    "retrieval",
    "tool use",
    "reasoning",
    "alignment",
    "quantization",
    "inference",
)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(ROOT / ".env"), extra="ignore")

    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"
    github_token: str = ""
    hf_token: str = ""
    webhook_url: str = ""
    max_new_llm_per_run: int = 40
    radar_db: str = str(ROOT / "data" / "radar.db")
    frontend_public: str = str(ROOT / "frontend" / "public")


def get_settings() -> Settings:
    return Settings()
