import { ExternalLink, Star } from 'lucide-react'
import { TAGS, type Paper } from '../types/paper'

function tagLabel(slug: string): string {
  return TAGS.find((item) => item.slug === slug)?.label ?? slug
}

function statusLabel(paper: Paper): string {
  const code = Boolean(paper.github?.verified)
  if (code && paper.huggingface.has_weights) return '代码+权重'
  if (code && paper.huggingface.has_demo) return '代码+Demo'
  if (code) return '真代码'
  if (paper.huggingface.has_weights) return '已放权重'
  if (paper.huggingface.has_demo) return '可用 Demo'
  return '可用数据集'
}

export function PaperCard({ paper, onOpen }: { paper: Paper; onOpen: () => void }) {
  return (
    <article className="rounded-2xl border border-white/10 bg-[#0d1b27]/90 p-4 md:p-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0 flex-1">
          <p className="text-xs tracking-[0.16em] text-teal-200/70 uppercase">
            {paper.id} · {paper.published_date}
          </p>
          <h2 className="mt-2 text-lg font-semibold text-white md:text-xl">{paper.title}</h2>
          <p className="mt-2 text-sm text-slate-300">{paper.summary.one_liner}</p>
        </div>
        <div className="rounded-xl border border-amber-200/20 bg-amber-200/10 px-3 py-2 text-right">
          <p className="text-[11px] text-amber-100/70">推荐</p>
          <p className="flex items-center justify-end gap-1 text-lg font-semibold text-amber-200">
            <Star size={16} />
            {paper.summary.score}
          </p>
        </div>
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        {paper.summary.tags.map((tag) => (
          <span key={tag} className="rounded-full border border-teal-300/30 bg-teal-300/10 px-2.5 py-1 text-xs text-teal-100">
            {tagLabel(tag)}
          </span>
        ))}
        <span className="rounded-full border border-white/10 px-2.5 py-1 text-xs">{statusLabel(paper)}</span>
        <span className="rounded-full border border-white/10 px-2.5 py-1 text-xs">
          {paper.reproducibility.commercial_use === 'yes'
            ? '可商用'
            : paper.reproducibility.commercial_use === 'restricted'
              ? '商用受限'
              : '协议未明'}
        </span>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-3 text-sm text-slate-300 md:grid-cols-4">
        <p>参数/显存 {paper.summary.param_vram}</p>
        <p>Stars {paper.github?.stars ?? 0}</p>
        <p>日均增速 {paper.github?.star_velocity_daily ?? 0}</p>
        <p>热度 {paper.metrics.hot_score.toFixed(1)}</p>
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        <a className="inline-flex min-h-10 items-center gap-1 rounded-full border border-cyan-200/20 px-3 py-1 text-xs" href={paper.arxiv_url} target="_blank" rel="noopener noreferrer">
          arXiv 原文 <ExternalLink size={12} />
        </a>
        {paper.github?.verified ? (
          <a className="inline-flex min-h-10 items-center gap-1 rounded-full border border-cyan-200/20 px-3 py-1 text-xs" href={paper.github.url} target="_blank" rel="noopener noreferrer">
            GitHub 代码 <ExternalLink size={12} />
          </a>
        ) : null}
        {paper.huggingface.has_weights && paper.huggingface.models[0] ? (
          <a className="inline-flex min-h-10 items-center gap-1 rounded-full border border-cyan-200/20 px-3 py-1 text-xs" href={paper.huggingface.models[0]} target="_blank" rel="noopener noreferrer">
            HF 权重 <ExternalLink size={12} />
          </a>
        ) : null}
        {paper.huggingface.has_demo && paper.huggingface.spaces[0] ? (
          <a className="inline-flex min-h-10 items-center gap-1 rounded-full border border-cyan-200/20 px-3 py-1 text-xs" href={paper.huggingface.spaces[0]} target="_blank" rel="noopener noreferrer">
            HF Demo <ExternalLink size={12} />
          </a>
        ) : null}
        <button type="button" onClick={onOpen} className="min-h-10 rounded-full bg-teal-300 px-3 py-1 text-xs font-medium text-slate-950">
          查看详情
        </button>
      </div>
    </article>
  )
}
