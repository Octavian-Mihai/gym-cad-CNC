"""
Interactive 3D guide: multifly_guide.html (one self-contained file, the real CAD meshes embedded).

  Assemble     step-by-step build, each step's parts fly into place
  Use it       tilt, left / right arm, reps: the cartridge, block D and the trolley move as the cables dictate
  Move/adjust  change the tilt (lock pin), move the carriage up / down the rack (hitch pins), when to pull the release cord

Run:  .venv/bin/python scripts/build_web_guide.py      (needs internet in the browser: three.js loads from a CDN)
"""
import base64
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_multifly as bm
import build_retractor as rt
import build_cable_system as cs

TOL, ANG = 0.9, 0.45


def hexcol(c):
    return "#%02x%02x%02x" % tuple(int(max(0, min(1, v)) * 255) for v in c)


def tess(wp, origin):
    V, I = [], []
    ox, oy, oz = origin
    for solid in wp.vals():
        vs, tris = solid.tessellate(TOL, ANG)
        off = len(V)
        V += [(v.x - ox, v.y - oy, v.z - oz) for v in vs]
        I += [(a + off, b + off, c + off) for a, b, c in tris]
    return np.array(V, np.float32), np.array(I, np.uint32)


def b64(a):
    return base64.b64encode(a.tobytes()).decode()


def centre(wp):
    c = wp.val().Center()
    return np.array([c.x, c.y, c.z])


# ----------------------------------------------------------------------------- groups, pivots, steps
P0, u0, n0, y0 = bm.body_frame(0.0)
HUB = {s: bm.to_world(P0, u0, n0, y0, bm.U_HUB, s * bm.Y_HUB, 0.0) for s in (1, -1)}
ZC0 = float(rt.pose(0.0)[0][2])
BAR_PIV0 = np.array([0.0, 0.0, ZC0])


def mf_group(n):
    if n.startswith("drum_"):                       # the drum turns by the drum angle ...
        return "drumR" if ("_R_" in n or n.endswith("_R")) else "drumL"
    if n.startswith(("arm_", "handle_", "pin_")):    # ... the arm by drum angle + index offset (A and B differ)
        return "armR" if ("_R_" in n or n.endswith("_R")) else "armL"
    if n.startswith(("carriage", "pivot_rod", "outboard", "pp_", "keeper", "pivot_tube_body", "hitch_pin", "staple")):
        return "fixed"
    if n.startswith(("body", "hub_", "stop_", "guide_", "lock_pin", "sheave", "spine")):
        return "body"
    raise ValueError(n)


def side(c):
    return 1.0 if c[1] >= 0 else -1.0


def mf_step(n, c):
    """(step, explode offset in world mm at tilt 0)"""
    if n.startswith("carriage"):
        return 1, (0, side(c) * 260, 0)
    if n.startswith(("hitch_pin", "staple")):
        return 1, (0, -320, 0)
    if n.startswith(("body_back", "body_ear")):
        return 2, (0, 0, 320)
    if n.startswith(("hub_axle", "hub_spacer", "hub_bolt", "stop_", "guide_")):
        return 3, (0, 0, -300)
    if n.startswith("drum_"):
        return 4, (0, 0, -380)
    if n.startswith(("arm_", "handle_", "pin_", "hub_washer", "hub_nut")):
        return 5, (0, 0, -460)
    if n.startswith(("sheave", "spine")):
        return 5, (0, 0, -560)
    if n.startswith("pivot_rod"):
        return 6, (0, 650, 0)
    if n.startswith("pivot_tube_body"):
        return 6, (0, 320, 0)
    if n.startswith("lock_pin"):
        return 6, (0, -300, 0)
    if n.startswith(("pp_", "outboard_tube")):
        return 7, (0, side(c) * 320, 0)
    if n.startswith("keeper_rod"):
        return 8, (0, 650, 0)
    if n.startswith(("keeper", "outboard")):
        return 8, (0, side(c) * 320, 0)
    raise ValueError(n)


def rack_group(n):
    if n.startswith(("block_D", "link_D")):
        return "blockD"
    if n.startswith(("trolley_", "roller", "axle", "eye_bolt", "horn", "plate_")):
        return "trolley"
    return "rack"


def rack_step(n):
    if n.startswith(("upright", "pullup_bar")):
        return 0, (0, 0, 0)
    if n.startswith(("bracket", "hang_tube")):
        return 11, (0, 0, 420)
    if n.startswith(("block_", "link_D")):
        return 11, (0, 0, 300)
    if n.startswith("plate_"):
        return 12, (650, 0, 0)
    return 12, (450, 0, 0)


def export():
    parts = []

    def add(name, wp, col, group, origin, step, ex, mode=""):
        V, I = tess(wp, origin)
        if len(V) == 0:
            return
        idx16 = len(V) < 65535
        parts.append(dict(n=name, g=group, c=hexcol(col), s=step, e=[float(v) for v in ex], p=b64(V),
                          i=b64(I.astype(np.uint16 if idx16 else np.uint32)), i16=idx16, m=mode))

    origins = {"fixed": (0, 0, 0), "body": P0, "armR": HUB[1], "armL": HUB[-1], "drumR": HUB[1], "drumL": HUB[-1]}
    for name, wp, col in bm.build_assembly(0.0, bm.PSI_OUT, bm.PSI_OUT, cables=False, mode="A"):
        g = mf_group(name)
        st, ex = mf_step(name, centre(wp))
        add(name, wp, col, g, origins[g], st, ex, "A" if name.startswith("stop_") else "")
    for name, wp, col in bm.build_assembly(0.0, bm.PSI_OUT, bm.PSI_OUT, cables=False, mode="B"):
        if name.startswith("stop_"):                 # the pop-pins in their hole-B position (shown when B is picked)
            st, ex = mf_step(name, centre(wp))
            add(name, wp, col, "body", P0, st, ex, "B")
    for name, wp, col in rt.solids(0.0):
        if name == "ret_balance_bar_unused":
            add(name, wp, col, "bar", BAR_PIV0, 10, (380, 0, 0))
        else:
            add(name, wp, col, "cart", (0, 0, 0), 9, (420, 0, 0))
    for name, wp, col in cs.scene(0.0, bm.PSI_OUT, check=True):
        if name.startswith(("mf_", "ret_", "tackle", "fall", "trolley_line", "strap")):
            continue
        st, ex = rack_step(name)
        add(name, wp, col, rack_group(name), (0, 0, 0), st, ex)
    return parts


