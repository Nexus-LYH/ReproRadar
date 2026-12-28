import { ArrowUpRight, Bookmark } from 'lucide-react'
import { TAGS, type Paper } from '../types/paper'

function tagLabel(slug: string): string {
  return TAGS.find((item) => item.slug === slug)?.label ?? slug
}

function statusLabel(paper: Paper): string {
  const code = Boolean(paper.github?.verified)
  if (code && paper.huggingface.has_weights) return '代码 + 权重'
  if (code && paper.huggingface.has_demo) return '代码 + Demo'
  if (code) return '真代码'
  if (paper.huggingface.has_weights) return '已放权重'
  if (paper.huggingface.has_demo) return '可用 Demo'
  return '可用数据集'
}

export function PaperCard({
  paper,
  saved,
  onOpen,
  onToggleSave,
}: {
  paper: Paper
  saved: boolean
  onOpen: () => void
  onToggleSave: () => void
}) {
  return (
    <article className="border-b border-[var(--line)] py-6">
      <div className="flex items-start justify-between gap-4">
        <div className="min-w-0">
          <p className="text-xs tracking-wide text-[var(--muted)]">
            {paper.published_date} · {paper.id}
          </p>
          <h2 className="serif mt-2 text-[1.45rem] leading-snug text-[var(--ink)]">{paper.title}</h2>
        </div>
        <div className="shrink-0 text-right">
          <p className="text-[11px] text-[var(--muted)]">推荐</p>
          <p className="serif text-2xl text-[var(--accent)]">{paper.summary.score}</p>
        </div>
      </div>

      <p className="mt-3 max-w-3xl text-[15px] leading-7 text-[var(--muted)]">{paper.summary.one_liner}</p>

      <div className="mt-4 flex flex-wrap gap-2">
        {paper.summary.tags.map((tag) => (
          <span key={tag} className="rounded-full bg-[var(--accent-soft)] px-2.5 py-1 text-xs text-[var(--accent)]">
            {tagLabel(tag)}
          </span>
        ))}
        <span className="rounded-full border border-[var(--line)] bg-[var(--card)] px-2.5 py-1 text-xs text-[var(--ink)]">{statusLabel(paper)}</span>
        <span className="rounded-full border border-[var(--line)] bg-[var(--card)] px-2.5 py-1 text-xs text-[var(--ink)]">
          {paper.reproducibility.commercial_use === 'yes'
            ? '可商用'
            : paper.reproducibility.commercial_use === 'restricted'
              ? '商用受限'
              : '协议未明'}
        </span>
      </div>

      <div className="mt-4 flex flex-wrap gap-x-5 gap-y-2 text-sm text-[var(--muted)]">
        <span>Stars {paper.github?.stars ?? 0}</span>
        <span>日增 {paper.github?.star_velocity_daily ?? 0}</span>
        <span>热度 {paper.metrics.hot_score.toFixed(1)}</span>
        <span>{paper.summary.param_vram}</span>
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-3 text-sm">
        <a className="inline-flex items-center gap-1 text-[var(--accent)]" href={paper.arxiv_url} target="_blank" rel="noopener noreferrer">
          arXiv <ArrowUpRight size={14} />
        </a>
        {paper.github?.verified ? (
          <a className="inline-flex items-center gap-1 text-[var(--accent)]" href={paper.github.url} target="_blank" rel="noopener noreferrer">
            GitHub <ArrowUpRight size={14} />
          </a>
        ) : null}
        {paper.huggingface.has_weights && paper.huggingface.models[0] ? (
          <a className="inline-flex items-center gap-1 text-[var(--accent)]" href={paper.huggingface.models[0]} target="_blank" rel="noopener noreferrer">
            权重 <ArrowUpRight size={14} />
          </a>
        ) : null}
        {paper.huggingface.has_demo && paper.huggingface.spaces[0] ? (
          <a className="inline-flex items-center gap-1 text-[var(--accent)]" href={paper.huggingface.spaces[0]} target="_blank" rel="noopener noreferrer">
            Demo <ArrowUpRight size={14} />
          </a>
        ) : null}
        <button
          type="button"
          onClick={onToggleSave}
          className="ml-auto inline-flex min-h-10 items-center gap-1 rounded-full border border-[var(--line)] px-3 text-sm text-[var(--ink)]"
        >
          <Bookmark size={14} fill={saved ? 'currentColor' : 'none'} />
          {saved ? '已收藏' : '收藏'}
        </button>
        <button type="button" onClick={onOpen} className="min-h-10 rounded-full bg-[var(--ink)] px-4 text-sm text-[var(--card)]">
          阅读详情
        </button>
      </div>
    </article>
  )
}
