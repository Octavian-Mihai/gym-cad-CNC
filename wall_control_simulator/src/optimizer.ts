import type { Item, Layout, Rot } from './types'
import { bodyRect, computeStatus, effSize } from './geometry'
import { MOODS, computeScores, type MoodKey, type Scores } from './scoring'

export interface Placement { x: number; y: number; rot: Rot }
export type Placements = Record<string, Placement>

export interface Suggestion {
  id: string
  name: string
  source: 'auto' | 'claude'
  place: Placements
  scores: Scores
  rationale: string
  moved: number
}

const isPanel = (i: Item) => i.depth <= 2
export const isMovable = (i: Item) => !isPanel(i) && (i.freq ?? 2) > 0

export function applyPlacements(layout: Layout, place: Placements): Layout {
  return { ...layout, items: layout.items.map((i) => (place[i.id] ? { ...i, ...place[i.id] } : i)) }
}

export function scoreLayout(layout: Layout, mood: MoodKey): Scores {
  return computeScores(layout, computeStatus(layout), MOODS[mood])
}

function rng(seed: number) {
  let a = seed >>> 0
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

const clamp = (v: number, lo: number, hi: number) => Math.max(lo, Math.min(hi, v))
const round1 = (v: number) => Math.round(v * 2) / 2

/** does item (as placed) sit fully inside a single panel? */
function onAPanel(it: Item, panels: Item[]) {
  const r = bodyRect(it)
  return panels.some((p) => {
    const b = bodyRect(p)
    return r.x >= b.x - 0.01 && r.y >= b.y - 0.01 && r.x + r.w <= b.x + b.w + 0.01 && r.y + r.h <= b.y + b.h + 0.01
  })
}

function propose(it: Item, layout: Layout, panels: Item[], r: () => number, local: boolean): Placement | null {
  const { wall } = layout
  let rot = it.rot
  const mount = it.mount ?? 'free'
  if (mount === 'free' && r() < 0.1) rot = ((rot + 90) % 360) as Rot
  const { w, h } = effSize({ ...it, rot })
  let x = it.x, y = it.y
  if (mount === 'floor') {
    y = wall.h - h / 2
    x = local ? it.x + (r() - 0.5) * 40 : w / 2 + r() * (wall.w - w)
  } else if (mount === 'panel' && panels.length) {
    if (local) { x = it.x + (r() - 0.5) * 30; y = it.y + (r() - 0.5) * 30 }
    else {
      const p = bodyRect(panels[Math.floor(r() * panels.length)])
      if (p.w < w || p.h < h) return null
      x = p.x + w / 2 + r() * (p.w - w)
      y = p.y + h / 2 + r() * (p.h - h)
    }
  } else if (local) { x = it.x + (r() - 0.5) * 50; y = it.y + (r() - 0.5) * 50 }
  else { x = w / 2 + r() * (wall.w - w); y = h / 2 + r() * (wall.h - h) }

  // often snap onto another item's centre line so things line up
  if (r() < 0.3) {
    const others = layout.items.filter((o) => o.id !== it.id && !isPanel(o))
    if (others.length) {
      const o = others[Math.floor(r() * others.length)]
      if (r() < 0.5) x = o.x; else if (mount !== 'floor') y = o.y
    }
  }
  x = round1(clamp(x, w / 2, wall.w - w / 2))
  y = round1(clamp(y, h / 2, wall.h - h / 2))
  if (mount === 'floor') y = round1(wall.h - h / 2)
  const cand = { ...it, x, y, rot }
  if (mount === 'panel' && panels.length && !onAPanel(cand, panels)) return null
  return { x, y, rot }
}

function cost(layout: Layout, mood: MoodKey) {
  const st = computeStatus(layout)
  const sc = computeScores(layout, st, MOODS[mood])
  const bad = Object.values(st).filter((v) => v === 'collide').length
  return { total: sc.overall - bad * 12, scores: sc }
}

function runOnce(layout: Layout, mood: MoodKey, seed: number, randomStart: boolean): Placements {
  const r = rng(seed)
  const panels = layout.items.filter(isPanel)
  const movable = layout.items.filter(isMovable)
  let cur: Layout = layout
  if (randomStart) {
    const place: Placements = {}
    for (const it of movable) {
      for (let t = 0; t < 25; t++) {
        const p = propose(it, cur, panels, r, false)
        if (p) { place[it.id] = p; break }
      }
    }
    cur = applyPlacements(layout, place)
  }
  let curCost = cost(cur, mood).total
  let best = cur, bestCost = curCost
  const iters = 2200
  for (let k = 0; k < iters; k++) {
    const T = 4 * (1 - k / iters) + 0.05
    const it = movable[Math.floor(r() * movable.length)]
    if (!it) break
    const live = cur.items.find((i) => i.id === it.id)!
    const p = propose(live, cur, panels, r, r() < 0.6)
    if (!p) continue
    const next = applyPlacements(cur, { [it.id]: p })
    const c = cost(next, mood).total
    if (c >= curCost || r() < Math.exp((c - curCost) / T)) {
      cur = next; curCost = c
      if (c > bestCost) { best = next; bestCost = c }
    }
  }
  const out: Placements = {}
  for (const i of best.items) if (isMovable(i)) out[i.id] = { x: i.x, y: i.y, rot: i.rot }
  return out
}

function describe(base: Layout, place: Placements, s: Scores, baseS: Scores) {
  const moved = Object.entries(place).filter(([id, p]) => {
    const o = base.items.find((i) => i.id === id)!
    return Math.hypot(o.x - p.x, o.y - p.y) > 3 || o.rot !== p.rot
  }).length
  const bits: string[] = []
  const d = (a: number | null, b: number | null) => (a !== null && b !== null ? a - b : 0)
  const gains: [string, number][] = [['clearance', d(s.clearance, baseS.clearance)], ['ergonomics', d(s.ergonomics, baseS.ergonomics)], ['looks', d(s.aesthetics, baseS.aesthetics)]]
  gains.sort((a, b) => b[1] - a[1])
  if (gains[0][1] > 0) bits.push(`biggest gain: ${gains[0][0]} (+${gains[0][1]})`)
  bits.push(`${moved} item${moved === 1 ? '' : 's'} moved`)
  return { moved, text: bits.join(' · ') }
}

export function generateSuggestions(layout: Layout, mood: MoodKey, count = 4, seedBase = Date.now()): Suggestion[] {
  const movable = layout.items.filter(isMovable)
  if (!movable.length) return []
  const baseS = scoreLayout(layout, mood)
  const raw: { place: Placements; s: Scores; total: number }[] = []
  for (let k = 0; k < count + 3; k++) {
    const place = runOnce(layout, mood, seedBase + k * 7919, k > 0)
    const l = applyPlacements(layout, place)
    const c = cost(l, mood)
    raw.push({ place, s: c.scores, total: c.total })
  }
  raw.sort((a, b) => b.total - a.total)
  const picked: typeof raw = []
  for (const c of raw) {
    const same = picked.some((p) => Object.keys(c.place).every((id) => Math.hypot(c.place[id].x - p.place[id].x, c.place[id].y - p.place[id].y) < 10 && c.place[id].rot === p.place[id].rot))
    if (!same) picked.push(c)
    if (picked.length >= count) break
  }
  return picked.map((c, i) => {
    const d = describe(layout, c.place, c.s, baseS)
    return { id: `auto${seedBase}-${i}`, name: `Auto option ${i + 1}`, source: 'auto' as const, place: c.place, scores: c.s, rationale: d.text, moved: d.moved }
  })
}

// ------- Claude hand-off ---------------------------------------------------

export function buildClaudePrompt(layout: Layout, mood: MoodKey): string {
  const m = MOODS[mood]
  const items = layout.items.map((i) => ({
    id: i.id, name: i.name, w: i.w, h: i.h, depth: i.depth, clearance: i.clearance,
    use: i.freq ?? 2, heavy: !!i.heavy, mount: i.mount ?? 'free',
    fixed: !isMovable(i), x: Math.round(i.x * 10) / 10, y: Math.round(i.y * 10) / 10, rot: i.rot,
  }))
  return `I'm redesigning the layout of my home-gym wall (Wall Control panels + attachments). Please suggest 3 to 5 better layouts.

Mood / goal: ${m.label} — ${m.blurb}
Wall: ${layout.wall.w} cm wide × ${layout.wall.h} cm tall. Coordinates are in cm, origin top-left, y increases DOWNWARD. x,y is the CENTRE of each item. The bottom edge of the wall is ${layout.wall.floor ?? 0} cm above the floor.

Rules:
- Items with "fixed": true must not move (panels, door, mirror, pull-up bar).
- mount "panel" = must sit fully inside a fixed panel; "floor" = bottom edge at the bottom of the wall (y = ${layout.wall.h} - h/2); "free" = anywhere on the wall.
- Items must not overlap each other, and each item's "clearance" (cm of free space around it) must not overlap other items.
- rot is 0 or 90; at 90 the width and height swap.
- Ergonomics: heavy items best 20–70 cm above the floor (height above floor = ${layout.wall.h} + ${layout.wall.floor ?? 0} - y). Use 3 ("every session") best at 90–150 cm, use 2 at 70–170 cm, use 1 anywhere 40–190 cm.
- Looks: line up edges or centre lines, balance visual weight left/right, and keep coverage reasonable for the mood.

Current layout:
${JSON.stringify(items, null, 1)}

Reply with ONLY JSON in this shape (include every movable item in each alternative, keep ids unchanged) plus a one-line rationale each:
{"alternatives":[{"name":"short name","rationale":"why it is better","items":[{"id":"...","x":0,"y":0,"rot":0}]}]}

(If I attached a photo of the wall, use it for anything the numbers miss.)`
}

export function parseClaudeReply(text: string, layout: Layout, mood: MoodKey): Suggestion[] {
  const cleaned = text.replace(/```(?:json)?/gi, '').trim()
  const start = cleaned.search(/[\[{]/)
  if (start < 0) throw new Error('No JSON found')
  const parsed = JSON.parse(cleaned.slice(start, Math.max(cleaned.lastIndexOf('}'), cleaned.lastIndexOf(']')) + 1))
  const alts: any[] = Array.isArray(parsed) ? parsed : parsed.alternatives
  if (!Array.isArray(alts) || !alts.length) throw new Error('No alternatives in reply')
  const baseS = scoreLayout(layout, mood)
  const ids = new Set(layout.items.filter(isMovable).map((i) => i.id))
  return alts.map((a, idx) => {
    const place: Placements = {}
    for (const it of a.items ?? []) {
      if (!ids.has(it.id)) continue
      const x = Number(it.x), y = Number(it.y)
      if (!Number.isFinite(x) || !Number.isFinite(y)) continue
      const rot = ([0, 90, 180, 270].includes(Number(it.rot)) ? Number(it.rot) : layout.items.find((i) => i.id === it.id)!.rot) as Rot
      place[it.id] = { x, y, rot }
    }
    if (!Object.keys(place).length) throw new Error(`Alternative ${idx + 1} has no usable items`)
    const l = applyPlacements(layout, place)
    const s = scoreLayout(l, mood)
    const d = describe(layout, place, s, baseS)
    return { id: `claude${Date.now()}-${idx}`, name: String(a.name ?? `Claude option ${idx + 1}`), source: 'claude' as const, place, scores: s, rationale: String(a.rationale ?? d.text), moved: d.moved }
  })
}
