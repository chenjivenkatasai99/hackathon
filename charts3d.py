import json


def build_3d_pillars_html(df, n_responses, labels=None):
    """Return self-contained HTML5 Canvas 3D interactive pillar chart (zero CDN)."""
    ui = {
        "target": "Target %",
        "missing": "Missing",
        "low": "Low",
        "ok": "OK",
        "iso": "Iso",
        "front": "Front",
        "top": "Top",
        "orbit": "Orbit",
        "hint": "Drag to rotate · Hover pillars",
        "tt_target": "Population target",
        "tt_sample": "Your sample",
        "tt_gap": "Gap",
        "status_map": {"Missing": "Missing", "Underrepresented": "Underrepresented", "OK": "OK"},
    }
    if labels:
        ui.update(labels)
    ui_payload = json.dumps(ui).replace("<", "\\u003c")

    records = []
    for r in df.itertuples():
        if r.sample is None or (isinstance(r.sample, float) and r.sample != r.sample):
            continue
        records.append(
            {
                "label": str(r.label),
                "short": f"{r.group}",
                "dim": str(r.column).replace("_", " ").title(),
                "target": float(r.target),
                "sample": float(r.sample),
                "gap": float(r.gap),
                "count": int(r.count),
                "status": str(r.status),
                "n": int(n_responses),
            }
        )

    payload = json.dumps(records).replace("<", "\\u003c")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@500;600;700&family=Outfit:wght@600;700&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: transparent;
    font-family: 'DM Sans', 'Noto Sans Telugu', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Kannada', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    user-select: none;
  }}
  .stage {{
    position: relative;
    width: 100%;
    height: 100%;
    background:
      radial-gradient(circle at 16% 14%, rgba(251, 191, 36, 0.20), transparent 44%),
      radial-gradient(circle at 86% 16%, rgba(139, 92, 246, 0.24), transparent 46%),
      radial-gradient(circle at 80% 88%, rgba(244, 63, 94, 0.16), transparent 44%),
      radial-gradient(circle at 22% 90%, rgba(45, 212, 191, 0.18), transparent 46%),
      linear-gradient(160deg, #120E20 0%, #07060F 65%, #0D0A14 100%);
    border: 1px solid rgba(251, 191, 36, 0.34);
    border-radius: 18px;
    box-shadow:
      0 1px 0 rgba(255, 238, 173, 0.28) inset,
      0 10px 30px rgba(0, 0, 0, 0.58),
      0 0 42px -12px rgba(139, 92, 246, 0.36);
    overflow: hidden;
  }}
  canvas {{
    display: block;
    width: 100%;
    height: 100%;
    cursor: grab;
  }}
  canvas:active {{ cursor: grabbing; }}
  .hud-top {{
    position: absolute;
    top: 12px;
    left: 14px;
    right: 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    pointer-events: none;
    flex-wrap: wrap;
  }}
  .legend {{
    display: flex;
    align-items: center;
    gap: 10px;
    background: rgba(15, 13, 9, 0.82);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(245, 197, 66, 0.28);
    border-radius: 999px;
    padding: 5px 11px;
    font-size: 11px;
    font-weight: 600;
    color: #F3EAD3;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.45);
  }}
  .lg {{ display: inline-flex; align-items: center; gap: 5px; }}
  .sw {{ width: 9px; height: 9px; border-radius: 3px; display: inline-block; }}
  .sw-ghost {{
    background: rgba(245, 197, 66, 0.24);
    border: 1.5px solid #F5C542;
  }}
  .controls {{
    display: flex;
    align-items: center;
    gap: 5px;
    pointer-events: auto;
  }}
  .btn {{
    font-family: 'DM Sans', sans-serif;
    border: 1px solid rgba(245, 197, 66, 0.30);
    background: rgba(20, 17, 11, 0.86);
    backdrop-filter: blur(8px);
    color: #EFE4C8;
    font-size: 11px;
    font-weight: 600;
    padding: 5px 10px;
    border-radius: 8px;
    cursor: pointer;
    transition: transform 0.15s ease, background 0.15s ease, color 0.15s ease, border-color 0.15s ease;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.4);
  }}
  .btn:hover {{
    background: rgba(44, 34, 14, 0.95);
    color: #FFE89A;
    border-color: #F5C542;
    transform: translateY(-1px);
  }}
  .btn.active {{
    background: linear-gradient(135deg, #F59E0B 0%, #EC4899 52%, #8B5CF6 100%);
    color: #FFFFFF;
    border-color: transparent;
    box-shadow: 0 3px 14px rgba(236, 72, 153, 0.42);
  }}
  .hint {{
    position: absolute;
    bottom: 10px;
    right: 14px;
    font-size: 10.5px;
    font-weight: 600;
    color: #D9C38C;
    background: rgba(15, 13, 9, 0.82);
    border: 1px solid rgba(245, 197, 66, 0.24);
    padding: 3px 9px;
    border-radius: 999px;
    pointer-events: none;
  }}
  .tooltip {{
    position: absolute;
    pointer-events: none;
    opacity: 0;
    transform: translate(-50%, -108%);
    background: rgba(15, 23, 42, 0.95);
    color: #F8FAFC;
    border: 1px solid rgba(148, 163, 184, 0.25);
    border-radius: 10px;
    padding: 9px 12px;
    font-size: 11.5px;
    line-height: 1.45;
    min-width: 175px;
    box-shadow: 0 12px 26px rgba(15, 23, 42, 0.28);
    transition: opacity 0.12s ease;
    z-index: 20;
  }}
  .tt-title {{ font-weight: 700; font-size: 12px; margin-bottom: 3px; color: #FFFFFF; }}
  .tt-row {{ display: flex; justify-content: space-between; gap: 14px; color: #CBD5E1; font-variant-numeric: tabular-nums; }}
  .tt-row b {{ color: #FFFFFF; }}
  .tt-badge {{
    display: inline-block;
    margin-top: 5px;
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    padding: 2px 7px;
    border-radius: 999px;
  }}
</style>
</head>
<body>
<div class="stage" id="stage">
  <canvas id="c"></canvas>

  <div class="hud-top">
    <div class="legend">
      <span class="lg"><span class="sw sw-ghost"></span><span id="lgTarget">Target %</span></span>
      <span class="lg"><span class="sw" style="background:#DC2626"></span><span id="lgMissing">Missing</span></span>
      <span class="lg"><span class="sw" style="background:#D97706"></span><span id="lgLow">Low</span></span>
      <span class="lg"><span class="sw" style="background:#059669"></span><span id="lgOk">OK</span></span>
    </div>
    <div class="controls">
      <button class="btn active" id="btnIso" type="button">Iso</button>
      <button class="btn" id="btnFront" type="button">Front</button>
      <button class="btn" id="btnTop" type="button">Top</button>
      <button class="btn active" id="btnOrbit" type="button">Orbit</button>
    </div>
  </div>

  <div class="hint" id="hintTxt">Drag to rotate · Hover pillars</div>
  <div class="tooltip" id="tt"></div>
</div>

<script>
const DATA = {payload};
const UI = {ui_payload};
document.getElementById('lgTarget').textContent = UI.target;
document.getElementById('lgMissing').textContent = UI.missing;
document.getElementById('lgLow').textContent = UI.low;
document.getElementById('lgOk').textContent = UI.ok;
document.getElementById('btnIso').textContent = UI.iso;
document.getElementById('btnFront').textContent = UI.front;
document.getElementById('btnTop').textContent = UI.top;
document.getElementById('btnOrbit').textContent = UI.orbit;
document.getElementById('hintTxt').textContent = UI.hint;

const COLORS = {{
  Missing:          {{ top: '#FDA4AF', left: '#F43F5E', right: '#9F1239', glow: 'rgba(244,63,94,0.48)', badgeBg: '#881337', badgeInk: '#FFE4E6' }},
  Underrepresented: {{ top: '#FDE68A', left: '#F59E0B', right: '#B45309', glow: 'rgba(251,191,36,0.44)', badgeBg: '#78350F', badgeInk: '#FEF3C7' }},
  OK:               {{ top: '#5EEAD4', left: '#10B981', right: '#047857', glow: 'rgba(45,212,191,0.40)', badgeBg: '#064E3B', badgeInk: '#CCFBF1' }},
}};

// Ambient floating golden/iridescent dust motes inside the 3D scene
const SPARKLES = Array.from({{ length: 24 }}, (_, i) => ({{
  x: ((i * 73) % 100) / 100,
  y: ((i * 41) % 100) / 100,
  r: 1.1 + (i % 3) * 0.75,
  spd: 0.008 + (i % 5) * 0.003,
  phase: i * 1.37,
  color: i % 3 === 0 ? '253,230,138' : (i % 3 === 1 ? '167,139,250' : '94,234,212'),
}}));

const stage = document.getElementById('stage');
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');
const tt = document.getElementById('tt');

const btnIso = document.getElementById('btnIso');
const btnFront = document.getElementById('btnFront');
const btnTop = document.getElementById('btnTop');
const btnOrbit = document.getElementById('btnOrbit');

let width = 640, height = 380, dpr = 1;
let yaw = -0.46;
let pitch = 0.44;
let targetYaw = -0.46;
let targetPitch = 0.44;
let autoOrbit = true;
let dragging = false;
let lastX = 0, lastY = 0;
let hoverIdx = -1;
let pointerX = -999, pointerY = -999;
let startTime = performance.now();
let hitRegions = [];

function resize() {{
  const rect = stage.getBoundingClientRect();
  width = Math.max(240, rect.width);
  height = Math.max(240, rect.height);
  dpr = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = Math.round(width * dpr);
  canvas.height = Math.round(height * dpr);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}}

function setPreset(name) {{
  [btnIso, btnFront, btnTop].forEach(b => b.classList.remove('active'));
  if (name === 'iso')   {{ targetYaw = -0.46; targetPitch = 0.44; btnIso.classList.add('active'); }}
  if (name === 'front') {{ targetYaw = 0.0;   targetPitch = 0.14; btnFront.classList.add('active'); }}
  if (name === 'top')   {{ targetYaw = -0.25; targetPitch = 1.05; btnTop.classList.add('active'); }}
}}

btnIso.addEventListener('click', () => {{ autoOrbit = false; btnOrbit.classList.remove('active'); setPreset('iso'); }});
btnFront.addEventListener('click', () => {{ autoOrbit = false; btnOrbit.classList.remove('active'); setPreset('front'); }});
btnTop.addEventListener('click', () => {{ autoOrbit = false; btnOrbit.classList.remove('active'); setPreset('top'); }});
btnOrbit.addEventListener('click', () => {{
  autoOrbit = !autoOrbit;
  btnOrbit.classList.toggle('active', autoOrbit);
}});

function onDown(x, y) {{
  dragging = true;
  lastX = x; lastY = y;
  autoOrbit = false;
  btnOrbit.classList.remove('active');
}}
function onMove(x, y) {{
  const rect = canvas.getBoundingClientRect();
  pointerX = x - rect.left;
  pointerY = y - rect.top;
  if (!dragging) return;
  const dx = x - lastX;
  const dy = y - lastY;
  lastX = x; lastY = y;
  targetYaw += dx * 0.008;
  targetPitch = Math.max(0.08, Math.min(1.18, targetPitch + dy * 0.007));
  yaw = targetYaw;
  pitch = targetPitch;
}}
function onUp() {{ dragging = false; }}

canvas.addEventListener('pointerdown', e => {{ canvas.setPointerCapture(e.pointerId); onDown(e.clientX, e.clientY); }});
canvas.addEventListener('pointermove', e => onMove(e.clientX, e.clientY));
canvas.addEventListener('pointerup', onUp);
canvas.addEventListener('pointercancel', onUp);
canvas.addEventListener('pointerleave', () => {{ dragging = false; pointerX = -999; pointerY = -999; }});

function project(x, y, z) {{
  const cy = Math.cos(yaw), sy = Math.sin(yaw);
  const cp = Math.cos(pitch), sp = Math.sin(pitch);

  // Rotate around Y (yaw)
  const rx = x * cy - z * sy;
  const rz = x * sy + z * cy;
  // Rotate around X (pitch)
  const ry = y * cp - rz * sp;
  const rz2 = y * sp + rz * cp;

  const camDist = 11.5;
  const fov = Math.min(width, height) * 0.96;
  const scale = fov / (camDist + rz2);
  return {{
    sx: width * 0.5 + rx * scale,
    sy: height * 0.68 - ry * scale,
    depth: rz2,
    scale
  }};
}}

function drawPoly(pts, fill, stroke, lineWidth = 1) {{
  ctx.beginPath();
  ctx.moveTo(pts[0].sx, pts[0].sy);
  for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i].sx, pts[i].sy);
  ctx.closePath();
  if (fill) {{ ctx.fillStyle = fill; ctx.fill(); }}
  if (stroke) {{ ctx.strokeStyle = stroke; ctx.lineWidth = lineWidth; ctx.stroke(); }}
}}

function getBoxFaces(cx, cz, hw, hd, h, palette, alpha = 1, isGhost = false) {{
  const p = [
    project(cx - hw, 0, cz - hd),
    project(cx + hw, 0, cz - hd),
    project(cx + hw, 0, cz + hd),
    project(cx - hw, 0, cz + hd),
    project(cx - hw, h, cz - hd),
    project(cx + hw, h, cz - hd),
    project(cx + hw, h, cz + hd),
    project(cx - hw, h, cz + hd),
  ];

  const defs = [
    {{ idx: [4,5,6,7], fill: palette.top,   kind: 'top' }},
    {{ idx: [3,2,6,7], fill: palette.left,  kind: 'front' }},
    {{ idx: [2,1,5,6], fill: palette.right, kind: 'right' }},
    {{ idx: [1,0,4,5], fill: palette.right, kind: 'back' }},
    {{ idx: [0,3,7,4], fill: palette.left,  kind: 'left' }},
  ];

  return defs.map(d => {{
    const pts = d.idx.map(i => p[i]);
    const avgDepth = pts.reduce((s, q) => s + q.depth, 0) / 4;
    return {{ pts, fill: d.fill, depth: avgDepth, alpha, isGhost, kind: d.kind }};
  }});
}}

function easeOutCubic(t) {{ return 1 - Math.pow(1 - t, 3); }}

function render(now) {{
  const elapsed = now - startTime;
  const grow = easeOutCubic(Math.min(1, elapsed / 950));
  const pulse = 0.5 + 0.5 * Math.sin(elapsed * 0.005);

  if (autoOrbit && !dragging) {{
    targetYaw = -0.42 + Math.sin(elapsed * 0.00055) * 0.32;
  }}
  yaw += (targetYaw - yaw) * 0.08;
  pitch += (targetPitch - pitch) * 0.08;

  ctx.clearRect(0, 0, width, height);

  // Twinkling ambient aurora dust inside the 3D stage
  for (const sp of SPARKLES) {{
    const sy = ((sp.y * height - (elapsed * sp.spd)) % height + height) % height;
    const sx = sp.x * width + Math.sin(elapsed * 0.0012 + sp.phase) * 14;
    const a = 0.25 + 0.55 * (0.5 + 0.5 * Math.sin(elapsed * 0.0035 + sp.phase));
    ctx.beginPath();
    ctx.arc(sx, sy, sp.r, 0, Math.PI * 2);
    ctx.fillStyle = `rgba(${{sp.color}}, ${{a.toFixed(2)}})`;
    ctx.fill();
  }}

  const count = DATA.length;
  if (!count) {{
    requestAnimationFrame(render);
    return;
  }}

  const spacing = Math.min(1.45, 7.6 / Math.max(count, 2.5));
  const totalSpan = (count - 1) * spacing;
  const hw = spacing * 0.28;
  const hd = 0.26;
  const zTarget = -0.40;
  const zSample = 0.36;
  const maxH = 3.1;
  const floorX = totalSpan * 0.5 + spacing * 0.68;
  const floorZ = 1.25;

  // 1) Draw 3D platform slab thickness (subtle architectural plinth)
  const plinthH = -0.18;
  const plinthTop = [
    project(-floorX, 0, -floorZ),
    project( floorX, 0, -floorZ),
    project( floorX, 0,  floorZ),
    project(-floorX, 0,  floorZ),
  ];
  const plinthFront = [
    project(-floorX, 0, floorZ),
    project( floorX, 0, floorZ),
    project( floorX, plinthH, floorZ),
    project(-floorX, plinthH, floorZ),
  ];
  const plinthRight = [
    project(floorX, 0, floorZ),
    project(floorX, 0, -floorZ),
    project(floorX, plinthH, -floorZ),
    project(floorX, plinthH, floorZ),
  ];
  const plinthLeft = [
    project(-floorX, 0, -floorZ),
    project(-floorX, 0, floorZ),
    project(-floorX, plinthH, floorZ),
    project(-floorX, plinthH, -floorZ),
  ];

  // Ambient drop shadow underneath plinth
  const sh = [
    project(-floorX * 1.02, plinthH - 0.14, -floorZ * 1.02),
    project( floorX * 1.02, plinthH - 0.14, -floorZ * 1.02),
    project( floorX * 1.02, plinthH - 0.14,  floorZ * 1.02),
    project(-floorX * 1.02, plinthH - 0.14,  floorZ * 1.02),
  ];
  drawPoly(sh, 'rgba(139, 92, 246, 0.20)', null);

  drawPoly(plinthFront, '#2E2347', '#8B5CF6', 0.85);
  drawPoly(plinthRight, '#1F1733', '#6366F1', 0.85);
  drawPoly(plinthLeft,  '#3D2D5C', '#A78BFA', 0.85);
  drawPoly(plinthTop,   'rgba(19, 15, 32, 0.94)', 'rgba(251, 191, 36, 0.62)', 1.3);

  // Subtle aurora-gold floor grid lines
  ctx.strokeStyle = 'rgba(251, 191, 36, 0.18)';
  ctx.lineWidth = 0.8;
  for (let gz = -1; gz <= 1; gz += 0.5) {{
    const a = project(-floorX, 0, gz);
    const b = project( floorX, 0, gz);
    ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(b.sx, b.sy); ctx.stroke();
  }}
  for (let i = 0; i < count; i++) {{
    const cx = -totalSpan * 0.5 + i * spacing;
    const a = project(cx, 0, -floorZ);
    const b = project(cx, 0,  floorZ);
    ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(b.sx, b.sy); ctx.stroke();
  }}

  // Collect all drawable 3D faces for painter's sort
  const faces = [];
  const labelAnchors = [];
  const missingRings = [];
  hitRegions = [];

  for (let i = 0; i < count; i++) {{
    const d = DATA[i];
    const cx = -totalSpan * 0.5 + i * spacing;
    const tH = Math.max(0.06, (d.target / 100) * maxH * grow);
    const sH = (d.sample / 100) * maxH * grow;
    const isHover = i === hoverIdx;
    const pal = COLORS[d.status] || COLORS.OK;

    // Ground contact shadows
    const gShadow = [
      project(cx - hw * 1.15, 0.005, zSample - hd * 1.15),
      project(cx + hw * 1.15, 0.005, zSample - hd * 1.15),
      project(cx + hw * 1.15, 0.005, zSample + hd * 1.15),
      project(cx - hw * 1.15, 0.005, zSample + hd * 1.15),
    ];
    if (d.sample > 0) {{
      drawPoly(gShadow, isHover ? pal.glow : 'rgba(15, 23, 42, 0.14)', null);
    }}

    // Missing radar warning double-ring on the floor!
    if (d.status === 'Missing') {{
      missingRings.push({{ cx, cz: zSample, r: Math.max(hw, hd) * (1.1 + pulse * 0.55), alpha: 0.85 - pulse * 0.45 }});
      const p2 = (pulse + 0.5) % 1;
      missingRings.push({{ cx, cz: zSample, r: Math.max(hw, hd) * (1.1 + p2 * 0.95), alpha: 0.62 - p2 * 0.52 }});
    }}

    // Ghost Target pillar (translucent champagne-gold glass)
    const ghostPal = {{
      top:   isHover ? 'rgba(255,232,154,0.38)' : 'rgba(245,197,66,0.22)',
      left:  isHover ? 'rgba(245,197,66,0.22)'  : 'rgba(245,197,66,0.12)',
      right: isHover ? 'rgba(212,155,39,0.26)'  : 'rgba(212,155,39,0.15)',
    }};
    getBoxFaces(cx, zTarget, hw * 0.96, hd * 0.96, tH, ghostPal, 1, true).forEach(f => faces.push(f));

    // Solid Sample pillar
    if (sH > 0.02) {{
      const sFaces = getBoxFaces(cx, zSample, hw, hd, sH, pal, isHover ? 1.0 : 0.95, false);
      sFaces.forEach(f => faces.push(f));
    }}

    // Track hover hit region across both pillars
    const topT = project(cx, tH, zTarget);
    const topS = project(cx, Math.max(sH, 0.12), zSample);
    const bot  = project(cx, 0, 0.05);
    const minX = Math.min(topT.sx, topS.sx, bot.sx) - 24;
    const maxX = Math.max(topT.sx, topS.sx, bot.sx) + 24;
    const minY = Math.min(topT.sy, topS.sy) - 22;
    const maxY = bot.sy + 28;
    hitRegions.push({{ idx: i, minX, maxX, minY, maxY, anchor: topS, d }});

    // Floating value + group label anchors
    labelAnchors.push({{
      d, isHover, pal,
      topSample: project(cx, Math.max(sH, 0.08) + 0.24, zSample),
      baseFront: project(cx, -0.05, floorZ + 0.14),
    }});
  }}

  // Draw pulsing red blind-spot rings directly on floor before pillars
  for (const ring of missingRings) {{
    ctx.save();
    ctx.beginPath();
    const steps = 32;
    for (let k = 0; k <= steps; k++) {{
      const a = (k / steps) * Math.PI * 2;
      const pt = project(ring.cx + Math.cos(a) * ring.r, 0.02, ring.cz + Math.sin(a) * ring.r);
      if (k === 0) ctx.moveTo(pt.sx, pt.sy);
      else ctx.lineTo(pt.sx, pt.sy);
    }}
    ctx.strokeStyle = `rgba(220, 38, 38, ${{ring.alpha.toFixed(2)}})`;
    ctx.lineWidth = 2.4;
    ctx.setLineDash([5, 4]);
    ctx.stroke();
    ctx.restore();
  }}

  // Painter's depth sort (furthest first)
  faces.sort((a, b) => b.depth - a.depth);
  for (const f of faces) {{
    ctx.save();
    ctx.globalAlpha = f.alpha;
    if (f.isGhost) {{
      drawPoly(f.pts, f.fill, 'rgba(245, 197, 66, 0.50)', 0.9);
    }} else {{
      const stroke = f.kind === 'top' ? 'rgba(255,255,255,0.50)' : 'rgba(255,255,255,0.14)';
      drawPoly(f.pts, f.fill, stroke, 0.8);
    }}
    ctx.restore();
  }}

  // Crisp floating value badges & base labels
  ctx.textAlign = 'center';
  for (const la of labelAnchors) {{
    const valTxt = la.d.status === 'Missing' ? '0% ⚠' : `${{la.d.sample.toFixed(0)}}%`;
    ctx.font = la.isHover ? '700 12px "Outfit", sans-serif' : '600 11px "Outfit", sans-serif';
    ctx.fillStyle = la.d.status === 'Missing' ? '#FDA4AF' : (la.d.status === 'Underrepresented' ? '#FDE68A' : '#6EE7B7');
    ctx.fillText(valTxt, la.topSample.sx, la.topSample.sy);

    ctx.font = la.isHover ? '700 11.5px "DM Sans", sans-serif' : '600 10.5px "DM Sans", sans-serif';
    ctx.fillStyle = la.isHover ? '#FFE89A' : '#F8F3E6';
    ctx.fillText(la.d.short, la.baseFront.sx, la.baseFront.sy + 6);
    ctx.font = '500 9.5px "DM Sans", sans-serif';
    ctx.fillStyle = '#C8B078';
    ctx.fillText(la.d.dim, la.baseFront.sx, la.baseFront.sy + 18);
  }}

  // Hover detection
  let found = -1;
  if (!dragging && pointerX >= 0) {{
    for (const hr of hitRegions) {{
      if (pointerX >= hr.minX && pointerX <= hr.maxX && pointerY >= hr.minY && pointerY <= hr.maxY) {{
        found = hr.idx;
        break;
      }}
    }}
  }}
  hoverIdx = found;

  if (found >= 0) {{
    const hr = hitRegions[found];
    const d = hr.d;
    const pal = COLORS[d.status] || COLORS.OK;
    const sign = d.gap >= 0 ? '+' : '';
    const escHtml = s => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
    const stLabel = (UI.status_map && UI.status_map[d.status]) || d.status;
    tt.innerHTML =
      `<div class="tt-title">${{escHtml(d.label)}}</div>` +
      `<div class="tt-row"><span>${{escHtml(UI.tt_target)}}</span><b>${{d.target.toFixed(1)}}%</b></div>` +
      `<div class="tt-row"><span>${{escHtml(UI.tt_sample)}}</span><b>${{d.sample.toFixed(1)}}% (${{d.count}}/${{d.n}})</b></div>` +
      `<div class="tt-row"><span>${{escHtml(UI.tt_gap)}}</span><b>${{sign}}${{d.gap.toFixed(1)}} pp</b></div>` +
      `<span class="tt-badge" style="background:${{pal.badgeBg}};color:${{pal.badgeInk}}">${{escHtml(stLabel)}}</span>`;
    const tx = Math.max(96, Math.min(width - 96, hr.anchor.sx));
    const ty = Math.max(106, hr.anchor.sy - 14);
    tt.style.left = tx + 'px';
    tt.style.top = ty + 'px';
    tt.style.opacity = '1';
  }} else {{
    tt.style.opacity = '0';
  }}

  requestAnimationFrame(render);
}}

resize();
if (window.ResizeObserver) {{
  new ResizeObserver(resize).observe(stage);
}} else {{
  window.addEventListener('resize', resize);
}}
requestAnimationFrame(render);
</script>
</body>
</html>
"""
