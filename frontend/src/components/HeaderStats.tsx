import { Moon, Rss, Sun } from 'lucide-react'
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

export function HeaderStats({
  index,
  dark,
  onToggleDark,
}: {
  index: IndexFile | null
  dark: boolean
  onToggleDark: () => void
}) {
  return (
    <header className="border-b border-[var(--line)] pb-8">
      <div className="flex items-center justify-between gap-4">
        <p className="text-[11px] font-semibold tracking-[0.32em] text-[var(--accent)] uppercase">PaperRadar</p>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={onToggleDark}
            className="inline-flex min-h-10 items-center gap-2 rounded-full border border-[var(--line)] bg-[var(--card)] px-4 text-sm text-[var(--ink)]"
          >
            {dark ? <Sun size={15} /> : <Moon size={15} />}
            {dark ? '浅色' : '深色'}
          </button>
          <a
            href="./feed.xml"
            className="inline-flex min-h-10 items-center gap-2 rounded-full border border-[var(--line)] bg-[var(--card)] px-4 text-sm text-[var(--ink)]"
          >
            <Rss size={15} />
            RSS
          </a>
        </div>
      </div>
      <h1 className="serif mt-4 max-w-3xl text-4xl leading-[1.15] text-[var(--ink)] md:text-5xl">
        可复现的 LLM 与 Agent 论文
      </h1>
      <p className="mt-4 max-w-2xl text-[15px] leading-7 text-[var(--muted)]">
        每日核对 Hugging Face 与 arXiv。只有代码或权重真正可获取的论文会进入这份雷达。
      </p>
      {index ? (
        <dl className="mt-8 grid grid-cols-2 gap-6 md:grid-cols-4">
          <Stat label="最近更新" value={formatShanghai(index.generated_at)} hint="北京时间" />
          <Stat label="收录" value={String(index.total_papers)} hint="篇论文" />
          <Stat label="已放权重" value={String(index.verified_weights_count)} hint="可下载" />
          <Stat label="可商用" value={String(index.commercial_ok_count)} hint="协议明确" />
        </dl>
      ) : null}
    </header>
  )
}

function Stat({ label, value, hint }: { label: string; value: string; hint: string }) {
  return (
    <div>
      <dt className="text-xs tracking-wide text-[var(--muted)]">{label}</dt>
      <dd className="serif mt-1 text-2xl text-[var(--ink)] md:text-3xl">{value}</dd>
      <p className="mt-1 text-xs text-[var(--muted)]">{hint}</p>
    </div>
  )
}