def constants():
    # sign of each arm's rotation about n0 (numerical, so no frame bookkeeping can go wrong)
    k = {}
    for s, tag in ((1, "R"), (-1, "L")):
        a0 = {n: centre(w) for n, w, c in bm.build_assembly(0, bm.PSI_OUT, bm.PSI_OUT, cables=False)}[f"arm_receiver_{tag}"]
        pr, pl = (bm.PSI_OUT - 20, bm.PSI_OUT) if s == 1 else (bm.PSI_OUT, bm.PSI_OUT - 20)
        a1 = {n: centre(w) for n, w, c in bm.build_assembly(0, pr, pl, cables=False)}[f"arm_receiver_{tag}"]
        k[tag] = float(np.sign(np.dot(np.cross(a0 - HUB[s], a1 - HUB[s]), n0)) * -1)   # psi went DOWN by 20
    # check the body rotation used in the page: about world Y through P0 by -theta
    th = math.radians(45)
    q0 = bm.to_world(P0, u0, n0, y0, 200, 50, 30)
    P, u, n, y = bm.body_frame(45)
    q1 = bm.to_world(P, u, n, y, 200, 50, 30)
    dx, dz = q0[0] - P0[0], q0[2] - P0[2]
    c, s_ = math.cos(-th), math.sin(-th)
    assert np.allclose(q1, [P0[0] + dx * c + dz * s_, q0[1], P0[2] - dx * s_ + dz * c], atol=1e-6)
    # drum -> guide roller -> turning sheave -> down the spine, in the body plane (u, y) of the s = +1 side, for every
    # 2 deg of drum angle over both working ranges; the page mirrors y for the left side and maps it to world
    paths = {}
    for psi in range(int(bm.PSI_IN), int(bm.PSI_B1) + 1, 2):
        paths[str(psi)] = [[round(float(q[0]), 1), round(float(q[1]), 1)] for q in bm.drum_path_2d(float(psi))]
    eta = cs.ETA_SHEAVE ** cs.SHEAVES
    base = bm.RD / 2 / bm.HAND_R
    m_tr = cs.trolley_mass()
    m_c = rt.cartridge_mass()
    low, top, stored = cs.pivot_range()
    zU = cs.UPRIGHT_H + cs.HANG_Z - cs.BLOCK_DROP
    hole0 = cs.UPRIGHT_H - cs.TOP_PIN
    k_lo = math.ceil((hole0 - (top - bm.Z_P)) / cs.PIN_PITCH)
    k_hi = math.floor((hole0 - (650.0 - bm.Z_P)) / cs.PIN_PITCH)       # keep the pivot >= 0.65 m in the guide
    k_def = int(round((hole0 - cs.DZ) / cs.PIN_PITCH))
    return dict(
        XP=bm.X_P, ZP=bm.Z_P, RPP=bm.R_PP, RD=bm.RD, HBAR=bm.H_BAR, PSI_OUT=bm.PSI_OUT, PSI_IN=bm.PSI_IN,
        MODES={k: list(v) for k, v in bm.MODES.items()}, ZPSI=bm.Z_PSI, REST=bm.REST, ROM=bm.ROM,
        OFF={"A": bm.ARM_OFF, "B": -45.0}, ARM_OFF=bm.ARM_OFF, PATHS=paths, PSI_LO=bm.PSI_IN, CABLEN=bm.CABLE_N,
        U0=list(map(float, u0)), Y0=list(map(float, y0)),
        BAR_X=bm.BAR_X, YLEG=bm.Y_LEG, REQ=bm.R_EQ, XSTRAP=rt.X_STRAP, ZR=rt.ZR, ZC0=ZC0, LOCKS=bm.LOCK_ANGLES,
        P0=list(map(float, P0)), HUB={"R": list(map(float, HUB[1])), "L": list(map(float, HUB[-1]))},
        N0=list(map(float, n0)), KARM=k, N=cs.N, DX=cs.D_X, RB=cs.R_BLOCK, UH=cs.UPRIGHT_H,
        CC=cs.RACK_CC, ZU=zU, ZD0=zU - cs.D_BELOW_U, ZTR=cs.Z_TR, EYE=list(cs.CABLE_EYE), HOLE0=hole0,
        PITCH=cs.PIN_PITCH, UP=bm.UP, DZ_DEF=cs.DZ, K_LO=k_lo, K_HI=k_hi, K_DEF=k_def,
        UP_RATIO=cs.N * base / eta, DOWN_RATIO=cs.N * base * eta, M_NET=m_tr - (m_c + cs.M_BLOCK_D) / cs.N,
        M_TR=m_tr, M_CART=m_c, STORED=stored, STRAP_MIN=cs.STRAP_MIN, PIV_LO=low, PIV_HI=top,
        HANDLE=bm.HAND_R)


HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Multifly rack attachment v1.6 - build, use, adjust</title>
<style>
  :root { --bg:#f4f5f7; --panel:#ffffff; --ink:#1d2430; --mute:#5d6878; --line:#dde1e7; --acc:#c2551f; --acc2:#2a4d9b; }
  * { box-sizing: border-box; }
  html, body { margin:0; height:100%; font-family: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; color:var(--ink); background:var(--bg); }
  #app { display:grid; grid-template-columns: 400px 1fr; height:100vh; }
  #side { background:var(--panel); border-right:1px solid var(--line); display:flex; flex-direction:column; min-height:0; }
  header { padding:16px 18px 10px; border-bottom:1px solid var(--line); }
  header h1 { font-size:17px; margin:0 0 4px; }
  header p { margin:0; font-size:12.5px; color:var(--mute); }
  nav { display:flex; border-bottom:1px solid var(--line); }
  nav button { flex:1; padding:11px 6px; border:0; background:none; font-size:13.5px; font-weight:600; color:var(--mute); cursor:pointer; border-bottom:3px solid transparent; }
  nav button.on { color:var(--ink); border-bottom-color:var(--acc); }
  .tab { display:none; padding:14px 18px 22px; overflow-y:auto; min-height:0; flex:1; }
  .tab.on { display:block; }
  h2 { font-size:15px; margin:14px 0 6px; }
  h2:first-child { margin-top:2px; }
  p, li { font-size:13.5px; line-height:1.5; }
  ul, ol { padding-left:20px; margin:6px 0; }
  .row { display:flex; align-items:center; gap:8px; margin:8px 0; }
  .row label { width:92px; font-size:13px; color:var(--mute); }
  .row input[type=range] { flex:1; }
  .row output { width:58px; text-align:right; font-variant-numeric: tabular-nums; font-size:13px; }
  .btns { display:flex; flex-wrap:wrap; gap:6px; margin:8px 0; }
  button.b { padding:7px 11px; border:1px solid var(--line); border-radius:7px; background:#fafbfc; font-size:13px; cursor:pointer; color:var(--ink); }
  button.b:hover { border-color:#b9c0ca; }
  button.b.pri { background:var(--acc); border-color:var(--acc); color:#fff; }
  button.b:disabled { opacity:.45; cursor:default; }
  .step { border:1px solid var(--line); border-radius:9px; padding:10px 12px; margin:10px 0; background:#fbfbfc; }
  .step .k { font-size:12px; color:var(--acc); font-weight:700; letter-spacing:.02em; text-transform:uppercase; }
  .step h3 { margin:2px 0 6px; font-size:15px; }
  .stats { display:grid; grid-template-columns: 1fr 1fr; gap:6px; margin:10px 0; }
  .stat { border:1px solid var(--line); border-radius:8px; padding:7px 9px; background:#fbfbfc; }
  .stat b { display:block; font-size:16px; font-variant-numeric: tabular-nums; }
  .stat span { font-size:11.5px; color:var(--mute); }
  .note { font-size:12.5px; color:var(--mute); }
  .flag { border-radius:8px; padding:8px 10px; font-size:13px; margin:8px 0; background:#eef3fb; border:1px solid #cfdbf1; color:#20365f; }
  .flag.warn { background:#fdf1ea; border-color:#f1cdb8; color:#7a3412; }
  #view { position:relative; min-width:0; }
  #c { width:100%; height:100%; display:block; }
  #cams { position:absolute; top:12px; left:12px; display:flex; gap:6px; flex-wrap:wrap; }
  #cams button { padding:6px 10px; border-radius:7px; border:1px solid rgba(0,0,0,.12); background:rgba(255,255,255,.92); font-size:12.5px; cursor:pointer; }
  #banner { position:absolute; left:50%; bottom:16px; transform:translateX(-50%); padding:9px 14px; border-radius:9px; background:rgba(29,36,48,.9); color:#fff; font-size:14px; display:none; max-width:80%; text-align:center; }
  #legend { position:absolute; right:12px; top:12px; background:rgba(255,255,255,.92); border:1px solid rgba(0,0,0,.1); border-radius:8px; padding:8px 10px; font-size:12px; line-height:1.6; }
  #legend i { display:inline-block; width:18px; height:4px; border-radius:2px; vertical-align:middle; margin-right:6px; }
  #loading { position:absolute; inset:0; display:flex; align-items:center; justify-content:center; font-size:15px; color:var(--mute); }
  @media (max-width: 900px) { #app { grid-template-columns: 1fr; grid-template-rows: 55vh 45vh; } #view { order:-1; } }
</style>
</head>
<body>
<div id="app">
  <aside id="side">
    <header>
      <h1>Multifly-style rack attachment &middot; v1.6</h1>
      <p>Interactive guide built from the real CAD. Drag to orbit, scroll to zoom, right-drag to pan.</p>
    </header>
    <nav>
      <button data-tab="asm" class="on">1 &middot; Assemble</button>
      <button data-tab="use">2 &middot; How it works</button>
      <button data-tab="move">3 &middot; Move &amp; adjust</button>
    </nav>

    <section class="tab on" id="tab-asm">
      <div class="btns">
        <button class="b" id="asmPrev">&larr; Back</button>
        <button class="b pri" id="asmNext">Next step &rarr;</button>
        <button class="b" id="asmPlay">&#9654; Play all</button>
        <button class="b" id="asmAll">Show finished</button>
      </div>
      <div class="row"><label>Step</label><input type="range" id="asmStep" min="0" max="12" step="1" value="0"><output id="asmStepOut">0 / 12</output></div>
      <div class="step"><div class="k" id="asmK"></div><h3 id="asmT"></h3><div id="asmD"></div></div>
      <p class="note">Parts of the current step fly in from where you hold them. Full detail and hardware sizes: ASSEMBLY.md and BOM.md.</p>
    </section>

    <section class="tab" id="tab-use">
      <h2>Load path</h2>
      <p>Plates on the <b>trolley</b> &rarr; line over the pull-up bar &rarr; <b>4:1 tackle</b> (blocks U and D) &rarr; 1&nbsp;in <b>strap</b> &rarr; <b>cartridge</b> (ratchet locked) &rarr; <b>equaliser pulley</b> &rarr; two <b>legs</b> &rarr; <b>pivot pulleys</b> (between the ears) &rarr; up the <b>spine</b> &rarr; <b>turning sheaves</b> &rarr; between the <b>guide rollers</b> &rarr; <b>drums</b> &rarr; <b>arms</b>.</p>
      <h2>Working direction</h2>
      <div class="btns">
        <button class="b pri" id="modeA">Hole A: arms swing toward the top</button>
        <button class="b" id="modeB">Hole B: arms swing away from the top</button>
      </div>
      <p class="note" id="modeNote"></p>
      <div class="btns">
        <button class="b pri" id="repBoth">&#9654; Rep, both arms</button>
        <button class="b" id="repOne">&#9654; Rep, right arm only</button>
        <button class="b" id="repStop">Stop</button>
      </div>
      <div class="row"><label>Body tilt</label><input type="range" id="tilt" min="0" max="90" step="15" value="0"><output id="tiltOut"></output></div>
      <div class="row"><label>Right arm</label><input type="range" id="armR" min="0" max="90" step="1" value="0"><output id="armROut"></output></div>
      <div class="row"><label>Left arm</label><input type="range" id="armL" min="0" max="90" step="1" value="0"><output id="armLOut"></output></div>
      <div class="row"><label>Plates</label><input type="range" id="kg" min="0" max="60" step="2.5" value="20"><output id="kgOut"></output></div>
      <div class="stats">
        <div class="stat"><b id="sHand"></b><span>each hand, lifting</span></div>
        <div class="stat"><b id="sTrolley"></b><span>trolley lift</span></div>
        <div class="stat"><b id="sBar"></b><span>cable through the equaliser (one-arm)</span></div>
        <div class="stat"><b id="sStrap"></b><span>strap out of the reel</span></div>
      </div>
      <h2>What you are seeing</h2>
      <ul>
        <li><b>Working the arms</b> (either direction) winds each leg onto its drum (up to 122&nbsp;mm per arm over the full 90&deg;). That pulls the equaliser, the cartridge and block D down, and the 4:1 tackle lifts the trolley 4&times; as far.</li>
        <li><b>Zero-point drums</b>: the cable end is fixed to the drum and leaves it between two guide rollers. Turned either way, the cable wraps under one roller and pulls with the full drum lever. The pop-pin holds the drum 20&deg; past zero, so every rep starts at full resistance.</li>
        <li><b>One arm</b>: the cable just runs over the equaliser pulley. Each arm always feels half the load, so one-arm and two-arm work feel the same per hand.</li>
        <li><b>Tilting</b> the body wraps more leg round the pivot pulleys (17&nbsp;mm per 15&deg;). The cartridge drops; its strap pays out. Block D and the trolley do not move.</li>
        <li>The legs always run <b>straight up</b> from the pivot pulleys to the bar ends: no side load on the pulleys at any tilt.</li>
      </ul>
      <p class="note">Force figures assume 7 sheaves at 97&nbsp;% and the straight fly arm (handle 445&nbsp;mm from the hub). The forward arm (363&nbsp;mm) feels 1.23&times; heavier.</p>
    </section>

    <section class="tab" id="tab-move">
      <h2>Change the tilt (0&ndash;90&deg;, 15&deg; steps)</h2>
      <div class="btns">
        <button class="b" id="tiltDn">&darr; 15&deg; flatter</button>
        <button class="b pri" id="tiltUp">&uarr; 15&deg; steeper</button>
        <output id="tiltNow" class="note"></output>
      </div>
      <ol>
        <li>Arms resting on their stop pins, trolley resting on its stop.</li>
        <li>Hold the body by its back plate (not by an arm) and pull the 5/8&nbsp;in <b>lock pin</b>.</li>
        <li>Swing the body to the next hole and push the pin back through carriage, ears and carriage.</li>
      </ol>
      <div class="flag">Tilting <b>up</b> needs about 17&nbsp;mm more strap per 15&deg;: hold the <b>release cord</b> while you swing it. Tilting <b>down</b>: the spring winds the slack in by itself.</div>

      <h2>Move the carriage up or down the upright</h2>
      <div class="btns">
        <button class="b" id="htDn">&darr; one hole (2 in)</button>
        <button class="b pri" id="htUp">&uarr; one hole (2 in)</button>
        <button class="b" id="htDn3">&darr; 3 holes</button>
        <button class="b" id="htUp3">&uarr; 3 holes</button>
      </div>
      <div class="stats">
        <div class="stat"><b id="sPiv"></b><span>pivot height above floor</span></div>
        <div class="stat"><b id="sStrap2"></b><span>strap out (storage <span id="sStore"></span>)</span></div>
      </div>
      <ol>
        <li>Unload: trolley on its stop. Tilt the body to 90&deg; (most compact, lightest to hold).</li>
        <li>Hold the body with one hand, grab the <b>staple</b> (it joins both hitch pins) with the other, pull the R-clip and the staple.</li>
        <li>The carriage rolls on its 3 rollers: slide it to the new holes (you still hold about 36&nbsp;kg; go one or two holes at a time) and push the staple fully home, R-clip on. Never ride on the lock pin alone.</li>
      </ol>
      <div class="flag">Moving <b>down</b> needs more strap: hold the <b>release cord</b> while you lower it. Moving <b>up</b>: the spring takes up the slack. The cartridge rides with the carriage on its UHMW pads; there is nothing to re-clip and no cable to re-cut.</div>

      <h2>Swap arms and set the start angle</h2>
      <ol>
        <li><b>Swap an arm</b> (one shape per movement): pull the 5/8&nbsp;in hitch pin at the socket, slide the arm out, slide the other one in, pin it.</li>
        <li><b>Start angle</b>: pull <i>both</i> black knobs on the paddle, swing the arm, let go. Whichever plunger lines up with a hole clicks in: a step every 7.5&deg;. Do it with the trolley on its stop.</li>
        <li>Usable offsets, where the two arms can never close onto each other: <b>hole A</b> +15&deg; to +127.5&deg; (fly arm), +22.5&deg; to +127.5&deg; (forward arm); <b>hole B</b> &minus;112.5&deg; to 0&deg; (fly), &minus;105&deg; to 0&deg; (forward).</li>
      </ol>
      <p>The drums always rest on their stop pin and work 90&deg; from there, so the start angle you pin is where every rep starts. <button class="b" id="flashStops">Show the index knobs</button></p>
      <h2>Change the working direction (hole A &harr; hole B)</h2>
      <ol>
        <li>Unload: arms at rest, trolley on its stop.</li>
        <li>On each side, pull the <b>stop pop-pin</b> knob behind the back plate and swing the arm through the zero point (no load there) to the other side.</li>
        <li>Let the pin click into the other hole. Both sides must use the same hole. Set the start angle with the index plungers.</li>
      </ol>
      <p>Same cable, same length: the cartridge rests in the same place either way. <button class="b" id="swapMode">Show it</button> <button class="b" id="flashPins">Show the stop pins</button></p>
      <h2>Take it off the rack</h2>
      <p>Unclip the strap from block D (quick link), tilt to 90&deg;, then the two hitch pins as above. The cartridge comes off with it, hanging on its legs: lay it on the body.</p>
    </section>
  </aside>
  <main id="view">
    <canvas id="c"></canvas>
    <div id="cams">
      <button data-cam="mf">Multifly</button>
      <button data-cam="cart">Cartridge</button>
      <button data-cam="rack">Whole rack</button>
      <button data-cam="top">Top blocks</button>
      <button data-cam="trolley">Trolley</button>
    </div>
    <div id="legend"><div><i style="background:#111"></i>steel cable</div><div><i style="background:#2a4d9b"></i>1 in strap</div><div><i style="background:#e0a516"></i>release cord</div></div>
    <div id="banner"></div>
    <div id="loading">Loading 3D model&hellip;</div>
  </main>
</div>

<script id="data" type="application/json">__DATA__</script>
<script type="importmap">{ "imports": { "three": "https://unpkg.com/three@0.160.0/build/three.module.js", "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/" } }</script>
<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const DATA = JSON.parse(document.getElementById('data').textContent);
const C = DATA.k;
const rad = d => d * Math.PI / 180;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const ease = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

// ---------------------------------------------------------------- scene
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(2, window.devicePixelRatio));
const scene = new THREE.Scene();
scene.background = new THREE.Color('#eef0f3');
const camera = new THREE.PerspectiveCamera(35, 1, 5, 40000);
camera.up.set(0, 0, 1);
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true;
scene.add(new THREE.HemisphereLight('#ffffff', '#8a8f99', 1.6));
const sun = new THREE.DirectionalLight('#ffffff', 1.9); sun.position.set(3000, -2500, 4000); scene.add(sun);
const fill = new THREE.DirectionalLight('#ffffff', 0.6); fill.position.set(-2500, 2000, 1500); scene.add(fill);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000), new THREE.MeshStandardMaterial({ color: '#d9dce1', roughness: 1 }));
floor.position.set(0, -C.CC / 2, -1); scene.add(floor);
const grid = new THREE.GridHelper(6000, 60, '#c3c8cf', '#cfd3d9'); grid.rotation.x = Math.PI / 2; grid.position.set(0, -C.CC / 2, 0); scene.add(grid);

// groups: floor frame (rack) and the Multifly frame (top carriage pin at z = 0)
const rackG = new THREE.Group(); scene.add(rackG);
const blockDG = new THREE.Group(); scene.add(blockDG);
const trolleyG = new THREE.Group(); scene.add(trolleyG);
const mfRoot = new THREE.Group(); scene.add(mfRoot);
const fixedG = new THREE.Group(); mfRoot.add(fixedG);
const bodyG = new THREE.Group(); bodyG.position.fromArray(C.P0); mfRoot.add(bodyG);
const armG = { R: new THREE.Group(), L: new THREE.Group() }, drumG = { R: new THREE.Group(), L: new THREE.Group() };
for (const s of ['R', 'L']) for (const G of [armG, drumG]) { G[s].position.set(C.HUB[s][0] - C.P0[0], C.HUB[s][1] - C.P0[1], C.HUB[s][2] - C.P0[2]); bodyG.add(G[s]); }
const cartG = new THREE.Group(); mfRoot.add(cartG);
const barG = new THREE.Group(); barG.position.set(0, 0, C.ZC0); cartG.add(barG);
const GROUP = { fixed: fixedG, body: bodyG, armR: armG.R, armL: armG.L, drumR: drumG.R, drumL: drumG.L, cart: cartG, bar: barG, rack: rackG, blockD: blockDG, trolley: trolleyG };

function decode(b64, Type) { const bin = atob(b64); const u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i); return new Type(u8.buffer); }
const PARTS = [];
for (const p of DATA.parts) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(decode(p.p, Float32Array), 3));
  g.setIndex(new THREE.BufferAttribute(decode(p.i, p.i16 ? Uint16Array : Uint32Array), 1));
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: p.c, roughness: 0.55, metalness: 0.15, flatShading: true, transparent: true }));
  m.userData = { name: p.n, step: p.s, ex: new THREE.Vector3(...p.e), base: p.c, mode: p.m };
  GROUP[p.g].add(m);
  PARTS.push(m);
}
const byName = n => PARTS.filter(m => m.userData.name.startsWith(n));

