import type { Item, ItemStatus, Layout } from './types'
import { bodyRect } from './geometry'

export type MoodKey = 'balanced' | 'functional' | 'minimal' | 'showpiece' | 'safe'

export interface Mood {
  label: string
  blurb: string
  /** weights for clearance / ergonomics / aesthetics */
  w: { clr: number; erg: number; aes: number }
  /** target fraction of wall covered by gear */
  coverage: [number, number]
  /** weights inside aesthetics: alignment / balance / whitespace */
  aes: { align: number; balance: number; space: number }
}

export const MOODS: Record<MoodKey, Mood> = {
  balanced:   { label: 'Balanced',   blurb: 'A bit of everything.',                         w: { clr: 1, erg: 1, aes: 1 },     coverage: [0.12, 0.40], aes: { align: 0.4, balance: 0.4, space: 0.2 } },
  functional: { label: 'Functional', blurb: 'Gear you use most sits where it is easiest to reach.', w: { clr: 1, erg: 2.5, aes: 0.4 }, coverage: [0.2, 0.55],  aes: { align: 0.4, balance: 0.2, space: 0.4 } },
  minimal:    { label: 'Minimal',    blurb: 'Clean, lots of open wall, aligned edges.',     w: { clr: 1, erg: 1, aes: 2 },     coverage: [0.05, 0.22], aes: { align: 0.5, balance: 0.2, space: 0.3 } },
  showpiece:  { label: 'Showpiece',  blurb: 'Symmetrical and photogenic.',                  w: { clr: 0.8, erg: 0.6, aes: 2.5 }, coverage: [0.15, 0.45], aes: { align: 0.35, balance: 0.5, space: 0.15 } },
  safe:       { label: 'Safety first', blurb: 'Generous clearance around everything.',       w: { clr: 3, erg: 1.2, aes: 0.5 }, coverage: [0.08, 0.35], aes: { align: 0.3, balance: 0.3, space: 0.4 } },
}

export interface Scores {
  clearance: number | null
  ergonomics: number | null
  aesthetics: number | null
  overall: number
  coverage: number
  tips: string[]
}

const clamp01 = (v: number) => Math.max(0, Math.min(1, v))
const isFixture = (i: Item) => i.depth <= 2 // wall panels
const freqOf = (i: Item) => i.freq ?? 2

/** 1 inside [lo,hi], falling linearly to 0 at `falloff` cm outside. */
const band = (v: number, lo: number, hi: number, falloff: number) =>
  v < lo ? clamp01(1 - (lo - v) / falloff) : v > hi ? clamp01(1 - (v - hi) / falloff) : 1

/** Ideal height band (cm from floor to item centre) for an item. */
export function idealBand(i: Item): [number, number] {
  if (i.heavy) return [20, 70]
  const f = freqOf(i)
  if (f >= 3) return [90, 150]
  if (f === 2) return [70, 170]
  return [40, 190]
}

export function computeScores(layout: Layout, status: Record<string, ItemStatus>, mood: Mood): Scores {
  const { wall } = layout
  const things = layout.items.filter((i) => !isFixture(i))
  const tips: string[] = []

  // ---- clearance ----
  let clearance: number | null = null
  if (things.length) {
    let sum = 0
    for (const i of things) {
      const st = status[i.id]
      sum += st === 'ok' ? 1 : st === 'clearance' ? 0.5 : 0
      if (st === 'collide') tips.push(`${i.name} overlaps something or leaves the wall.`)
      else if (st === 'clearance') tips.push(`${i.name} has less than ${i.clearance} cm of free space around it.`)
    }
    clearance = Math.round((sum / things.length) * 100)
  }

  // ---- ergonomics ----
  let ergonomics: number | null = null
  const used = things.filter((i) => freqOf(i) > 0)
  if (used.length) {
    let num = 0, den = 0
    for (const i of used) {
      const h = wall.h - i.y + (wall.floor ?? 0)
      const [lo, hi] = idealBand(i)
      const sc = band(h, lo, hi, i.heavy ? 80 : 60)
      const wgt = i.heavy ? 3 : freqOf(i)
      num += sc * wgt
      den += wgt
      if (sc < 0.7) {
        const target = h < lo ? `up to about ${lo}–${hi} cm` : `down to about ${lo}–${hi} cm`
        tips.push(`${i.name} is ${Math.round(h)} cm off the floor — ${i.heavy ? 'heavy gear is easier low' : 'you reach for it often'}; try moving it ${target}.`)
      }
    }
    ergonomics = Math.round((num / den) * 100)
  }

  // ---- aesthetics ----
  const rects = things.map(bodyRect)
  const wallArea = wall.w * wall.h
  const coverage = rects.reduce((a, r) => a + r.w * r.h, 0) / wallArea
  let aesthetics: number | null = null
  if (things.length) {
    // alignment: share of items that line up with another on any edge/centre line
    let aligned = 1
    if (things.length > 1) {
      let hits = 0
      rects.forEach((a, ai) => {
        const ok = rects.some((b, bi) => {
          if (ai === bi) return false
          const t = 1.5
          const lines = (r: typeof a) => ({ x: [r.x, r.x + r.w / 2, r.x + r.w], y: [r.y, r.y + r.h / 2, r.y + r.h] })
          const la = lines(a), lb = lines(b)
          return la.x.some((v) => lb.x.some((u) => Math.abs(v - u) <= t)) || la.y.some((v) => lb.y.some((u) => Math.abs(v - u) <= t))
        })
        if (ok) hits++
      })
      aligned = hits / things.length
      if (aligned < 0.6) tips.push('Few items line up with each other — aligning edges or centre lines makes the wall look intentional.')
    }
    // balance: visual weight centre vs wall centre
    let area = 0, cx = 0
    rects.forEach((r) => { const a = r.w * r.h; area += a; cx += (r.x + r.w / 2) * a })
    const com = cx / area
    const balance = clamp01(1 - Math.abs(com - wall.w / 2) / (wall.w / 2) * 1.5)
    if (balance < 0.7) tips.push(`Visual weight leans ${com < wall.w / 2 ? 'left' : 'right'} — shift something to the other side.`)
    // whitespace
    const [clo, chi] = mood.coverage
    const space = band(coverage, clo, chi, 0.25)
    if (coverage > chi) tips.push(`Wall is ${Math.round(coverage * 100)}% covered — a bit crowded for this mood.`)
    else if (coverage < clo) tips.push(`Wall is only ${Math.round(coverage * 100)}% covered — plenty of room for more.`)
    const a = mood.aes
    aesthetics = Math.round(((aligned * a.align + balance * a.balance + space * a.space) / (a.align + a.balance + a.space)) * 100)
  }

  // ---- overall ----
  const parts: [number | null, number][] = [[clearance, mood.w.clr], [ergonomics, mood.w.erg], [aesthetics, mood.w.aes]]
  const av = parts.filter(([v]) => v !== null) as [number, number][]
  const overall = av.length ? Math.round(av.reduce((a, [v, w]) => a + v * w, 0) / av.reduce((a, [, w]) => a + w, 0)) : 0

  return { clearance, ergonomics, aesthetics, overall, coverage, tips: tips.slice(0, 6) }
}
