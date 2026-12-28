import type { IndexFile, SortKey, TagSlug, TimeRange } from '../types/paper'

const TIME_OPTIONS: Array<{ id: TimeRange; label: string }> = [
  { id: 'today', label: '今日' },
  { id: '7d', label: '近 7 天' },
  { id: '30d', label: '近 30 天' },
  { id: 'all', label: '全部' },
]

export function FilterBar({
  index,
  query,
  tags,
  weightsOnly,
  commercialOnly,
  timeRange,
  sortKey,
  onQuery,
  onToggleTag,
  onWeightsOnly,
  onCommercialOnly,
  onTimeRange,
  onSortKey,
  onReset,
}: {
  index: IndexFile | null
  query: string
  tags: TagSlug[]
  weightsOnly: boolean
  commercialOnly: boolean
  timeRange: TimeRange
  sortKey: SortKey
  onQuery: (value: string) => void
  onToggleTag: (slug: TagSlug) => void
  onWeightsOnly: (value: boolean) => void
  onCommercialOnly: (value: boolean) => void
  onTimeRange: (value: TimeRange) => void
  onSortKey: (value: SortKey) => void
  onReset: () => void
}) {
  return (
    <section className="mt-6 rounded-3xl border border-white/10 bg-[#0d1b27]/70 p-4 md:p-5">
      <div className="flex flex-col gap-3 md:flex-row">
        <input
          value={query}
          onChange={(event) => onQuery(event.target.value)}
          placeholder="搜索论文、作者或仓库"
          className="min-h-10 w-full rounded-2xl border border-white/10 bg-black/20 px-4 py-3 text-sm text-white outline-none placeholder:text-slate-500"
        />
        <select
          value={sortKey}
          onChange={(event) => onSortKey(event.target.value as SortKey)}
          className="min-h-10 rounded-2xl border border-white/10 bg-black/20 px-4 py-3 text-sm text-white"
        >
          <option value="hot">综合热度</option>
          <option value="latest">最新发布</option>
          <option value="stars">Star 增速</option>
        </select>
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        {(index?.tags ?? []).map((item) => {
          const active = tags.includes(item.slug)
          return (
            <button
              key={item.slug}
              type="button"
              onClick={() => onToggleTag(item.slug)}
              className={`min-h-10 rounded-full border px-3 py-1.5 text-sm ${
                active ? 'border-teal-200 bg-teal-300 text-slate-950' : 'border-white/10 bg-white/5 text-slate-200'
              }`}
            >
              {item.label} {item.count}
            </button>
          )
        })}
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        {TIME_OPTIONS.map((item) => (
          <button
            key={item.id}
            type="button"
            onClick={() => onTimeRange(item.id)}
            className={`min-h-10 rounded-full border px-3 py-1.5 text-sm ${
              timeRange === item.id ? 'border-amber-200 bg-amber-200 text-slate-950' : 'border-white/10 bg-white/5'
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>

      <div className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-center">
        <label className="flex min-h-10 items-center gap-3 rounded-2xl border border-white/10 bg-black/20 px-4 py-3 text-sm">
          <input type="checkbox" checked={weightsOnly} onChange={(event) => onWeightsOnly(event.target.checked)} />
          仅看已放权重
        </label>
        <label className="flex min-h-10 items-center gap-3 rounded-2xl border border-white/10 bg-black/20 px-4 py-3 text-sm">
          <input
            type="checkbox"
            checked={commercialOnly}
            onChange={(event) => onCommercialOnly(event.target.checked)}
          />
          仅看可商用
        </label>
        <button
          type="button"
          onClick={onReset}
          className="min-h-10 rounded-2xl border border-white/10 px-4 py-2 text-sm text-slate-200"
        >
          重置筛选
        </button>
      </div>
    </section>
  )
}