// rack holes (5/8 in, side to side, 2 in pitch) on both uprights
{
  const holes = [];
  for (let z = C.HOLE0; z > 80; z -= C.PITCH) holes.push(z);
  const geo = new THREE.CylinderGeometry(8, 8, C.UP + 1.5, 16);
  const mat = new THREE.MeshStandardMaterial({ color: '#2a0d0d', roughness: 1 });
  const inst = new THREE.InstancedMesh(geo, mat, holes.length * 2);
  const M = new THREE.Matrix4(); let i = 0;
  for (const yc of [0, -C.CC]) for (const z of holes) { M.makeTranslation(0, yc, z); inst.setMatrixAt(i++, M); }
  rackG.add(inst);
}

// ---------------------------------------------------------------- cables (pools of thin cylinders)
const UNIT = new THREE.CylinderGeometry(1, 1, 1, 10);
const Y = new THREE.Vector3(0, 1, 0);
function line(parent, color, r) {
  const grp = new THREE.Group(); parent.add(grp);
  const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.6 });
  const pool = [];
  return {
    grp,
    set(pts) {
      while (pool.length < pts.length - 1) { const m = new THREE.Mesh(UNIT, mat); grp.add(m); pool.push(m); }
      const a = new THREE.Vector3(), b = new THREE.Vector3(), d = new THREE.Vector3();
      pool.forEach((m, k) => {
        if (k >= pts.length - 1) { m.visible = false; return; }
        a.fromArray(pts[k]); b.fromArray(pts[k + 1]); d.subVectors(b, a);
        const L = d.length(); m.visible = L > 0.01;
        m.position.copy(a).addScaledVector(d, 0.5);
        m.scale.set(r, L, r);
        m.quaternion.setFromUnitVectors(Y, d.normalize());
      });
    }
  };
}
const legLine = { R: line(mfRoot, '#111111', 2.6), L: line(mfRoot, '#111111', 2.6) };
const strapLine = line(scene, '#2a4d9b', 7);
const tackle = [0, 1, 2, 3].map(() => line(scene, '#111111', 2.4));
const fallLine = line(scene, '#111111', 2.4);
const trolleyLine = line(scene, '#111111', 2.4);
const cordLine = line(cartG, '#e0a516', 1.6);

