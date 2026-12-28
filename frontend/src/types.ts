export const TAG_IDS = [
  'foundation',
  'alignment',
  'reasoning',
  'rag',
  'agent',
  'multimodal',
  'efficiency',
  'evaluation',
] as const

export type TagId = (typeof TAG_IDS)[number]

export type SortKey = 'heat' | 'latest' | 'stars'

export interface TagMeta {
  id: TagId
  label: string
  label_en: string
}

export interface GithubInfo {
  url: string | null
  full_name: string | null
  stars: number
  star_growth_7d: number
  license: string | null
  is_truly_open: boolean
  open_source_reason: string
  archived: boolean
  has_code: boolean
}

export interface HuggingFaceInfo {
  url: string | null
  model_id: string | null
  weights_released: boolean
  license: string | null
  gated: boolean
  likes: number
  open_source_reason: string
}

export interface PaperLinks {
  arxiv: string
  pdf: string
  hf_paper: string
  github: string | null
  huggingface: string | null
  project: string | null
}

export interface Paper {
  id: string
  arxiv_id: string
  title: string
  authors: string[]
  abstract: string
  published_at: string
  updated_at: string
  categories: string[]
  tags: TagId[]
  primary_tag: TagId
  hf_upvotes: number
  github: GithubInfo
  huggingface: HuggingFaceInfo
  weights_released: boolean
  commercial_ok: boolean
  truly_open: boolean
  summary_zh: string
  highlights: string[]
  repro_notes: string
  links: PaperLinks
  heat_score: number
  extraction_status: 'ok' | 'fallback'
  sources: string[]
}

export interface PapersPayload {
  generated_at: string
  source: string
  count: number
  papers: Paper[]
}

export interface IndexPayload {
  generated_at: string
  paper_count: number
  tags: TagMeta[]
  stats: {
    weights_released: number
    commercial_ok: number
    truly_open: number
  }
  by_tag: Record<TagId, number>
  papers: Array<{
    id: string
    title: string
    tags: TagId[]
    published_at: string
    heat_score: number
    weights_released: boolean
    commercial_ok: boolean
    github_stars: number
    star_growth_7d: number
  }>
}
