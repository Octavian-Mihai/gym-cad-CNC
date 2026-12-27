import type { Item, ItemStatus, Layout } from './types'

export interface Rect { x: number; y: number; w: number; h: number }

export const effSize = (i: Item) => (i.rot === 90 || i.rot === 270 ? { w: i.h, h: i.w } : { w: i.w, h: i.h })

export function bodyRect(i: Item): Rect {
  const { w, h } = effSize(i)
  return { x: i.x - w / 2, y: i.y - h / 2, w, h }
}

export function clearRect(i: Item): Rect {
  const r = bodyRect(i)
  const c = i.clearance
  return { x: r.x - c, y: r.y - c, w: r.w + 2 * c, h: r.h + 2 * c }
}

export const overlap = (a: Rect, b: Rect) =>
  a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y

const isBackdrop = (i: Item) => i.depth <= 2 // wall panels, mirrors etc. sit behind things

/** Panels may be overlapped by anything mounted on them; they only conflict with other panels. */
export function computeStatus(layout: Layout): Record<string, ItemStatus> {
  const out: Record<string, ItemStatus> = {}
  const { items, wall } = layout
  for (const a of items) {
    let s: ItemStatus = 'ok'
    const ra = bodyRect(a)
    if (ra.x < -0.01 || ra.y < -0.01 || ra.x + ra.w > wall.w + 0.01 || ra.y + ra.h > wall.h + 0.01) s = 'collide'
    for (const b of items) {
      if (a.id === b.id) continue
      const aBack = isBackdrop(a)
      const bBack = isBackdrop(b)
      if (aBack !== bBack) continue // item mounted on a panel: no conflict
      if (overlap(ra, bodyRect(b))) { s = 'collide'; break }
      if (!aBack && overlap(clearRect(a), bodyRect(b)) && s !== 'collide') s = 'clearance'
    }
    out[a.id] = s
  }
  return out
}

export const snap = (v: number, step: number) => (step > 0 ? Math.round(v / step) * step : v)
