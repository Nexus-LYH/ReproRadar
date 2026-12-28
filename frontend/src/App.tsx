import { useEffect, useMemo, useState } from 'react'
import { FilterBar } from './components/FilterBar'
import { HeaderStats } from './components/HeaderStats'
import { PaperCard } from './components/PaperCard'
import { PaperDetailModal } from './components/PaperDetailModal'
import type { IndexFile, Paper, SortKey, TagSlug, TimeRange } from './types/paper'

function readParams() {
  const params = new URLSearchParams(window.location.search)
  return {
    query: params.get('q') ?? '',
    tags: (params.get('tags') ?? '').split(',').filter(Boolean) as TagSlug[],
    weightsOnly: params.get('weights') === '1',
    commercialOnly: params.get('commercial') === '1',
    timeRange: (params.get('time') as TimeRange) || 'all',
    sortKey: (params.get('sort') as SortKey) || 'hot',
  }
}

function inTimeRange(dateText: string, range: TimeRange): boolean {
  if (range === 'all' || !dateText) return true
  const published = new Date(`${dateText}T00:00:00+08:00`)
  const now = new Date()
  const diffDays = (now.getTime() - published.getTime()) / 86400000
  if (range === 'today') return diffDays < 1.5
  if (range === '7d') return diffDays <= 7
  return diffDays <= 30
}

