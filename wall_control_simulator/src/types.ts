export type Rot = 0 | 90 | 180 | 270
export type Mount = 'panel' | 'floor' | 'free'

export interface Item {
  id: string
  name: string
  /** footprint on the wall, front view, cm (before rotation) */
  w: number
  h: number
  /** how far it sticks out from the wall, cm */
  depth: number
  /** free space required around the item, cm */
  clearance: number
  color: string
  /** how often you reach for it: 0 = fixed/ignore, 1 = rarely, 2 = sometimes, 3 = every session */
  freq?: 0 | 1 | 2 | 3
  /** heavy things should live low */
  heavy?: boolean
  /** panel = must sit on a Wall Control panel, floor = stands on the floor, free = anywhere on the wall */
  mount?: Mount
  rot: Rot
  /** centre of the item on the wall, cm, origin top-left */
  x: number
  y: number
}

export interface Photo {
  src: string
  /** top-left of the photo on the wall, cm */
  x: number
  y: number
  /** cm per image pixel */
  scale: number
  opacity: number
}

export interface Layout {
  /** floor = height (cm) of the wall's bottom edge above the floor; default 0 */
  wall: { w: number; h: number; floor?: number }
  items: Item[]
  photo: Photo | null
}

export type ItemStatus = 'ok' | 'clearance' | 'collide'

export interface Preset {
  name: string
  w: number
  h: number
  depth: number
  clearance: number
  color: string
  group: string
  freq: 0 | 1 | 2 | 3
  heavy?: boolean
  mount?: Mount
}
