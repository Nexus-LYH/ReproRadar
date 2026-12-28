import { useEffect } from 'react'
import type { Paper } from '../types/paper'

export function PaperDetailModal({ paper, onClose }: { paper: Paper; onClose: () => void }) {
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [onClose])

  return (
    <div className="fixed inset-0 z-20 flex items-end justify-center bg-[var(--ink)]/40 p-4 md:items-center" onClick={onClose}>
      <div
        role="dialog"
        aria-modal="true"
        className="max-h-[85vh] w-full max-w-2xl overflow-auto rounded-[28px] border border-[var(--line)] bg-[var(--card)] p-6"
        onClick={(event) => event.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-3">
          <h2 className="serif text-2xl leading-snug text-[var(--ink)]">{paper.title}</h2>
          <button type="button" onClick={onClose} className="min-h-10 shrink-0 whitespace-nowrap rounded-full border border-[var(--line)] px-3 text-sm">
            关闭
          </button>
        </div>
        <p className="mt-3 text-sm leading-6 text-[var(--muted)]">
          {paper.authors.length > 8
            ? `${paper.authors.slice(0, 8).join('、')} 等 ${paper.authors.length} 人`
            : paper.authors.join('、') || '作者未列出'}
        </p>
        <section className="mt-5 space-y-4 text-[15px] leading-7 text-[var(--ink)]">
          <p>
            <span className="text-[var(--muted)]">痛点 </span>
            {paper.summary.pain_point}
          </p>
          <div>
            <p className="text-[var(--muted)]">核心方法</p>
            <ul className="mt-1 list-disc pl-5">
              {paper.summary.core_method.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
          <p>
            <span className="text-[var(--muted)]">协议 </span>
            {paper.reproducibility.license_summary}
          </p>
          <p>
            <span className="text-[var(--muted)]">推荐理由 </span>
            {paper.summary.score_reason}
          </p>
          <p>
            <span className="text-[var(--muted)]">参数 / 显存 </span>
            {paper.summary.param_vram}
          </p>
          <AssetList title="HF 模型" items={paper.huggingface.has_weights ? paper.huggingface.models : []} />
          <AssetList title="HF 数据集" items={paper.huggingface.datasets} />
          <AssetList title="HF Space" items={paper.huggingface.has_demo ? paper.huggingface.spaces : []} />
        </section>
      </div>
    </div>
  )
}

function AssetList({ title, items }: { title: string; items: string[] }) {
  if (items.length === 0) {
    return null
  }
  return (
    <div>
      <p className="text-[var(--muted)]">{title}</p>
      <ul className="mt-1 space-y-1">
        {items.map((item) => (
          <li key={item}>
            <a href={item} target="_blank" rel="noopener noreferrer" className="break-all text-[var(--accent)] underline">
              {item}
            </a>
          </li>
        ))}
      </ul>
    </div>
  )
}