// ---------------------------------------------------------------- kinematics (same formulas as build_multifly.py)
const wound = psi => Math.abs(psi - C.ZPSI) - C.REST;          // deg of cable wound past the rest stop (either way)
const legEndZ = (theta, psi) => C.ZP + C.HBAR - C.RPP * rad(theta) - C.RD * rad(wound(psi));
const restPsi = () => C.MODES[S.mode][0];
const psiAt = r => C.MODES[S.mode][0] + Math.sign(C.MODES[S.mode][1] - C.MODES[S.mode][0]) * r;   // r = deg into the rep
function drumPath(tag, psi) {          // body-plane path of the drum leg, mapped to world at tilt 0 (left side mirrored)
  const key = C.PSI_LO + 2 * Math.round((clamp(psi, C.PSI_LO, C.MODES.B[1]) - C.PSI_LO) / 2);
  const sgn = tag === 'R' ? 1 : -1;
  return C.PATHS[String(key)].map(([u, y]) => [0, 1, 2].map(i => C.P0[i] + C.U0[i] * u + C.Y0[i] * sgn * y + C.N0[i] * C.CABLEN));
}
function rotBody(p, theta) {           // body tilt: about world Y through the pivot, by -theta
  const t = -rad(theta), dx = p[0] - C.XP, dz = p[2] - C.ZP, c = Math.cos(t), s = Math.sin(t);
  return [C.XP + dx * c + dz * s, p[1], C.ZP - dx * s + dz * c];
}
function legPoints(tag, theta, psi) {
  const body = drumPath(tag, psi);
  const pts = body.map(p => rotBody(p, theta));
  const yw = body[body.length - 1][1];
  const end = [C.BAR_X, Math.sign(yw) * C.REQ, (legEndZ(theta, S.psiR) + legEndZ(theta, S.psiL)) / 2];
  const vx = end[0] - C.XP, vz = end[2] - C.ZP;
  const aExit = Math.atan2(vz, vx) + Math.acos(C.RPP / Math.hypot(vx, vz)) - 2 * Math.PI;
  const a0 = rad(theta) - Math.PI / 2;
  for (let k = 1; k < 14; k++) { const a = a0 + (aExit - a0) * k / 13; pts.push([C.XP + C.RPP * Math.cos(a), yw, C.ZP + C.RPP * Math.sin(a)]); }
  pts.push(end);
  return pts;
}

// state
const S = { mode: 'A', theta: 0, psiR: C.PSI_OUT, psiL: C.PSI_OUT, k: C.K_DEF, dz: C.HOLE0 - C.K_DEF * C.PITCH, kg: 20,
            lockOut: 0, pinsOut: 0, asm: 99, asmT: 1, cord: false };

