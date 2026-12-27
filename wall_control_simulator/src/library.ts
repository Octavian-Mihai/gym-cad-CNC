import type { Preset } from './types'

// All sizes in cm, front view. Edit freely to match your own gear.
export const PRESETS: Preset[] = [
  { group: 'Wall Control', name: 'Panel 81 x 81 (32")', w: 81.3, h: 81.3, depth: 1.5, clearance: 0, color: '#4b5563' , freq: 0 },
  { group: 'Wall Control', name: 'Panel 81 x 40 (16")', w: 81.3, h: 40.6, depth: 1.5, clearance: 0, color: '#4b5563' , freq: 0 },
  { group: 'Wall Control', name: 'Panel 81 x 20 (8")', w: 81.3, h: 20.3, depth: 1.5, clearance: 0, color: '#4b5563' , freq: 0 },
  { group: 'Attachments', name: 'Handle / cable hooks', w: 40, h: 20, depth: 8, clearance: 3, color: '#2563eb' , freq: 3 , mount: 'panel' },
  { group: 'Attachments', name: 'Band hooks', w: 30, h: 25, depth: 8, clearance: 3, color: '#0d9488' , freq: 2 , mount: 'panel' },
  { group: 'Attachments', name: 'Gym attachment shelf', w: 40, h: 20, depth: 20, clearance: 5, color: '#7c3aed' , freq: 2 , mount: 'panel' },
  { group: 'Attachments', name: 'Bar holder (single)', w: 20, h: 12, depth: 12, clearance: 3, color: '#db2777' , freq: 2 , mount: 'panel' },
  { group: 'Storage', name: 'Barbell hooks (pair)', w: 120, h: 12, depth: 15, clearance: 6, color: '#dc2626' , freq: 2 },
  { group: 'Storage', name: 'Plate tree', w: 40, h: 70, depth: 40, clearance: 10, color: '#ea580c' , freq: 3, heavy: true , mount: 'floor' },
  { group: 'Storage', name: 'Dumbbell rack', w: 120, h: 60, depth: 40, clearance: 15, color: '#ca8a04' , freq: 3, heavy: true , mount: 'floor' },
  { group: 'Storage', name: 'Kettlebell shelf', w: 90, h: 25, depth: 35, clearance: 10, color: '#65a30d' , freq: 2, heavy: true },
  { group: 'Storage', name: 'Storage shelf', w: 80, h: 30, depth: 30, clearance: 5, color: '#0891b2' , freq: 1 },
  { group: 'Room', name: 'Pull-up bar', w: 100, h: 8, depth: 30, clearance: 25, color: '#9333ea' , freq: 0 },
  { group: 'Room', name: 'Mirror', w: 60, h: 120, depth: 3, clearance: 0, color: '#94a3b8' , freq: 0 },
  { group: 'Room', name: 'Door', w: 90, h: 210, depth: 5, clearance: 20, color: '#78716c' , freq: 0 },
  { group: 'Room', name: 'Custom item', w: 30, h: 30, depth: 10, clearance: 5, color: '#475569' , freq: 2 },
]
