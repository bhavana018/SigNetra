import React, { useEffect, useState } from 'react';
import { tokens } from '../theme';
import { api, mono } from '../api';
import type { Job } from '../api';

export const AnalysingPage: React.FC<{ jobId: string; onDone: (id: string) => void; onHome: () => void }> = ({ jobId, onDone, onHome }) => {
  const [job, setJob] = useState<Job | null>(null);
  const [err, setErr] = useState<string | null>(null);
  useEffect(() => {
    let alive = true;
    const tick = async () => {
      try {
        const j = await api.job(jobId);
        if (!alive) return;
        setJob(j);
        if (j.status === 'done') { window.setTimeout(() => alive && onDone(jobId), 900); return; }
        if (j.status === 'error') return;
      } catch { if (alive) setErr('Job not found on this server (the queue is kept in memory; restart clears it).'); return; }
      window.setTimeout(tick, 300);
    };
    tick();
    return () => { alive = false; };
  }, [jobId, onDone]);

  const n = job?.steps.length ?? 0;
  const total = job?.total_steps ?? 9;
  const pct = job?.status === 'done' ? 100 : Math.round((n / total) * 100);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 14 }}>
        <button onClick={onHome} style={linkBtn}>← Home</button>
        <h2 style={{ margin: 0, fontSize: 26, fontWeight: 600 }}>Analysing</h2>
        <span style={{ fontFamily: mono, color: tokens.muted, fontSize: 13 }}>{job?.name ?? jobId}</span>
      </div>
      {err && <div style={{ color: tokens.bad, fontFamily: mono }}>{err}</div>}
      <div style={{ background: tokens.panel, border: `1px solid ${tokens.border}`, borderRadius: 14, padding: 18 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: mono, fontSize: 12, color: tokens.muted, marginBottom: 8 }}>
          <span>{(job?.status ?? 'queued').toUpperCase()}</span><span>{pct}%</span>
        </div>
        <div style={{ height: 8, background: tokens.panel2, borderRadius: 6, overflow: 'hidden' }}>
          <div style={{ width: `${pct}%`, height: '100%', background: job?.status === 'error' ? tokens.bad : tokens.accent, boxShadow: tokens.glowSoft, transition: 'width .3s' }} />
        </div>
      </div>
      <div style={{ display: 'grid', gridTemplateColumns: '1.3fr 1fr', gap: 16 }}>
        <div style={{ background: tokens.panel, border: `1px solid ${tokens.border}`, borderRadius: 14, overflow: 'hidden' }}>
          {(job?.steps ?? []).map((s) => (
            <div key={s.step} style={{ display: 'grid', gridTemplateColumns: '28px 150px 1fr 60px', gap: 10, padding: '10px 16px', borderBottom: `1px solid ${tokens.border}`, fontSize: 13 }}>
              <span style={{ color: tokens.accent }}>✓</span>
              <span>{s.name}</span>
              <span style={{ fontFamily: mono, color: tokens.text }}>{s.key}</span>
              <span style={{ fontFamily: mono, color: tokens.muted, textAlign: 'right' }}>{s.ms} ms</span>
            </div>
          ))}
          {job && job.status !== 'done' && job.status !== 'error' && (
            <div style={{ padding: '10px 16px', color: tokens.muted, fontFamily: mono, fontSize: 12 }}>working…</div>
          )}
        </div>
        <div style={{ background: tokens.plotBg, border: `1px solid ${tokens.border}`, borderRadius: 14, padding: 14, fontFamily: mono, fontSize: 11.5, color: tokens.muted, minHeight: 200 }}>
          <div style={{ color: tokens.text, marginBottom: 8, letterSpacing: '.12em' }}>RUN LOG</div>
          {(job?.log ?? []).map((l, i) => <div key={i} style={{ color: l.startsWith('error') ? tokens.bad : tokens.muted }}>{l}</div>)}
          {job?.status === 'error' && <div style={{ color: tokens.bad, marginTop: 8 }}>Analysis stopped: {job.error}</div>}
        </div>
      </div>
    </div>
  );
};

export const linkBtn: React.CSSProperties = { background: 'transparent', border: 'none', color: tokens.accent, cursor: 'pointer', fontSize: 13, padding: 0 };
