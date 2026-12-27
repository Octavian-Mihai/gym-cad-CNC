import { useState } from 'react'
import type { Layout } from './types'
import type { MoodKey } from './scoring'
import { applyPlacements, buildClaudePrompt, generateSuggestions, parseClaudeReply, type Placements, type Suggestion } from './optimizer'

function Mini({ layout, place }: { layout: Layout; place: Placements }) {
  const l = applyPlacements(layout, place)
  return (
    <svg viewBox={`-2 -2 ${layout.wall.w + 4} ${layout.wall.h + 4}`} className="mini">
      <rect x={0} y={0} width={layout.wall.w} height={layout.wall.h} fill="var(--panel)" stroke="var(--muted)" strokeWidth={1.5} />
      {l.items.map((i) => {
        const w = i.rot === 90 || i.rot === 270 ? i.h : i.w
        const h = i.rot === 90 || i.rot === 270 ? i.w : i.h
        return <rect key={i.id} x={i.x - w / 2} y={i.y - h / 2} width={w} height={h} fill={i.color} opacity={i.depth <= 2 ? 0.4 : 0.9} />
      })}
    </svg>
  )
}

export default function Suggestions({ layout, mood, current, onApply }: { layout: Layout; mood: MoodKey; current: number; onApply: (p: Placements) => void }) {
  const [list, setList] = useState<Suggestion[]>([])
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState('')
  const [importOpen, setImportOpen] = useState(false)
  const [text, setText] = useState('')

  const hasMovable = layout.items.some((i) => i.depth > 2 && (i.freq ?? 2) > 0)

  const auto = () => {
    setBusy(true); setMsg('')
    setTimeout(() => {
      const res = generateSuggestions(layout, mood, 4)
      setList((old) => [...res, ...old.filter((o) => o.source === 'claude')])
      setBusy(false)
      if (!res.length) setMsg('Add some movable items first.')
    }, 30)
  }

  const copyPrompt = async () => {
    const t = buildClaudePrompt(layout, mood)
    try { await navigator.clipboard.writeText(t); setMsg('Copied. Paste it into your chat with Claude (attach your wall photo too).') }
    catch { setText(t); setImportOpen(true); setMsg('Could not access the clipboard — prompt is in the box below, copy it from there.') }
  }

  const importReply = () => {
    try {
      const res = parseClaudeReply(text, layout, mood)
      setList((old) => [...res, ...old.filter((o) => o.source !== 'claude')])
      setImportOpen(false); setText(''); setMsg(`Imported ${res.length} suggestion${res.length === 1 ? '' : 's'} from Claude.`)
    } catch (e) { setMsg(`Could not read that reply: ${(e as Error).message}`) }
  }

  return (
    <div className="sugg">
      <h2>Suggestions</h2>
      <div className="row">
        <button onClick={auto} disabled={busy || !hasMovable}>{busy ? 'Thinking…' : 'Auto-suggest'}</button>
        <button onClick={copyPrompt} disabled={!layout.items.length}>Ask Claude</button>
        <button onClick={() => setImportOpen((o) => !o)}>Import reply</button>
      </div>
      {msg && <p className="muted small">{msg}</p>}
      {importOpen && (
        <div className="import">
          <textarea value={text} onChange={(e) => setText(e.target.value)} placeholder="Paste Claude's JSON reply here" rows={6} />
          <div className="row"><button onClick={importReply} disabled={!text.trim()}>Load suggestions</button><button onClick={() => setImportOpen(false)}>Close</button></div>
        </div>
      )}
      {list.map((s) => {
        const delta = s.scores.overall - current
        return (
          <div className="card" key={s.id}>
            <Mini layout={layout} place={s.place} />
            <div className="card-body">
              <div className="card-top"><b>{s.name}</b><span className={`delta ${delta >= 0 ? 'up' : 'down'}`}>{s.scores.overall} ({delta >= 0 ? '+' : ''}{delta})</span></div>
              <div className="muted small">{s.source === 'claude' ? 'Claude · ' : ''}{s.rationale}</div>
              <div className="muted small">Clr {s.scores.clearance ?? '–'} · Erg {s.scores.ergonomics ?? '–'} · Look {s.scores.aesthetics ?? '–'}</div>
              <button onClick={() => onApply(s.place)}>Apply</button>
            </div>
          </div>
        )
      })}
    </div>
  )
}