function apply() {
  mfRoot.position.set(0, 0, S.dz);
  bodyG.rotation.set(0, -rad(S.theta), 0);
  for (const [tag, psi] of [['R', S.psiR], ['L', S.psiL]]) {
    drumG[tag].quaternion.setFromAxisAngle(new THREE.Vector3(...C.N0), C.KARM[tag] * rad(psi - C.PSI_OUT));
    armG[tag].quaternion.setFromAxisAngle(new THREE.Vector3(...C.N0), C.KARM[tag] * rad(psi - C.PSI_OUT + (S.armOff ?? C.OFF[S.mode]) - C.ARM_OFF));
  }
  for (const m of PARTS) if (m.userData.mode) m.visible = m.userData.step <= S.asm && m.userData.mode === S.mode;
  const zNeg = legEndZ(S.theta, S.psiR), zPos = legEndZ(S.theta, S.psiL);
  const zc = (zNeg + zPos) / 2;
  cartG.position.set(0, 0, zc - C.ZC0);
  // block D and the trolley: only the arm stroke moves them (ratchet locked); tilt / height are taken by the strap
  const drop = C.RD * (rad(wound(S.psiR)) + rad(wound(S.psiL))) / 2;
  blockDG.position.set(0, 0, -drop);
  trolleyG.position.set(0, 0, C.N * drop);
  // pins
  for (const m of byName('lock_pin')) m.position.y = (m.userData.asmY || 0) - S.lockOut * 140;
  for (const m of [...byName('hitch_pin'), ...byName('staple')]) m.position.y = -S.pinsOut * 130;
  // cables
  const legVis = S.asm >= 10;
  legLine.R.grp.visible = legLine.L.grp.visible = legVis;
  legLine.R.set(legPoints('R', S.theta, S.psiR));
  legLine.L.set(legPoints('L', S.theta, S.psiL));
  const zD = C.ZD0 - drop;
  const exitZ = S.dz + zc + C.ZR, linkZ = zD - C.RB - 14;
  strapLine.grp.visible = S.asm >= 11;
  strapLine.set([[C.XSTRAP, 0, exitZ], [C.DX, 0, linkZ]]);
  const rope = S.asm >= 12;
  [[-8, -C.RB], [-8, C.RB], [8, -C.RB], [8, C.RB]].forEach(([dx, dy], i) => { tackle[i].grp.visible = rope; tackle[i].set([[C.DX + dx, dy, zD], [C.DX + dx, dy, C.ZU]]); });
  fallLine.grp.visible = trolleyLine.grp.visible = rope;
  fallLine.set([[C.DX, 0, C.ZU + C.RB], [C.DX, -C.CC, C.ZU + C.RB]]);
  trolleyLine.set([[C.DX, -C.CC - C.RB, C.ZU], [C.EYE[0], -C.CC, C.ZTR + C.EYE[1] + C.N * drop]]);
  // release cord: from the pawl tails down, pulled when S.cord
  cordLine.grp.visible = S.asm >= 9;
  const cx = (DATA.cord[0]), cy = DATA.cord[1], cz = DATA.cord[2];
  cordLine.set([[cx, cy, cz], [cx, cy, cz - 260 - (S.cord ? 25 : 0)]]);
  // strap stats
  S.strapOut = linkZ - exitZ;
  updateStats();
}

function updateStats() {
  const hand = (S.kg + C.M_NET) * C.UP_RATIO;
  const drop = C.RD * (rad(wound(S.psiR)) + rad(wound(S.psiL))) / 2;
  const thru = Math.abs(legEndZ(0, S.psiL) - legEndZ(0, S.psiR)) / 2;
  set('tiltOut', S.theta.toFixed(0) + '°'); set('armROut', wound(S.psiR).toFixed(0) + '°'); set('armLOut', wound(S.psiL).toFixed(0) + '°');
  set('modeNote', S.mode === 'A' ? 'Pins in hole A: tilt 0 chest fly; tilt 90 lateral raise, hip abduction.'
                                 : 'Pins in hole B: tilt 90 straight-arm pulldown, hip adduction; tilt 0 rear delt fly (facing away from the rack).');
  ui('modeA').classList.toggle('pri', S.mode === 'A'); ui('modeB').classList.toggle('pri', S.mode === 'B');
  set('kgOut', S.kg + ' kg');
  set('sHand', hand.toFixed(1) + ' kg'); set('sTrolley', (C.N * drop).toFixed(0) + ' mm');
  set('sBar', thru.toFixed(0) + ' mm');
  set('sStrap', (S.strapOut / 1000).toFixed(2) + ' m'); set('sStrap2', (S.strapOut / 1000).toFixed(2) + ' m');
  set('sStore', (C.STORED / 1000 + C.STRAP_MIN / 1000).toFixed(2) + ' m');
  set('sPiv', ((S.dz + C.ZP) / 1000).toFixed(2) + ' m');
  set('tiltNow', 'now ' + S.theta.toFixed(0) + '°');
}
const set = (id, v) => { const e = document.getElementById(id); if (e) e.textContent = v; };

// ---------------------------------------------------------------- tweening
let tweens = [];
function tween(dur, fn, done) { return new Promise(res => tweens.push({ t0: performance.now(), dur, fn, done: () => { done && done(); res(); } })); }
function runTweens(now) {
  tweens = tweens.filter(tw => { const f = clamp((now - tw.t0) / tw.dur, 0, 1); tw.fn(ease(f)); if (f >= 1) { tw.done(); return false; } return true; });
}
const banner = document.getElementById('banner');
function say(msg) { banner.textContent = msg; banner.style.display = msg ? 'block' : 'none'; }
let busy = false;

// ---------------------------------------------------------------- camera presets
const CAMS = {
  mf:      () => ({ t: [180, 0, S.dz + 60], p: [1500, -1300, S.dz + 700] }),
  cart:    () => ({ t: [80, 0, S.dz + C.ZC0 + 60], p: [800, -520, S.dz + C.ZC0 + 300] }),
  rack:    () => ({ t: [0, -C.CC / 2, C.UH / 2], p: [3900, -3200, 2300] }),
  top:     () => ({ t: [C.DX, -300, C.UH - 120], p: [1150, -1450, C.UH + 450] }),
  trolley: () => ({ t: [90, -C.CC, C.ZTR + 120], p: [1400, -2100, C.ZTR + 650] }),
};
function cam(name, dur = 900) {
  const c = CAMS[name](); const p0 = camera.position.clone(), t0 = controls.target.clone();
  const p1 = new THREE.Vector3(...c.p), t1 = new THREE.Vector3(...c.t);
  return tween(dur, f => { camera.position.lerpVectors(p0, p1, f); controls.target.lerpVectors(t0, t1, f); });
}
document.querySelectorAll('#cams button').forEach(b => b.onclick = () => cam(b.dataset.cam));

