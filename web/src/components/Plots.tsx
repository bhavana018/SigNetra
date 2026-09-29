import React, { useEffect, useRef, useState } from 'react';
import { tokens } from '../theme';
import { mono } from '../api';
import type { Plots } from '../api';

// Dark-to-green colour map (matches the signal-green design)
function colour(v: number): [number, number, number] {
  const t = v / 255;
  if (t < 0.5) return [Math.round(10 + 20 * t), Math.round(14 + 120 * t), Math.round(20 + 90 * t)];
  const u = (t - 0.5) * 2;
  return [Math.round(20 + 200 * u), Math.round(74 + 181 * u), Math.round(65 + 110 * u)];
}

interface Cursor { f: number; t: number }

export const Waterfall: React.FC<{ data: Plots['waterfall']; height?: number; box?: { f_lo: number; f_hi: number }; cursors?: boolean }> = ({ data, height = 260, box, cursors = false }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [a, setA] = useState<Cursor | null>(null);
  const [b, setB] = useState<Cursor | null>(null);
  const rows = data.rows;
  const W = rows[0]?.length ?? 1;
  const H = rows.length;
  useEffect(() => {
    const c = ref.current;
    if (!c) return;
    c.width = W; c.height = H;
    const ctx = c.getContext('2d');
    if (!ctx) return;
    const img = ctx.createImageData(W, H);
    rows.forEach((row, y) => row.forEach((v, x) => {
      const [r, g, bl] = colour(v);
      const i = (y * W + x) * 4;
      img.data[i] = r; img.data[i + 1] = g; img.data[i + 2] = bl; img.data[i + 3] = 255;
    }));
    ctx.putImageData(img, 0, 0);
  }, [rows, W, H]);
  const [f0, f1] = data.f_hz;
  const [t0, t1] = data.t_s;
  const toX = (f: number) => ((f - f0) / (f1 - f0)) * 100;
  const pick = (e: React.MouseEvent<HTMLDivElement>) => {
    if (!cursors) return;
    const r = e.currentTarget.getBoundingClientRect();
    const cur = { f: f0 + ((e.clientX - r.left) / r.width) * (f1 - f0), t: t0 + ((e.clientY - r.top) / r.height) * (t1 - t0) };
    if (e.shiftKey) setB(cur); else setA(cur);
  };
  return (
    <div>
      <div onClick={pick} style={{ position: 'relative', height, borderRadius: 10, overflow: 'hidden', border: `1px solid ${tokens.border}`, cursor: cursors ? 'crosshair' : 'default' }}>
        <canvas ref={ref} style={{ width: '100%', height: '100%', imageRendering: 'pixelated', display: 'block' }} />
        {box && (
          <div style={{ position: 'absolute', top: 0, bottom: 0, left: `${toX(box.f_lo)}%`, width: `${toX(box.f_hi) - toX(box.f_lo)}%`, border: `1.5px solid ${tokens.accent}`, boxShadow: tokens.glowSoft, pointerEvents: 'none' }}>
            <span style={{ position: 'absolute', top: 4, left: 4, fontFamily: mono, fontSize: 10, color: tokens.accent, background: 'rgba(0,0,0,.6)', padding: '1px 4px', borderRadius: 4 }}>S1</span>
          </div>
        )}
        {[a, b].map((c, i) => c && (
          <div key={i} style={{ position: 'absolute', top: 0, bottom: 0, left: `${toX(c.f)}%`, borderLeft: `1px dashed ${i ? tokens.conflict : tokens.estimated}`, pointerEvents: 'none' }} />
        ))}
      </div>
      <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: mono, fontSize: 10.5, color: tokens.muted, marginTop: 4 }}>
        <span>{f0.toFixed(0)} Hz</span>
        {cursors ? (
          <span>
            {a ? `A ${a.f.toFixed(1)} Hz @ ${a.t.toFixed(2)} s` : 'click = cursor A, shift+click = cursor B'}
            {a && b ? `   B ${b.f.toFixed(1)} Hz   Δf ${(b.f - a.f).toFixed(1)} Hz   Δt ${(b.t - a.t).toFixed(3)} s` : ''}
          </span>
        ) : <span>time ↓ {t0.toFixed(0)}–{t1.toFixed(0)} s · offset from tuned centre</span>}
        <span>{f1.toFixed(0)} Hz</span>
      </div>
    </div>
  );
};

export const Spectrum: React.FC<{ data: Plots['spectrum']; height?: number; mark?: [number, number] }> = ({ data, height = 160, mark }) => {
  const { f_hz, db } = data;
  const fmin = f_hz[0], fmax = f_hz[f_hz.length - 1];
  const lo = Math.min(...db), hi = Math.max(...db);
  const pts = f_hz.map((f, i) => `${((f - fmin) / (fmax - fmin)) * 1000},${(1 - (db[i] - lo) / (hi - lo + 1e-9)) * 300}`).join(' ');
  return (
    <div>
      <svg viewBox="0 0 1000 300" preserveAspectRatio="none" style={{ width: '100%', height, background: tokens.plotBg, borderRadius: 10, border: `1px solid ${tokens.border}` }}>
        {mark && <rect x={((mark[0] - fmin) / (fmax - fmin)) * 1000} width={Math.max(2, ((mark[1] - mark[0]) / (fmax - fmin)) * 1000)} y={0} height={300} fill={tokens.accentSoft} />}
        <polyline points={pts} fill="none" stroke={tokens.accent} strokeWidth={1.4} vectorEffect="non-scaling-stroke" />
      </svg>
      <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: mono, fontSize: 10.5, color: tokens.muted, marginTop: 4 }}>
        <span>{fmin.toFixed(0)} Hz</span><span>Welch PSD · {lo.toFixed(0)} to {hi.toFixed(0)} dB</span><span>{fmax.toFixed(0)} Hz</span>
      </div>
    </div>
  );
};

export const Histogram: React.FC<{ data: Plots['tone_histogram']; height?: number }> = ({ data, height = 140 }) => {
  const max = Math.max(...data.count, 1);
  const w = 1000 / data.count.length;
  return (
    <div>
      <svg viewBox="0 0 1000 200" preserveAspectRatio="none" style={{ width: '100%', height, background: tokens.plotBg, borderRadius: 10, border: `1px solid ${tokens.border}` }}>
        {data.count.map((c, i) => <rect key={i} x={i * w} width={w * 0.9} y={200 - (c / max) * 190} height={(c / max) * 190} fill={tokens.accent} opacity={0.85} />)}
      </svg>
      <div style={{ fontFamily: mono, fontSize: 10.5, color: tokens.muted, marginTop: 4 }}>Discriminator histogram · {data.unit} · two peaks = two tones</div>
    </div>
  );
};

export const Eye: React.FC<{ data: Plots['eye']; height?: number }> = ({ data, height = 180 }) => (
  <div>
    <svg viewBox="0 0 640 240" preserveAspectRatio="none" style={{ width: '100%', height, background: tokens.plotBg, borderRadius: 10, border: `1px solid ${tokens.border}` }}>
      {data.traces.map((tr, k) => (
        <polyline key={k} fill="none" stroke={tokens.accent} strokeOpacity={0.07} strokeWidth={1}
          points={tr.map((v, i) => `${(i / (tr.length - 1)) * 640},${120 - Math.max(-2, Math.min(2, v)) * 55}`).join(' ')} />
      ))}
    </svg>
    <div style={{ fontFamily: mono, fontSize: 10.5, color: tokens.muted, marginTop: 4 }}>Eye · {data.traces.length} traces × {data.symbols} symbols · open eye = clean bit decisions</div>
  </div>
);
