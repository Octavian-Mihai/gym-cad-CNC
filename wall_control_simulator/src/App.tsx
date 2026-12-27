import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Stage, Layer, Rect, Group, Text, Line, Circle, Image as KImage, Transformer } from 'react-konva'
import type { Item, ItemStatus, Layout, Mount, Photo, Preset, Rot } from './types'
import { PRESETS } from './library'
import { bodyRect, clearRect, computeStatus, effSize, snap } from './geometry'
import { MOODS, computeScores, type MoodKey } from './scoring'
import Suggestions from './Suggestions'
import { applyPlacements, type Placements } from './optimizer'

const PAD = 28
const TOP = 56
const STORE_KEY = 'wcs.layout.v1'
const PHOTO_KEY = 'wcs.photo.v1'

const defaultLayout: Layout = { wall: { w: 300, h: 240 }, items: [], photo: null }

let uid = 0
const newId = () => `i${Date.now().toString(36)}${(uid++).toString(36)}`

function loadInitial(): Layout {
  try {
    const raw = localStorage.getItem(STORE_KEY)
    if (!raw) return defaultLayout
    const l = JSON.parse(raw) as Layout
    const photoRaw = localStorage.getItem(PHOTO_KEY)
    l.photo = photoRaw ? (JSON.parse(photoRaw) as Photo) : null
    return l
  } catch {
    return defaultLayout
  }
}

function useImage(src: string | undefined) {
  const [img, setImg] = useState<HTMLImageElement | null>(null)
  useEffect(() => {
    if (!src) { setImg(null); return }
    const i = new window.Image()
    i.onload = () => setImg(i)
    i.src = src
  }, [src])
  return img
}


/** Number field that lets you type freely; clamps and commits on blur / Enter. */
function NumField({ value, min = -Infinity, max = Infinity, onCommit }: { value: number; min?: number; max?: number; onCommit: (n: number) => void }) {
  const [draft, setDraft] = useState<string | null>(null)
  const finish = () => {
    if (draft === null) return
    const n = parseFloat(draft)
    if (Number.isFinite(n)) onCommit(Math.min(max, Math.max(min, n)))
    setDraft(null)
  }
  return (
    <input
      type="number"
      value={draft ?? String(value)}
      onChange={(e) => setDraft(e.target.value)}
      onBlur={finish}
      onKeyDown={(e) => { if (e.key === 'Enter') (e.target as HTMLInputElement).blur(); if (e.key === 'Escape') setDraft(null) }}
    />
  )
}

function ScoreBar({ label, value }: { label: string; value: number | null }) {
  const color = value === null ? 'var(--line)' : value >= 80 ? 'var(--good)' : value >= 55 ? 'var(--warn)' : 'var(--bad)'
  return (
    <div className="score">
      <div className="score-top"><span>{label}</span><b>{value === null ? '–' : value}</b></div>
      <div className="bar"><div style={{ width: `${value ?? 0}%`, background: color }} /></div>
    </div>
  )
}

const STATUS_STROKE: Record<ItemStatus, string> = { ok: '#0f172a', clearance: '#f59e0b', collide: '#ef4444' }