// ---------------------------------------------------------------- assemble
const STEPS = [
  ['Start', 'The bare rack', '<p>Two front uprights (3x3 in, 5/8 in holes, 2 in pitch, side to side) and the pull-up bar. The Multifly goes on the right upright, the plate trolley on the left one.</p>', 'rack'],
  ['Step 1', 'Carriage on the upright', '<p>The two <b>carriage plates</b> are tied by 3 roller axles: slide the carriage onto the upright (the skate-wheel <b>rollers</b> run on its front and back faces) and push the <b>staple</b> in: one handle with both 5/8 in <b>hitch pins</b> (6 in apart). Everything else hangs from these two pins.</p>', 'mf'],
  ['Step 2', 'Body back plate', '<p>On the bench: lay the <b>back plate</b> flat, ears up. The two bent <b>ears</b> later sit inside the carriage plates and turn on the pivot tube.</p>', 'mf'],
  ['Step 3', 'Hub axles, guide rollers, stop pins', '<p>On each side a fixed 1 in <b>axle tube</b> stands on the back plate, held by a 3/4 in bolt from behind (a 1-1/4 in <b>spacer</b> ring on it). Below each hub, two 50 mm <b>guide rollers</b> on 3/4 in standoffs: the cable leaves the drum between them. The <b>stop pop-pin</b> screws into hole A (or B) from behind.</p>', 'mf'],
  ['Step 4', 'Drums and index discs', '<p>Each drum is a stack: <b>back flange</b> (its lug rests on the stop pin) + <b>two cores</b> (12.7 mm groove) + <b>index disc</b>, held by 4 flat-head bolts (heads flush on the disc), a bronze bushing pressed through. It slides on the axle tube. The cores’ keyhole, at the drum’s zero point, takes the cable’s ball end.</p>', 'mf'],
  ['Step 5', 'Arm sockets and arms', '<p>A UHMW washer, then the <b>paddle</b> with its 1-1/2 in square <b>receiver</b> and two <b>index plungers</b> (black knobs). Big washer + nylock on the axle bolt. Slide an <b>arm</b> into the receiver and pin it: straight fly arm shown; the forward arm swaps in the same way.</p>', 'mf'],
  ['Step 6', 'Body onto the carriage', '<p>Lower the body between the carriage plates so the ears line up with the pivot holes. Push the 1 in <b>inner tube</b> through the ears, then the 3/4 in <b>all-thread axle</b> through everything. Pick a tilt and insert the <b>lock pin</b>.</p>', 'mf'],
  ['Step 7', 'Pivot pulleys', '<p>The two <b>pivot pulleys</b> (flange + core + flange) sit <b>between the ears</b>, on the same 1 in inner tube, 32 mm apart. They turn freely; their pitch radius equals the cable-plane height, so a leg is always tangent. Nothing hangs outside the carriage any more.</p>', 'mf'],
  ['Step 8', 'Keeper rod', '<p>The 1/2 in <b>keeper rod</b> with its sleeve, between the carriage plates, stops the legs jumping off the pivot pulleys.</p>', 'mf'],
  ['Step 9', 'Retractor cartridge', '<p>Built on the bench (ASSEMBLY R1–R6): reel with two 48-tooth <b>ratchets</b>, two <b>pawls</b> half a tooth apart, power <b>spring</b> in the front housing, UHMW <b>pads</b> on the back. It rests against the upright’s plain front face, just above the carriage. Yellow: the <b>release cord</b>.</p>', 'cart'],
  ['Step 10', 'The cable', '<p><b>One cable</b>, a ball end at each end. From the right drum keyhole, out <b>between the two guide rollers</b>, round the <b>turning sheave</b>, down the spine, <b>under</b> the right pivot pulley (between the ears), up and <b>over the equaliser pulley</b> in the cartridge, down under the left pivot pulley, up the spine, round the left sheave, between the left rollers, into the left drum.</p>', 'cart'],
  ['Step 11', 'Top brackets, blocks, strap', '<p>A <b>top bracket</b> (two 3/16 in plates, two hitch pins) on each upright top. Block <b>U</b> hangs on the Multifly side, redirect block <b>A</b> on the trolley side. The cartridge <b>strap</b> clips to block <b>D</b>’s becket.</p>', 'top'],
  ['Step 12', 'Trolley and the 4:1', '<p>The <b>trolley</b> wraps its upright on 4 skate wheels; plates go on the horn. Reeve the 4:1: dead end on U’s becket, D, U, D, U, across above the pull-up bar, over A, down to the trolley. Set the length once (D 165 mm under U, trolley on its stop): never again.</p>', 'rack'],
];
const asmStep = document.getElementById('asmStep');
function showStep(n, animate = true) {
  n = clamp(n, 0, 12); asmStep.value = n; set('asmStepOut', n + ' / 12');
  const [k, t, d] = STEPS[n]; set('asmK', k); set('asmT', t); document.getElementById('asmD').innerHTML = d;
  const prev = S.asm; S.asm = n;
  for (const m of PARTS) {
    const st = m.userData.step;
    m.visible = st <= n;
    if (m.userData.name.startsWith('lock_pin') || m.userData.name.startsWith('hitch_pin')) continue;
    m.position.set(0, 0, 0);
  }
  const fresh = PARTS.filter(m => m.userData.step === n && n > prev && animate);
  for (const m of fresh) m.position.copy(m.userData.ex);
  for (const m of PARTS.filter(m => m.userData.step === n)) m.material.color.set('#e2703a');
  apply();
  const p = tween(animate ? 1100 : 1, f => { for (const m of fresh) m.position.copy(m.userData.ex).multiplyScalar(1 - f); },
    () => setTimeout(() => { for (const m of PARTS) m.material.color.set(m.userData.base); }, 700));
  if (animate) cam(STEPS[n][3], 900);
  return p;
}
document.getElementById('asmNext').onclick = () => showStep(+asmStep.value + 1);
document.getElementById('asmPrev').onclick = () => showStep(+asmStep.value - 1, false);
asmStep.oninput = () => showStep(+asmStep.value, false);
document.getElementById('asmAll').onclick = () => showStep(12, false);
let playing = false;
document.getElementById('asmPlay').onclick = async () => {
  if (playing) { playing = false; return; }
  playing = true; resetPose();
  for (let n = 0; n <= 12 && playing; n++) { await showStep(n); await new Promise(r => setTimeout(r, 1700)); }
  playing = false;
};
function resetPose() { S.theta = 0; S.psiR = S.psiL = restPsi(); syncSliders(); }

// ---------------------------------------------------------------- use
const ui = id => document.getElementById(id);
function syncSliders() { ui('tilt').value = S.theta; ui('armR').value = wound(S.psiR); ui('armL').value = wound(S.psiL); ui('kg').value = S.kg; apply(); }
ui('tilt').oninput = e => { S.theta = +e.target.value; apply(); };
ui('armR').oninput = e => { stopRep(); S.psiR = psiAt(+e.target.value); apply(); };
ui('armL').oninput = e => { stopRep(); S.psiL = psiAt(+e.target.value); apply(); };
ui('kg').oninput = e => { S.kg = +e.target.value; updateStats(); };
let rep = null;
function startRep(both) {
  stopRep(); if (S.asm < 12) showStep(12, false);
  rep = { t0: performance.now(), both };
}
function stopRep() { rep = null; }
ui('repBoth').onclick = () => startRep(true);
ui('repOne').onclick = () => startRep(false);
ui('repStop').onclick = () => { stopRep(); S.psiR = S.psiL = restPsi(); syncSliders(); };
function stepRep(now) {
  if (!rep) return;
  const T = 3200, f = ((now - rep.t0) % T) / T;
  const w = f < 0.42 ? ease(f / 0.42) : f < 0.52 ? 1 : f < 0.94 ? 1 - ease((f - 0.52) / 0.42) : 0;
  const psi = psiAt(C.ROM * w);
  S.psiR = psi; S.psiL = rep.both ? psi : restPsi();
  ui('armR').value = wound(S.psiR); ui('armL').value = wound(S.psiL);
  apply();
}

