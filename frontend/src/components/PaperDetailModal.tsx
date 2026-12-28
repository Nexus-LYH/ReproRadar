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
    <div className="fixed inset-0 z-20 flex items-end justify-center bg-black/60 p-4 md:items-center" onClick={onClose}>
      <div
        role="dialog"
        aria-modal="true"
        className="max-h-[85vh] w-full max-w-2xl overflow-auto rounded-3xl border border-white/10 bg-[#0d1b27] p-5"
        onClick={(event) => event.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-3">
          <h2 className="text-xl font-semibold text-white">{paper.title}</h2>
          <button type="button" onClick={onClose} className="min-h-10 shrink-0 whitespace-nowrap rounded-full border border-white/10 px-3 text-sm">
            关闭
          </button>
        </div>
        <p className="mt-3 text-sm text-slate-300">{paper.authors.join('、') || '作者未列出'}</p>
        <section className="mt-4 space-y-3 text-sm leading-6 text-slate-200">
          <p><span className="text-slate-400">痛点：</span>{paper.summary.pain_point}</p>
          <div>
            <p className="text-slate-400">核心方法</p>
            <ul className="list-disc pl-5">
              {paper.summary.core_method.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
          <p><span className="text-slate-400">协议：</span>{paper.reproducibility.license_summary}</p>
          <p><span className="text-slate-400">推荐理由：</span>{paper.summary.score_reason}</p>
          <p><span className="text-slate-400">参数/显存：</span>{paper.summary.param_vram}</p>
          <AssetList title="HF 模型" items={paper.huggingface.models} />
          <AssetList title="HF 数据集" items={paper.huggingface.datasets} />
          <AssetList title="HF Space" items={paper.huggingface.spaces} />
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
      <p className="text-slate-400">{title}</p>
      <ul className="space-y-1">
        {items.map((item) => (
          <li key={item}>
            <a href={item} target="_blank" rel="noopener noreferrer" className="text-teal-200 underline">
              {item}
            </a>
          </li>
        ))}
      </ul>
    </div>
  )
}