export default function App() {
  const [layout, setLayoutRaw] = useState<Layout>(loadInitial)
  const [past, setPast] = useState<Layout[]>([])
  const [future, setFuture] = useState<Layout[]>([])
  const [selected, setSelected] = useState<string | null>(null)
  const [gridStep, setGridStep] = useState(5)
  const [showClearance, setShowClearance] = useState(true)
  const [movePhoto, setMovePhoto] = useState(false)
  const [showReach, setShowReach] = useState(true)
  const [mood, setMood] = useState<MoodKey>(() => {
    try { const m = localStorage.getItem('wcs.mood') as MoodKey | null; return m && m in MOODS ? m : 'balanced' } catch { return 'balanced' }
  })
  useEffect(() => { try { localStorage.setItem('wcs.mood', mood) } catch { /* ignore */ } }, [mood])
  const [calib, setCalib] = useState<{ active: boolean; pts: { x: number; y: number }[]; len: string }>({ active: false, pts: [], len: '' })
  const [box, setBox] = useState({ w: 800, h: 600 })
  const wrapRef = useRef<HTMLDivElement>(null)
  const stageRef = useRef<any>(null)
  const fileRef = useRef<HTMLInputElement>(null)
  const photoInputRef = useRef<HTMLInputElement>(null)

  const photoImg = useImage(layout.photo?.src)
  const photoNodeRef = useRef<any>(null)
  const trRef = useRef<any>(null)
  useEffect(() => {
    const tr = trRef.current
    if (!tr) return
    if (movePhoto && !calib.active && photoNodeRef.current) tr.nodes([photoNodeRef.current])
    else tr.nodes([])
    tr.getLayer()?.batchDraw()
  }, [movePhoto, calib.active, photoImg, layout.photo?.scale])

  // ---- history -----------------------------------------------------------
  const commit = useCallback((next: Layout | ((l: Layout) => Layout)) => {
    setLayoutRaw((cur) => {
      const n = typeof next === 'function' ? next(cur) : next
      setPast((p) => [...p.slice(-99), cur])
      setFuture([])
      return n
    })
  }, [])
  const live = useCallback((fn: (l: Layout) => Layout) => setLayoutRaw(fn), [])
  const pushPast = useCallback(() => {
    setLayoutRaw((cur) => { setPast((p) => [...p.slice(-99), cur]); setFuture([]); return cur })
  }, [])
  const undo = useCallback(() => {
    setPast((p) => {
      if (!p.length) return p
      const prev = p[p.length - 1]
      setLayoutRaw((cur) => { setFuture((f) => [cur, ...f]); return prev })
      return p.slice(0, -1)
    })
  }, [])
  const redo = useCallback(() => {
    setFuture((f) => {
      if (!f.length) return f
      const nxt = f[0]
      setLayoutRaw((cur) => { setPast((p) => [...p, cur]); return nxt })
      return f.slice(1)
    })
  }, [])

  // ---- persistence -------------------------------------------------------
  useEffect(() => {
    try {
      localStorage.setItem(STORE_KEY, JSON.stringify({ ...layout, photo: null }))
      if (layout.photo) localStorage.setItem(PHOTO_KEY, JSON.stringify(layout.photo))
      else localStorage.removeItem(PHOTO_KEY)
    } catch { /* quota: photo too large to autosave, layout still saved */
      try { localStorage.setItem(STORE_KEY, JSON.stringify({ ...layout, photo: null })) } catch { /* ignore */ }
    }
  }, [layout])

  // ---- sizing ------------------------------------------------------------
  useEffect(() => {
    const el = wrapRef.current
    if (!el) return
    const ro = new ResizeObserver(() => setBox({ w: el.clientWidth, h: el.clientHeight }))
    ro.observe(el)
    setBox({ w: el.clientWidth, h: el.clientHeight })
    return () => ro.disconnect()
  }, [])
  const s = Math.max(0.2, Math.min((box.w - 2 * PAD) / layout.wall.w, (box.h - TOP - PAD) / layout.wall.h))

  const status = useMemo(() => computeStatus(layout), [layout])
  const scores = useMemo(() => computeScores(layout, status, MOODS[mood]), [layout, status, mood])
  const sel = layout.items.find((i) => i.id === selected) ?? null

  // ---- item ops ----------------------------------------------------------
  const patchItem = (id: string, patch: Partial<Item>, record = true) => {
    const fn = (l: Layout): Layout => ({ ...l, items: l.items.map((i) => (i.id === id ? { ...i, ...patch } : i)) })
    record ? commit(fn) : live(fn)
  }
  const addPreset = (p: Preset) => {
    const it: Item = {
      id: newId(), name: p.name, w: p.w, h: p.h, depth: p.depth, clearance: p.clearance, color: p.color,
      freq: p.freq, heavy: p.heavy, mount: p.mount, rot: 0, x: snap(layout.wall.w / 2, gridStep), y: snap(layout.wall.h / 2, gridStep),
    }
    commit((l) => ({ ...l, items: [...l.items, it] }))
    setSelected(it.id)
  }
  const removeSel = useCallback(() => {
    if (!selected) return
    commit((l) => ({ ...l, items: l.items.filter((i) => i.id !== selected) }))
    setSelected(null)
  }, [selected, commit])
  const rotateSel = useCallback(() => {
    if (!selected) return
    commit((l) => ({ ...l, items: l.items.map((i) => (i.id === selected ? { ...i, rot: ((i.rot + 90) % 360) as Rot } : i)) }))
  }, [selected, commit])
  const dupSel = useCallback(() => {
    const it = layout.items.find((i) => i.id === selected)
    if (!it) return
    const c = { ...it, id: newId(), x: it.x + 10, y: it.y + 10 }
    commit((l) => ({ ...l, items: [...l.items, c] }))
    setSelected(c.id)
  }, [layout.items, selected, commit])

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement
      if (t.tagName === 'INPUT' || t.tagName === 'SELECT' || t.tagName === 'TEXTAREA') return
      const mod = e.metaKey || e.ctrlKey
      if (mod && e.key.toLowerCase() === 'z') { e.preventDefault(); e.shiftKey ? redo() : undo(); return }
      if (mod && e.key.toLowerCase() === 'd') { e.preventDefault(); dupSel(); return }
      if (e.key === 'Delete' || e.key === 'Backspace') { e.preventDefault(); removeSel(); return }
      if (e.key.toLowerCase() === 'r' && !mod) { rotateSel(); return }
      if (selected && e.key.startsWith('Arrow')) {
        e.preventDefault()
        const d = e.shiftKey ? 10 : 1
        const dx = e.key === 'ArrowLeft' ? -d : e.key === 'ArrowRight' ? d : 0
        const dy = e.key === 'ArrowUp' ? -d : e.key === 'ArrowDown' ? d : 0
        commit((l) => ({ ...l, items: l.items.map((i) => (i.id === selected ? { ...i, x: i.x + dx, y: i.y + dy } : i)) }))
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [undo, redo, dupSel, removeSel, rotateSel, selected, commit])

  // ---- photo -------------------------------------------------------------
  const onPhotoFile = (f: File | undefined) => {
    if (!f) return
    const reader = new FileReader()
    reader.onload = () => {
      const src = String(reader.result)
      const im = new window.Image()
      im.onload = () => {
        const scale = Math.min(layout.wall.w / im.width, layout.wall.h / im.height)
        commit((l) => ({ ...l, photo: { src, x: 0, y: 0, scale, opacity: 0.55 } }))
      }
      im.src = src
    }
    reader.readAsDataURL(f)
  }

  // paste (Cmd/Ctrl+V) or drag-and-drop an image anywhere on the page
  const photoHandler = useRef(onPhotoFile)
  photoHandler.current = onPhotoFile
  useEffect(() => {
    const onPaste = (e: ClipboardEvent) => {
      const t = e.target as HTMLElement
      if (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA') return
      const f = [...(e.clipboardData?.files ?? [])].find((x) => x.type.startsWith('image/'))
      if (f) { e.preventDefault(); photoHandler.current(f) }
    }
    const onDragOver = (e: DragEvent) => { if (e.dataTransfer?.types.includes('Files')) e.preventDefault() }
    const onDrop = (e: DragEvent) => {
      const f = [...(e.dataTransfer?.files ?? [])].find((x) => x.type.startsWith('image/'))
      if (f) { e.preventDefault(); photoHandler.current(f) }
    }
    window.addEventListener('paste', onPaste)
    window.addEventListener('dragover', onDragOver)
    window.addEventListener('drop', onDrop)
    return () => {
      window.removeEventListener('paste', onPaste)
      window.removeEventListener('dragover', onDragOver)
      window.removeEventListener('drop', onDrop)
    }
  }, [])

  const stagePointToCm = () => {
    const p = stageRef.current?.getPointerPosition()
    if (!p) return null
    return { x: (p.x - PAD) / s, y: (p.y - TOP) / s }
  }

  const onStageClick = (e: any) => {
    if (calib.active) {
      const p = stagePointToCm()
      if (p && calib.pts.length < 2) setCalib((c) => ({ ...c, pts: [...c.pts, p] }))
      return
    }
    if (e.target === e.target.getStage() || e.target.name() === 'bg') setSelected(null)
  }

  const applyCalib = () => {
    const len = parseFloat(calib.len)
    if (!layout.photo || calib.pts.length < 2 || !(len > 0)) return
    const [a, b] = calib.pts
    const d = Math.hypot(b.x - a.x, b.y - a.y)
    if (d < 0.1) return
    const k = len / d
    const ph = layout.photo
    commit((l) => ({
      ...l,
      photo: { ...ph, scale: ph.scale * k, x: a.x - (a.x - ph.x) * k, y: a.y - (a.y - ph.y) * k },
    }))
    setCalib({ active: false, pts: [], len: '' })
  }

  // ---- file io -----------------------------------------------------------
  const exportJson = () => {
    const blob = new Blob([JSON.stringify(layout, null, 2)], { type: 'application/json' })
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = 'wall-layout.json'
    a.click()
    URL.revokeObjectURL(a.href)
  }
  const importJson = (f: File | undefined) => {
    if (!f) return
    const r = new FileReader()
    r.onload = () => {
      try {
        const l = JSON.parse(String(r.result)) as Layout
        if (!l.wall || !Array.isArray(l.items)) throw new Error('bad file')
        commit({ wall: l.wall, items: l.items, photo: l.photo ?? null })
        setSelected(null)
      } catch { alert('Could not read that layout file.') }
    }
    r.readAsText(f)
  }

  const groups = useMemo(() => [...new Set(PRESETS.map((p) => p.group))], [])
  const issues = Object.values(status).filter((v) => v !== 'ok').length


  // ---- grid lines --------------------------------------------------------
  const gridLines: JSX.Element[] = []
  for (let x = 0; x <= layout.wall.w; x += 10)
    gridLines.push(<Line key={`gx${x}`} points={[x, 0, x, layout.wall.h]} stroke={x % 50 === 0 ? '#cbd5e1' : '#e8edf3'} strokeWidth={1} strokeScaleEnabled={false} listening={false} />)
  for (let y = 0; y <= layout.wall.h; y += 10)
    gridLines.push(<Line key={`gy${y}`} points={[0, y, layout.wall.w, y]} stroke={y % 50 === 0 ? '#cbd5e1' : '#e8edf3'} strokeWidth={1} strokeScaleEnabled={false} listening={false} />)

  return (
    <div className="app">
      <aside className="side left">
        <h1>Wall Control Simulator</h1>

        <section>
          <h2>Wall</h2>
          <div className="row">
            <label>Width cm<NumField value={layout.wall.w} min={10} onCommit={(n) => commit((l) => ({ ...l, wall: { ...l.wall, w: n } }))} /></label>
            <label>Height cm<NumField value={layout.wall.h} min={10} onCommit={(n) => commit((l) => ({ ...l, wall: { ...l.wall, h: n } }))} /></label>
          </div>
          <label>Wall bottom is __ cm above the floor
            <NumField value={layout.wall.floor ?? 0} min={0} onCommit={(n) => commit((l) => ({ ...l, wall: { ...l.wall, floor: n } }))} />
          </label>
          <div className="row">
            <label>Snap<select value={gridStep} onChange={(e) => setGridStep(Number(e.target.value))}>
              <option value={0}>off</option><option value={1}>1 cm</option><option value={5}>5 cm</option><option value={10}>10 cm</option>
            </select></label>
            <label className="check"><input type="checkbox" checked={showClearance} onChange={(e) => setShowClearance(e.target.checked)} />Show clearance</label>
          </div>
          <div className="row">
            <label className="check"><input type="checkbox" checked={showReach} onChange={(e) => setShowReach(e.target.checked)} />Show easy-reach zone (90–150 cm)</label>
          </div>
        </section>

        <section>
          <h2>Photo</h2>
          <input ref={photoInputRef} type="file" accept="image/*" hidden onChange={(e) => { onPhotoFile(e.target.files?.[0]); e.target.value = '' }} />
          <p className="muted">Or paste (⌘/Ctrl+V) or drop an image anywhere.</p>
          <div className="row">
            <button onClick={() => photoInputRef.current?.click()}>{layout.photo ? 'Replace photo' : 'Upload photo'}</button>
            
            {layout.photo && <button onClick={() => commit((l) => ({ ...l, photo: null }))}>Remove</button>}
          </div>
          {layout.photo && (
            <>
              <label>Opacity<input type="range" min={0.1} max={1} step={0.05} value={layout.photo.opacity} onChange={(e) => live((l) => ({ ...l, photo: l.photo && { ...l.photo, opacity: Number(e.target.value) } }))} /></label>
              {photoImg && (
                <label>Photo size
                  <input type="range" min={0.05} max={4} step={0.01}
                    value={layout.photo.scale / Math.min(layout.wall.w / photoImg.width, layout.wall.h / photoImg.height)}
                    onPointerDown={pushPast}
                    onChange={(e) => {
                      const base = Math.min(layout.wall.w / photoImg.width, layout.wall.h / photoImg.height)
                      const k = (Number(e.target.value) * base) / layout.photo!.scale
                      const cx = layout.wall.w / 2, cy = layout.wall.h / 2
                      live((l) => l.photo ? { ...l, photo: { ...l.photo, scale: l.photo.scale * k, x: cx - (cx - l.photo.x) * k, y: cy - (cy - l.photo.y) * k } } : l)
                    }} />
                </label>
              )}
              <label className="check"><input type="checkbox" checked={movePhoto} onChange={(e) => setMovePhoto(e.target.checked)} />Move / resize photo (drag, corners, or scroll wheel)</label>
              <div className="row">
                <button onClick={() => photoImg && commit((l) => ({ ...l, photo: l.photo && { ...l.photo, x: 0, y: 0, scale: l.wall.w / photoImg.width } }))}>Fit width</button>
                <button onClick={() => photoImg && commit((l) => ({ ...l, photo: l.photo && { ...l.photo, x: 0, y: 0, scale: Math.min(l.wall.w / photoImg.width, l.wall.h / photoImg.height) } }))}>Fit inside</button>
              </div>
              {!calib.active ? (
                <button onClick={() => setCalib({ active: true, pts: [], len: '' })}>Calibrate scale</button>
              ) : (
                <div className="calib">
                  <p>{calib.pts.length < 2 ? `Click point ${calib.pts.length + 1} of 2 on something with a known length (door frame, plate tree…)` : 'Enter the real distance between the two points.'}</p>
                  <div className="row">
                    <input type="number" placeholder="cm" value={calib.len} onChange={(e) => setCalib((c) => ({ ...c, len: e.target.value }))} />
                    <button disabled={calib.pts.length < 2 || !(parseFloat(calib.len) > 0)} onClick={applyCalib}>Apply</button>
                    <button onClick={() => setCalib({ active: false, pts: [], len: '' })}>Cancel</button>
                  </div>
                </div>
              )}
            </>
          )}
        </section>

        <section>
          <h2>Add items</h2>
          {groups.map((g) => (
            <div key={g}>
              <h3>{g}</h3>
              <div className="chips">
                {PRESETS.filter((p) => p.group === g).map((p) => (
                  <button key={p.name} className="chip" onClick={() => addPreset(p)} title={`${p.w} × ${p.h} cm, depth ${p.depth} cm`}>
                    <span className="dot" style={{ background: p.color }} />{p.name}
                  </button>
                ))}
              </div>
            </div>
          ))}
        </section>
      </aside>

      <main className="stagewrap" ref={wrapRef}>
        <div className="toolbar">
          <button onClick={undo} disabled={!past.length}>Undo</button>
          <button onClick={redo} disabled={!future.length}>Redo</button>
          <button onClick={exportJson}>Save layout</button>
          <button onClick={() => fileRef.current?.click()}>Load layout</button>
          <input ref={fileRef} type="file" accept="application/json" hidden onChange={(e) => { importJson(e.target.files?.[0]); e.target.value = '' }} />
          <span className={`badge ${issues ? 'warn' : 'good'}`}>{layout.items.length} items · {issues ? `${issues} with issues` : 'no conflicts'}</span>
        </div>
        <Stage ref={stageRef} width={box.w} height={box.h} onWheel={(e) => {
          if (!movePhoto || !layout.photo) return
          e.evt.preventDefault()
          const p = stagePointToCm(); if (!p) return
          const k = e.evt.deltaY < 0 ? 1.05 : 1 / 1.05
          live((l) => l.photo ? { ...l, photo: { ...l.photo, scale: l.photo.scale * k, x: p.x - (p.x - l.photo.x) * k, y: p.y - (p.y - l.photo.y) * k } } : l)
        }} onClick={onStageClick} onTap={onStageClick} style={{ cursor: calib.active ? 'crosshair' : 'default' }}>
          <Layer x={PAD} y={TOP} scaleX={s} scaleY={s}>
            <Rect name="bg" x={0} y={0} width={layout.wall.w} height={layout.wall.h} fill="#ffffff" stroke="#0f172a" strokeWidth={2} strokeScaleEnabled={false} shadowColor="#000" shadowBlur={12} shadowOpacity={0.12} />
            {layout.photo && photoImg && (
              <KImage
                ref={photoNodeRef}
                image={photoImg}
                x={layout.photo.x}
                y={layout.photo.y}
                scaleX={layout.photo.scale}
                scaleY={layout.photo.scale}
                opacity={layout.photo.opacity}
                draggable={movePhoto && !calib.active}
                listening={movePhoto && !calib.active}
                onDragStart={pushPast}
                onDragEnd={(e) => live((l) => ({ ...l, photo: l.photo && { ...l.photo, x: e.target.x(), y: e.target.y() } }))}
                onTransformStart={pushPast}
                onTransformEnd={(e) => {
                  const n = e.target
                  const sc = Math.abs(n.scaleX())
                  live((l) => ({ ...l, photo: l.photo && { ...l.photo, x: n.x(), y: n.y(), scale: sc } }))
                }}
              />
            )}
            {gridLines}
            {showReach && (
              <Rect x={0} y={Math.max(0, layout.wall.h + (layout.wall.floor ?? 0) - 150)} width={layout.wall.w} height={Math.max(0, Math.min(layout.wall.h, layout.wall.h + (layout.wall.floor ?? 0) - 90)) - Math.max(0, layout.wall.h + (layout.wall.floor ?? 0) - 150)} fill="rgba(22,163,74,0.10)" listening={false} />
            )}
            {[...layout.items]
              .sort((a, b) => Number(a.depth > 2) - Number(b.depth > 2))
              .map((it) => {
                const r = bodyRect(it)
                const c = clearRect(it)
                const st = status[it.id] ?? 'ok'
                const isSel = it.id === selected
                const fs = Math.max(2.2, Math.min(5, Math.min(r.h / 2.2, r.w / Math.max(6, it.name.length * 0.55))))
                return (
                  <Group
                    key={it.id}
                    x={r.x}
                    y={r.y}
                    draggable={!movePhoto && !calib.active}
                    onClick={(e) => { if (!calib.active) { e.cancelBubble = true; setSelected(it.id) } }}
                    onTap={() => setSelected(it.id)}
                    onDragStart={() => { setSelected(it.id); pushPast() }}
                    onDragMove={(e) => {
                      const { w, h } = effSize(it)
                      const x = snap(e.target.x(), gridStep)
                      const y = snap(e.target.y(), gridStep)
                      e.target.position({ x, y })
                      live((l) => ({ ...l, items: l.items.map((i) => (i.id === it.id ? { ...i, x: x + w / 2, y: y + h / 2 } : i)) }))
                    }}
                  >
                    {(showClearance || isSel) && it.clearance > 0 && (
                      <Rect x={c.x - r.x} y={c.y - r.y} width={c.w} height={c.h} stroke={st === 'ok' ? '#94a3b8' : STATUS_STROKE[st]} dash={[4, 3]} strokeWidth={1} strokeScaleEnabled={false} fill={st === 'clearance' ? 'rgba(245,158,11,0.10)' : undefined} listening={false} />
                    )}
                    <Rect width={r.w} height={r.h} fill={it.color} opacity={it.depth <= 2 ? 0.55 : 0.88} stroke={isSel ? '#2563eb' : STATUS_STROKE[st]} strokeWidth={isSel || st !== 'ok' ? 2.5 : 1} strokeScaleEnabled={false} cornerRadius={0.8} />
                    <Text text={it.name} width={r.w} height={r.h} align="center" verticalAlign="middle" fontSize={fs} fill="#fff" padding={0.6} listening={false} />
                    {st === 'collide' && <Rect width={r.w} height={r.h} fill="rgba(239,68,68,0.28)" listening={false} />}
                  </Group>
                )
              })}
            <Transformer
              ref={trRef}
              rotateEnabled={false}
              keepRatio
              flipEnabled={false}
              enabledAnchors={['top-left', 'top-right', 'bottom-left', 'bottom-right']}
              anchorSize={10}
              anchorStrokeWidth={1}
              borderStroke="#2563eb"
              anchorStroke="#2563eb"
              boundBoxFunc={(o, n) => (n.width < 20 || n.height < 20 ? o : n)}
            />
            {calib.pts.map((p, i) => <Circle key={i} x={p.x} y={p.y} radius={4 / s} fill="#ef4444" listening={false} />)}
            {calib.pts.length === 2 && <Line points={[calib.pts[0].x, calib.pts[0].y, calib.pts[1].x, calib.pts[1].y]} stroke="#ef4444" strokeWidth={2} strokeScaleEnabled={false} listening={false} />}
            {/* wall dimension labels */}
            <Text x={0} y={-16 / s} width={layout.wall.w} align="center" text={`${layout.wall.w} cm`} fontSize={11 / s} fill="#475569" listening={false} />
            <Text x={layout.wall.w + 6 / s} y={layout.wall.h / 2} text={`${layout.wall.h} cm`} fontSize={11 / s} fill="#475569" rotation={90} listening={false} />
          </Layer>
        </Stage>
        <div className="hint">Drag to move · R rotate · Delete remove · ⌘/Ctrl+D duplicate · arrows nudge (Shift = 10 cm) · ⌘/Ctrl+Z undo</div>
      </main>

      <aside className="side right">
        <h2>Layout score</h2>
        <div className="scorecard">
          <div className="overall"><span className="big">{layout.items.some((i) => i.depth > 2) ? scores.overall : '–'}</span><span className="muted">/ 100 for “{MOODS[mood].label}”</span></div>
          <label>Mood
            <select value={mood} onChange={(e) => setMood(e.target.value as MoodKey)}>
              {(Object.keys(MOODS) as MoodKey[]).map((k) => <option key={k} value={k}>{MOODS[k].label}</option>)}
            </select>
          </label>
          <p className="muted small">{MOODS[mood].blurb}</p>
          <ScoreBar label="Clearance" value={scores.clearance} />
          <ScoreBar label="Ergonomics" value={scores.ergonomics} />
          <ScoreBar label="Aesthetics" value={scores.aesthetics} />
          {scores.tips.length > 0 && (
            <ul className="tips">{scores.tips.map((t, i) => <li key={i}>{t}</li>)}</ul>
          )}
        </div>
        <Suggestions layout={layout} mood={mood} current={scores.overall} onApply={(p: Placements) => commit((l) => applyPlacements(l, p))} />
        <h2>Selected</h2>
        {!sel ? (
          <p className="muted">Click an item to edit it. Wall panels (depth ≤ 2 cm) sit behind everything mounted on them; other items must not overlap each other.</p>
        ) : (
          <div className="props">
            <label>Name<input value={sel.name} onChange={(e) => patchItem(sel.id, { name: e.target.value })} /></label>
            <div className="row">
              <label>Width<NumField value={sel.w} min={1} onCommit={(n) => patchItem(sel.id, { w: n })} /></label>
              <label>Height<NumField value={sel.h} min={1} onCommit={(n) => patchItem(sel.id, { h: n })} /></label>
            </div>
            <div className="row">
              <label>Depth<NumField value={sel.depth} min={0} onCommit={(n) => patchItem(sel.id, { depth: n })} /></label>
              <label>Clearance<NumField value={sel.clearance} min={0} onCommit={(n) => patchItem(sel.id, { clearance: n })} /></label>
            </div>
            <div className="row">
              <label>X centre<NumField value={Math.round(sel.x * 10) / 10} onCommit={(n) => patchItem(sel.id, { x: n })} /></label>
              <label>Y centre<NumField value={Math.round(sel.y * 10) / 10} onCommit={(n) => patchItem(sel.id, { y: n })} /></label>
            </div>
            <div className="row">
              <label>Use
                <select value={sel.freq ?? 2} onChange={(e) => patchItem(sel.id, { freq: Number(e.target.value) as 0 | 1 | 2 | 3 })}>
                  <option value={3}>Every session</option><option value={2}>Sometimes</option><option value={1}>Rarely</option><option value={0}>Fixed (ignore)</option>
                </select>
              </label>
              <label className="check"><input type="checkbox" checked={!!sel.heavy} onChange={(e) => patchItem(sel.id, { heavy: e.target.checked })} />Heavy</label>
            </div>
            <label>Mounts
              <select value={sel.mount ?? 'free'} onChange={(e) => patchItem(sel.id, { mount: e.target.value as Mount })}>
                <option value="panel">On a wall panel</option><option value="floor">On the floor</option><option value="free">Anywhere</option>
              </select>
            </label>
            <label>Colour<input type="color" value={sel.color} onChange={(e) => patchItem(sel.id, { color: e.target.value })} /></label>
            <p className={`state ${status[sel.id]}`}>
              {status[sel.id] === 'ok' && 'No conflicts'}
              {status[sel.id] === 'clearance' && 'Clearance zone overlaps another item'}
              {status[sel.id] === 'collide' && 'Overlaps another item or leaves the wall'}
            </p>
            <div className="row">
              <button onClick={rotateSel}>Rotate 90°</button>
              <button onClick={dupSel}>Duplicate</button>
              <button className="danger" onClick={removeSel}>Delete</button>
            </div>
            <p className="muted">Height from floor to bottom edge: {Math.round((layout.wall.h + (layout.wall.floor ?? 0) - (sel.y + effSize(sel).h / 2)) * 10) / 10} cm</p>
          </div>
        )}
      </aside>
    </div>
  )
}