export default function App() {
  const initial = readParams()
  const [papers, setPapers] = useState<Paper[]>([])
  const [index, setIndex] = useState<IndexFile | null>(null)
  const [status, setStatus] = useState<'loading' | 'ready' | 'error'>('loading')
  const [error, setError] = useState('')
  const [query, setQuery] = useState(initial.query)
  const [tags, setTags] = useState<TagSlug[]>(initial.tags)
  const [weightsOnly, setWeightsOnly] = useState(initial.weightsOnly)
  const [commercialOnly, setCommercialOnly] = useState(initial.commercialOnly)
  const [timeRange, setTimeRange] = useState<TimeRange>(initial.timeRange)
  const [sortKey, setSortKey] = useState<SortKey>(initial.sortKey)
  const [active, setActive] = useState<Paper | null>(null)
  const [favoritesOnly, setFavoritesOnly] = useState(false)
  const [favorites, setFavorites] = useState<string[]>(() => {
    try {
      return JSON.parse(localStorage.getItem('paperradar-favorites') || '[]') as string[]
    } catch {
      return []
    }
  })
  const [dark, setDark] = useState(() => localStorage.getItem('paperradar-theme') === 'dark')

  useEffect(() => {
    document.documentElement.classList.toggle('dark', dark)
    localStorage.setItem('paperradar-theme', dark ? 'dark' : 'light')
  }, [dark])

  useEffect(() => {
    localStorage.setItem('paperradar-favorites', JSON.stringify(favorites))
  }, [favorites])

  useEffect(() => {
    Promise.all([fetch('./data/papers.json'), fetch('./data/index.json')])
      .then(async ([papersRes, indexRes]) => {
        if (!papersRes.ok || !indexRes.ok) {
          throw new Error('静态数据加载失败')
        }
        setPapers((await papersRes.json()) as Paper[])
        setIndex((await indexRes.json()) as IndexFile)
        setStatus('ready')
      })
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : '加载失败')
        setStatus('error')
      })
  }, [])

  useEffect(() => {
    const params = new URLSearchParams()
    if (query) params.set('q', query)
    if (tags.length) params.set('tags', tags.join(','))
    if (weightsOnly) params.set('weights', '1')
    if (commercialOnly) params.set('commercial', '1')
    if (timeRange !== 'all') params.set('time', timeRange)
    if (sortKey !== 'hot') params.set('sort', sortKey)
    const next = params.toString()
    const url = next ? `${window.location.pathname}?${next}` : window.location.pathname
    window.history.replaceState(null, '', url)
  }, [query, tags, weightsOnly, commercialOnly, timeRange, sortKey])

  const visible = useMemo(() => {
    const needle = query.trim().toLowerCase()
    const filtered = papers.filter((paper) => {
      if (tags.length && !tags.some((tag) => paper.summary.tags.includes(tag))) return false
      if (weightsOnly && !paper.huggingface.has_weights) return false
      if (commercialOnly && paper.reproducibility.commercial_use !== 'yes') return false
      if (favoritesOnly && !favorites.includes(paper.id)) return false
      if (!inTimeRange(paper.published_date, timeRange)) return false
      if (!needle) return true
      const haystack = [
        paper.title,
        paper.summary.one_liner,
        paper.summary.pain_point,
        paper.authors.join(' '),
        paper.github?.repo_full_name ?? '',
      ]
        .join(' ')
        .toLowerCase()
      return haystack.includes(needle)
    })
    return filtered.sort((a, b) => {
      if (sortKey === 'latest') return b.published_date.localeCompare(a.published_date)
      if (sortKey === 'stars') {
        return (b.github?.star_velocity_daily ?? 0) - (a.github?.star_velocity_daily ?? 0)
      }
      return b.metrics.hot_score - a.metrics.hot_score
    })
  }, [papers, query, tags, weightsOnly, commercialOnly, favoritesOnly, favorites, timeRange, sortKey])

  return (
    <div className="mx-auto min-h-screen max-w-6xl px-4 py-8 md:px-8 md:py-12">
      <HeaderStats index={index} dark={dark} onToggleDark={() => setDark((value) => !value)} />
      <div className="mt-8 grid gap-8 lg:grid-cols-[280px_minmax(0,1fr)]">
      <FilterBar
        index={index}
        query={query}
        tags={tags}
        weightsOnly={weightsOnly}
        commercialOnly={commercialOnly}
        favoritesOnly={favoritesOnly}
        timeRange={timeRange}
        sortKey={sortKey}
        onQuery={setQuery}
        onToggleTag={(slug) =>
          setTags((current) => (current.includes(slug) ? current.filter((item) => item !== slug) : [...current, slug]))
        }
        onWeightsOnly={setWeightsOnly}
        onCommercialOnly={setCommercialOnly}
        onFavoritesOnly={setFavoritesOnly}
        onTimeRange={setTimeRange}
        onSortKey={setSortKey}
        resultCount={visible.length}
        onReset={() => {
          setQuery('')
          setTags([])
          setWeightsOnly(false)
          setCommercialOnly(false)
          setFavoritesOnly(false)
          setTimeRange('all')
          setSortKey('hot')
        }}
      />
      <main>
        {status === 'loading' ? <Skeleton /> : null}
        {status === 'error' ? <State text={error} /> : null}
        {status === 'ready' && visible.length === 0 ? <State text="没有符合条件的论文，可重置筛选后再试。" /> : null}
        {status === 'ready'
          ? visible.map((paper) => (
              <PaperCard
                key={paper.id}
                paper={paper}
                saved={favorites.includes(paper.id)}
                onOpen={() => setActive(paper)}
                onToggleSave={() =>
                  setFavorites((current) =>
                    current.includes(paper.id) ? current.filter((id) => id !== paper.id) : [...current, paper.id],
                  )
                }
              />
            ))
          : null}
      </main>
      </div>
      {active ? <PaperDetailModal paper={active} onClose={() => setActive(null)} /> : null}
    </div>
  )
}

function State({ text }: { text: string }) {
  return <div className="border-b border-[var(--line)] py-16 text-center text-[var(--muted)]">{text}</div>
}

function Skeleton() {
  return (
    <div className="space-y-4" aria-hidden="true">
      {[0, 1, 2].map((item) => (
        <div key={item} className="animate-pulse border-b border-[var(--line)] py-6">
          <div className="h-3 w-32 rounded bg-[var(--soft)]" />
          <div className="mt-3 h-7 w-4/5 rounded bg-[var(--soft)]" />
          <div className="mt-3 h-4 w-full rounded bg-[var(--soft)]" />
        </div>
      ))}
    </div>
  )
}
