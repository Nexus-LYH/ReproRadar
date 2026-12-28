import { useState } from 'react'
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
  resultCount,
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
  resultCount: number
  onQuery: (value: string) => void
  onToggleTag: (slug: TagSlug) => void
  onWeightsOnly: (value: boolean) => void
  onCommercialOnly: (value: boolean) => void
  onTimeRange: (value: TimeRange) => void
  onSortKey: (value: SortKey) => void
  onReset: () => void
}) {
  const [open, setOpen] = useState(false)
  return (
    <aside className="lg:sticky lg:top-6">
      <div className="rounded-[28px] border border-[#ddd4c6] bg-[#fffdf8] p-5">
        <div className="flex items-baseline justify-between gap-3">
          <h2 className="text-sm font-semibold text-[#1c1915]">筛选</h2>
          <p className="text-xs text-[#5c5348]">{resultCount} 篇</p>
        </div>
        <button
          type="button"
          className="mt-3 min-h-10 w-full rounded-2xl bg-[#f3ece1] text-sm text-[#1c1915] lg:hidden"
          onClick={() => setOpen((value) => !value)}
        >
          {open ? '收起筛选' : '展开筛选'}
        </button>

        <input
          value={query}
          onChange={(event) => onQuery(event.target.value)}
          placeholder="搜索论文、作者或仓库"
          className="mt-4 min-h-11 w-full rounded-2xl border border-[#ddd4c6] bg-[#f7f1e7] px-4 text-sm text-[#1c1915] outline-none placeholder:text-[#5c5348]"
        />

        <div className={`${open ? 'block' : 'hidden'} lg:block`}>
        <label className="mt-4 block text-xs text-[#5c5348]">
          排序
          <select
            value={sortKey}
            onChange={(event) => onSortKey(event.target.value as SortKey)}
            className="mt-2 min-h-11 w-full rounded-2xl border border-[#ddd4c6] bg-[#f7f1e7] px-3 text-sm text-[#1c1915]"
          >
            <option value="hot">综合热度</option>
            <option value="latest">最新发布</option>
            <option value="stars">Star 增速</option>
          </select>
        </label>

        <div className="mt-5">
          <p className="text-xs text-[#5c5348]">方向</p>
          <div className="mt-2 flex flex-wrap gap-2">
            {(index?.tags ?? []).map((item) => {
              const active = tags.includes(item.slug)
              return (
                <button
                  key={item.slug}
                  type="button"
                  onClick={() => onToggleTag(item.slug)}
                  className={`min-h-9 rounded-full px-3 text-xs ${
                    active ? 'bg-[#1c1915] text-[#fffdf8]' : 'bg-[#f3ece1] text-[#3f382f]'
                  }`}
                >
                  {item.label}
                  <span className="ml-1 opacity-70">{item.count}</span>
                </button>
              )
            })}
          </div>
        </div>

        <div className="mt-5">
          <p className="text-xs text-[#5c5348]">时间</p>
          <div className="mt-2 grid grid-cols-2 gap-2">
            {TIME_OPTIONS.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => onTimeRange(item.id)}
                className={`min-h-10 rounded-2xl text-sm ${
                  timeRange === item.id ? 'bg-[#9a3412] text-white' : 'bg-[#f3ece1] text-[#3f382f]'
                }`}
              >
                {item.label}
              </button>
            ))}
          </div>
        </div>

        <div className="mt-5 space-y-2">
          <label className="flex min-h-10 items-center gap-3 text-sm text-[#1c1915]">
            <input type="checkbox" checked={weightsOnly} onChange={(event) => onWeightsOnly(event.target.checked)} />
            仅看已放权重
          </label>
          <label className="flex min-h-10 items-center gap-3 text-sm text-[#1c1915]">
            <input
              type="checkbox"
              checked={commercialOnly}
              onChange={(event) => onCommercialOnly(event.target.checked)}
            />
            仅看可商用
          </label>
        </div>

        <button
          type="button"
          onClick={onReset}
          className="mt-4 min-h-10 w-full rounded-2xl border border-[#ddd4c6] text-sm text-[#3f382f]"
        >
          重置筛选
        </button>
        </div>
      </div>
    </aside>
  )
}
