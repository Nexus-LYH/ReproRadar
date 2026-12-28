import { Rss } from 'lucide-react'
import type { IndexFile } from '../types/paper'

function formatShanghai(iso: string): string {
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) {
    return iso
  }
  return new Intl.DateTimeFormat('zh-CN', {
    timeZone: 'Asia/Shanghai',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  }).format(date)
}

export function HeaderStats({ index }: { index: IndexFile | null }) {
  return (
    <header className="rounded-3xl border border-white/10 bg-[#0d1b27]/85 p-5 md:p-8">
      <p className="text-xs tracking-[0.28em] text-teal-200/80 uppercase">PaperRadar</p>
      <div className="mt-3 flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
        <div>
          <h1 className="text-3xl font-semibold text-white md:text-4xl">
            LLM & Agent 可复现论文与开源权重雷达
          </h1>
          <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-300">
            每日聚合 Hugging Face Daily Papers 与 arXiv，拦截 Coming Soon 空壳仓库，只展示通过真开源校验的论文。
          </p>
        </div>
        <a
          href="./feed.xml"
          className="inline-flex min-h-10 w-fit items-center gap-2 rounded-full border border-amber-200/30 px-4 py-2 text-sm text-amber-100"
        >
          <Rss size={16} />
          订阅 RSS
        </a>
      </div>
      {index ? (
        <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-4">
          <Stat label="最近更新（北京时间）" value={formatShanghai(index.generated_at)} />
          <Stat label="收录总数" value={String(index.total_papers)} />
          <Stat label="已放权重" value={String(index.verified_weights_count)} />
          <Stat label="可商用" value={String(index.commercial_ok_count)} />
        </div>
      ) : null}
    </header>
  )
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-black/20 px-4 py-3">
      <p className="text-xs text-slate-400">{label}</p>
      <p className="mt-1 text-lg font-semibold text-white md:text-2xl">{value}</p>
    </div>
  )
}