// ---------------------------------------------------------------- move & adjust
async function changeTilt(d) {
  if (busy) return; const to = clamp(S.theta + d, 0, 90); if (to === S.theta) return;
  busy = true; stopRep(); if (S.asm < 12) showStep(12, false);
  S.psiR = S.psiL = restPsi(); syncSliders();
  say('Pull the lock pin');
  await tween(700, f => { S.lockOut = f; apply(); });
  say(d > 0 ? 'Swing it up — hold the release cord (more strap needed)' : 'Swing it down — the spring winds in the slack');
  S.cord = d > 0;
  const from = S.theta;
  await tween(1500, f => { S.theta = from + (to - from) * f; apply(); });
  S.cord = false;
  say('Lock pin back in');
  await tween(700, f => { S.lockOut = 1 - f; apply(); });
  syncSliders(); say(''); busy = false;
}
async function changeHeight(holes) {
  if (busy) return; const k1 = clamp(S.k - holes, C.K_LO, C.K_HI); if (k1 === S.k) { say('End of the strap storage / useful range'); setTimeout(() => say(''), 1600); return; }
  busy = true; stopRep(); if (S.asm < 12) showStep(12, false);
  S.psiR = S.psiL = restPsi();
  if (S.theta !== 90) { say('Tilt to 90° first: lighter and compact'); await tween(1200, f => { S.theta = S.theta + (90 - S.theta) * f; apply(); }); }
  say('Hold it and pull the staple (both hitch pins at once)');
  await tween(800, f => { S.pinsOut = f; apply(); });
  const dz0 = S.dz, dz1 = C.HOLE0 - k1 * C.PITCH;
  say(dz1 < dz0 ? 'Lower it — hold the release cord (more strap needed)' : 'Lift it — the spring winds in the slack');
  S.cord = dz1 < dz0;
  await tween(1400 + 120 * Math.abs(holes), f => { S.dz = dz0 + (dz1 - dz0) * f; apply(); });
  S.cord = false; S.k = k1;
  say('Both hitch pins fully in');
  await tween(800, f => { S.pinsOut = 1 - f; apply(); });
  syncSliders(); say(''); busy = false;
}
ui('tiltUp').onclick = () => changeTilt(15);
ui('tiltDn').onclick = () => changeTilt(-15);
ui('htUp').onclick = () => changeHeight(1);
ui('htDn').onclick = () => changeHeight(-1);
ui('htUp3').onclick = () => changeHeight(3);
ui('htDn3').onclick = () => changeHeight(-3);
ui('flashStops').onclick = async () => {
  cam('mf'); const stops = byName('pin_knob');
  for (let i = 0; i < 3; i++) { stops.forEach(m => m.material.color.set('#ff3b1f')); await new Promise(r => setTimeout(r, 380)); stops.forEach(m => m.material.color.set(m.userData.base)); await new Promise(r => setTimeout(r, 300)); }
};

// working direction: swing both drums through zero to the other stop, arms re-indexed to that mode's offset
async function setMode(to, animate = true) {
  if (busy || to === S.mode) return;
  busy = true; stopRep(); if (S.asm < 12) showStep(12, false);
  const from = S.mode, p0 = C.MODES[from][0], p1 = C.MODES[to][0];
  if (animate) {
    say('Unloaded: pull both stop pop-pins (behind the back plate)');
    await tween(900, f => { S.psiR = S.psiL = restPsi(); apply(); });
    say('Swing the arms through the zero point (no load there)');
    await tween(1600, f => { S.psiR = S.psiL = p0 + (p1 - p0) * f; S.armOff = C.OFF[from]; apply(); });
    say('Pins click into hole ' + to + '; re-index the arms (index plungers)');
    S.mode = to;
    await tween(1100, f => { S.armOff = C.OFF[from] + (C.OFF[to] - C.OFF[from]) * f; apply(); });
  }
  S.mode = to; S.armOff = undefined; S.psiR = S.psiL = p1; syncSliders(); say(''); busy = false;
}
ui('modeA').onclick = () => setMode('A');
ui('modeB').onclick = () => setMode('B');
ui('swapMode').onclick = () => { cam('mf'); setMode(S.mode === 'A' ? 'B' : 'A'); };
ui('flashPins').onclick = async () => {
  cam('mf'); const pins = PARTS.filter(m => m.userData.name.startsWith('stop_') && m.userData.mode === S.mode);
  for (let i = 0; i < 3; i++) { pins.forEach(m => m.material.color.set('#ff3b1f')); await new Promise(r => setTimeout(r, 380)); pins.forEach(m => m.material.color.set(m.userData.base)); await new Promise(r => setTimeout(r, 300)); }
};

// tabs
document.querySelectorAll('nav button').forEach(b => b.onclick = () => {
  document.querySelectorAll('nav button').forEach(x => x.classList.toggle('on', x === b));
  document.querySelectorAll('.tab').forEach(x => x.classList.toggle('on', x.id === 'tab-' + b.dataset.tab));
  playing = false;
  if (b.dataset.tab === 'asm') { stopRep(); resetPose(); showStep(+asmStep.value, false); cam(STEPS[+asmStep.value][3]); }
  if (b.dataset.tab === 'use') { showStep(12, false); cam('rack'); }
  if (b.dataset.tab === 'move') { stopRep(); showStep(12, false); S.psiR = S.psiL = restPsi(); syncSliders(); cam('mf'); }
});

// ---------------------------------------------------------------- loop
function resize() { const r = canvas.parentElement.getBoundingClientRect(); renderer.setSize(r.width, r.height, false); camera.aspect = r.width / r.height; camera.updateProjectionMatrix(); }
window.addEventListener('resize', resize); resize();
showStep(0, false);
{ const c = CAMS.rack(); camera.position.set(...c.p); controls.target.set(...c.t); }
syncSliders();
document.getElementById('loading').remove();
function loop(now) { runTweens(now); stepRep(now); controls.update(); renderer.render(scene, camera); requestAnimationFrame(loop); }
requestAnimationFrame(loop);
window.__guide = { S, apply, showStep, changeTilt, changeHeight, PARTS };
</script>
</body>
</html>
"""


if __name__ == "__main__":
    parts = export()
    k = constants()
    cord = [float(rt.X_RAT0 + bm.T), float(rt.CORD_HOLE[0]), float(rt.CORD_HOLE[1] + ZC0)]
    data = json.dumps(dict(parts=parts, k=k, cord=cord), separators=(",", ":"))
    out = os.path.join(bm.ROOT, "multifly_guide.html")
    open(out, "w").write(HTML.replace("__DATA__", data))
    print(f"{len(parts)} parts, {len(data)/1e6:.1f} MB of data -> {out}")
    print("arm rotation signs:", k["KARM"], " carriage holes", k["K_LO"], "-", k["K_HI"], "default", k["K_DEF"])
