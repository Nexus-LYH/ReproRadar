import { ArrowUpRight } from 'lucide-react'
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

export function PaperCard({ paper, onOpen }: { paper: Paper; onOpen: () => void }) {
  return (
    <article className="border-b border-[#e4d9c8] py-6">
      <div className="flex items-start justify-between gap-4">
        <div className="min-w-0">
          <p className="text-xs tracking-wide text-[#5c5348]">
            {paper.published_date} · {paper.id}
          </p>
          <h2 className="serif mt-2 text-[1.45rem] leading-snug text-[#1c1915]">{paper.title}</h2>
        </div>
        <div className="shrink-0 text-right">
          <p className="text-[11px] text-[#5c5348]">推荐</p>
          <p className="serif text-2xl text-[#9a3412]">{paper.summary.score}</p>
        </div>
      </div>

      <p className="mt-3 max-w-3xl text-[15px] leading-7 text-[#4b433a]">{paper.summary.one_liner}</p>

      <div className="mt-4 flex flex-wrap gap-2">
        {paper.summary.tags.map((tag) => (
          <span key={tag} className="rounded-full bg-[#f3e0d4] px-2.5 py-1 text-xs text-[#9a3412]">
            {tagLabel(tag)}
          </span>
        ))}
        <span className="rounded-full border border-[#d7c4b2] bg-[#fffdf8] px-2.5 py-1 text-xs text-[#1c1915]">{statusLabel(paper)}</span>
        <span className="rounded-full border border-[#d7c4b2] bg-[#fffdf8] px-2.5 py-1 text-xs text-[#1c1915]">
          {paper.reproducibility.commercial_use === 'yes'
            ? '可商用'
            : paper.reproducibility.commercial_use === 'restricted'
              ? '商用受限'
              : '协议未明'}
        </span>
      </div>

      <div className="mt-4 flex flex-wrap gap-x-5 gap-y-2 text-sm text-[#5c5348]">
        <span>Stars {paper.github?.stars ?? 0}</span>
        <span>日增 {paper.github?.star_velocity_daily ?? 0}</span>
        <span>热度 {paper.metrics.hot_score.toFixed(1)}</span>
        <span>{paper.summary.param_vram}</span>
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-3 text-sm">
        <a className="inline-flex items-center gap-1 text-[#9a3412]" href={paper.arxiv_url} target="_blank" rel="noopener noreferrer">
          arXiv <ArrowUpRight size={14} />
        </a>
        {paper.github?.verified ? (
          <a className="inline-flex items-center gap-1 text-[#9a3412]" href={paper.github.url} target="_blank" rel="noopener noreferrer">
            GitHub <ArrowUpRight size={14} />
          </a>
        ) : null}
        {paper.huggingface.has_weights && paper.huggingface.models[0] ? (
          <a className="inline-flex items-center gap-1 text-[#9a3412]" href={paper.huggingface.models[0]} target="_blank" rel="noopener noreferrer">
            权重 <ArrowUpRight size={14} />
          </a>
        ) : null}
        {paper.huggingface.has_demo && paper.huggingface.spaces[0] ? (
          <a className="inline-flex items-center gap-1 text-[#9a3412]" href={paper.huggingface.spaces[0]} target="_blank" rel="noopener noreferrer">
            Demo <ArrowUpRight size={14} />
          </a>
        ) : null}
        <button type="button" onClick={onOpen} className="ml-auto min-h-10 rounded-full bg-[#1c1915] px-4 text-sm text-[#fffdf8]">
          阅读详情
        </button>
      </div>
    </article>
  )
}
