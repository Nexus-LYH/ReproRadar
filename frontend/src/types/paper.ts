export const TAGS = [
  { slug: 'agent-framework', label: 'Agent 框架与工具调用' },
  { slug: 'reasoning-alignment', label: '推理与对齐' },
  { slug: 'llm-architecture', label: '基础模型与架构' },
  { slug: 'long-context', label: '长上下文' },
  { slug: 'rag-memory', label: 'RAG 与记忆机制' },
  { slug: 'inference-opt', label: '推理加速与压缩优化' },
  { slug: 'small-local-llm', label: '端侧与本地小模型' },
  { slug: 'eval-benchmark', label: '评测与基准测试' },
] as const

export type TagSlug = (typeof TAGS)[number]['slug']
export type SortKey = 'hot' | 'latest' | 'stars'
export type TimeRange = 'today' | '7d' | '30d' | 'all'

export interface GithubInfo {
  url: string
  repo_full_name: string
  stars: number
  forks: number
  star_velocity_daily: number
  license_spdx: string | null
  has_inference_script: boolean
  code_files_count: number
  verified: boolean
}

export interface HuggingFaceInfo {
  models: string[]
  datasets: string[]
  spaces: string[]
  has_weights: boolean
  has_demo: boolean
  verified: boolean
  license: string | null
}

export interface Paper {
  id: string
  title: string
  authors: string[]
  published_date: string
  fetched_at: string
  sources: string[]
  arxiv_url: string
  hf_paper_url: string
  github: GithubInfo | null
  huggingface: HuggingFaceInfo
  reproducibility: {
    status: 'verified_both' | 'verified_code' | 'verified_weights'
    commercial_use: 'yes' | 'restricted' | 'unknown'
    license_summary: string
  }
  summary: {
    one_liner: string
    pain_point: string
    core_method: string[]
    param_vram: string
    inference_readiness: string
    tags: TagSlug[]
    score: number
    score_reason: string
  }
  metrics: {
    hf_upvotes: number
    hot_score: number
  }
  abstract?: string
}

export interface IndexFile {
  generated_at: string
  total_papers: number
  verified_weights_count: number
  commercial_ok_count: number
  tags: Array<{ slug: TagSlug; label: string; count: number }>
}
