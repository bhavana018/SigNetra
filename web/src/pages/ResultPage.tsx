import React, { useEffect, useState } from 'react';
import { tokens } from '../theme';
import { StatusChip } from '../components/StatusChip';
import { Waterfall, Spectrum, Histogram, Eye } from '../components/Plots';
import { api, mono, fmtParam } from '../api';
import type { AnalysisResult, AuditEvent, Param, Plots } from '../api';
import { linkBtn } from './AnalysingPage';

type Tab = 'summary' | 'evidence' | 'expert';

const LABELS: Record<string, string> = {
  sample_rate: 'Sample rate', centre_offset: 'Centre offset', shift: 'Tone shift', baud: 'Symbol rate',
  snr_inband: 'SNR (in-band)', snr_fullband: 'SNR (full band)', modulation: 'Modulation', polarity: 'Polarity',
};
const ORDER = ['modulation', 'baud', 'shift', 'centre_offset', 'snr_inband', 'snr_fullband', 'sample_rate', 'polarity'];

const card: React.CSSProperties = { background: tokens.panel, border: `1px solid ${tokens.border}`, borderRadius: 14, padding: 16 };
const cap: React.CSSProperties = { fontFamily: mono, fontSize: 11, letterSpacing: '0.12em', textTransform: 'uppercase', color: tokens.muted };

export const ResultPage: React.FC<{ jobId: string; tab: Tab; onTab: (t: Tab) => void; onHome: () => void }> = ({ jobId, tab, onTab, onHome }) => {
  const [res, setRes] = useState<AnalysisResult | null>(null);
  const [plots, setPlots] = useState<Plots | null>(null);
  const [audit, setAudit] = useState<AuditEvent[]>([]);
  const [err, setErr] = useState<string | null>(null);
  const [sel, setSel] = useState<string>('baud');

  useEffect(() => {
    api.result(jobId).then((r) => {
      setRes(r);
      if (r.provenance.case_id) api.audit(r.provenance.case_id).then(setAudit).catch(() => setAudit([]));
    }).catch(() => setErr('Result not found.'));
    api.plots(jobId).then(setPlots).catch(() => setPlots(null));
  }, [jobId]);

  if (err) return <div style={{ color: tokens.bad, fontFamily: mono }}>{err} <button style={linkBtn} onClick={onHome}>← Home</button></div>;
  if (!res) return <div style={{ color: tokens.muted, fontFamily: mono }}>Loading result…</div>;

  const sig = res.signals[0];
  const v = sig.verification;
  const status = v.tier === 'HARD' && v.passed ? 'VERIFIED' : v.tier === 'SOFT' && v.passed ? 'CONSISTENT' : 'UNKNOWN';
  const params = ORDER.filter((k) => sig.params[k]).map((k) => sig.params[k]);
  const p = res.provenance;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 14, flexWrap: 'wrap' }}>
        <button onClick={onHome} style={linkBtn}>← Home</button>
        <h2 style={{ margin: 0, fontSize: 24, fontWeight: 600 }}>{p.file_name}</h2>
        <span style={{ fontFamily: mono, fontSize: 12, color: tokens.muted }}>SHA-256 {p.file_sha256.slice(0, 16)}… · {p.case_id} · {p.analyst}</span>
        <span style={{ flexGrow: 1 }} />
        {(['summary', 'evidence', 'expert'] as Tab[]).map((t) => (
          <button key={t} onClick={() => onTab(t)} style={{ background: tab === t ? tokens.panel2 : 'transparent', color: tab === t ? tokens.text : tokens.muted, border: `1px solid ${tab === t ? tokens.border2 : 'transparent'}`, borderRadius: 8, padding: '6px 12px', cursor: 'pointer', fontSize: 13, textTransform: 'capitalize' }}>{t}</button>
        ))}
        <a href={`/api/results/${jobId}`} download={`${p.file_name}.signetra.json`} style={{ ...linkBtn, textDecoration: 'none', border: `1px solid ${tokens.border2}`, borderRadius: 8, padding: '6px 12px' }}>Export JSON</a>
      </div>

      {/* Mode banner */}
      <div style={{ ...card, display: 'flex', alignItems: 'center', gap: 18, boxShadow: v.passed ? tokens.glowSoft : 'none' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
          <span style={cap}>Signal S1 · mode</span>
          <span style={{ fontSize: 22, fontWeight: 600 }}>{sig.mode?.label ?? 'No confirmed mode'}</span>
        </div>
        <StatusChip status={status} check={v.passed ? v.tier : undefined} />
        <span style={{ fontFamily: mono, fontSize: 12, color: tokens.muted, flex: 1 }}>
          {v.check} — {v.detail} (threshold {v.threshold})
          {v.why_not_hard ? <><br />Why not VERIFIED: {v.why_not_hard}</> : null}
        </span>
      </div>

      {tab === 'summary' && (
        <>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, minmax(0,1fr))', gap: 12 }}>
            {params.map((prm) => <FactCard key={prm.name} p={prm} onClick={() => { setSel(prm.name); onTab('evidence'); }} />)}
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1.1fr 1fr', gap: 16 }}>
            <div style={card}>
              <div style={{ ...cap, marginBottom: 10 }}>Decoded payload · ITA2 text</div>
              <pre style={{ margin: 0, fontFamily: mono, fontSize: 12.5, lineHeight: 1.5, whiteSpace: 'pre-wrap', maxHeight: 340, overflow: 'auto', color: tokens.text }}>{sig.text ?? '— nothing decoded —'}</pre>
            </div>
            <div style={card}>
              <div style={{ ...cap, marginBottom: 10 }}>Waterfall around S1</div>
              {plots ? <Waterfall data={plots.waterfall} box={sig.box} height={320} /> : <span style={{ color: tokens.muted }}>plots unavailable</span>}
            </div>
          </div>
          <Provenance res={res} />
        </>
      )}

      {tab === 'evidence' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1.5fr 1fr', gap: 16 }}>
          <div style={{ ...card, padding: 0, overflow: 'hidden' }}>
            <div style={{ display: 'grid', gridTemplateColumns: '1.1fr 1.2fr 0.5fr 2fr 1fr', gap: 10, padding: '10px 16px', borderBottom: `1px solid ${tokens.border}`, ...cap }}>
              <span>Parameter</span><span>Value</span><span>n</span><span>Method</span><span>Status</span>
            </div>
            {params.map((prm) => (
              <div key={prm.name} onClick={() => setSel(prm.name)} style={{ cursor: 'pointer', display: 'grid', gridTemplateColumns: '1.1fr 1.2fr 0.5fr 2fr 1fr', gap: 10, padding: '10px 16px', borderBottom: `1px solid ${tokens.border}`, fontSize: 12.5, background: sel === prm.name ? tokens.panel2 : 'transparent' }}>
                <span>{LABELS[prm.name] ?? prm.name}</span>
                <span style={{ fontFamily: mono }}>{fmtParam(prm)} {prm.unit ?? ''}</span>
                <span style={{ fontFamily: mono, color: tokens.muted }}>{prm.uncertainty?.n ?? '—'}</span>
                <span style={{ color: tokens.muted }}>{prm.method}</span>
                <span><StatusChip status={prm.status} /></span>
              </div>
            ))}
            <div style={{ padding: '12px 16px' }}>
              <div style={{ ...cap, marginBottom: 6 }}>Invariants</div>
              {res.invariants.map((i) => (
                <div key={i.name} style={{ fontFamily: mono, fontSize: 12, color: i.passed ? tokens.verified : tokens.bad }}>{i.passed ? '✓' : '✗'} {i.detail}</div>
              ))}
            </div>
          </div>
          {sig.params[sel] && <EvidencePanel p={sig.params[sel]} plots={plots} box={sig.box} />}
        </div>
      )}

      {tab === 'expert' && plots && (
        <div style={{ display: 'grid', gridTemplateColumns: '220px 1fr', gap: 16 }}>
          <div style={{ ...card, padding: 12 }}>
            <div style={{ ...cap, marginBottom: 8 }}>Pipeline</div>
            {(plots.steps ?? []).map((s) => (
              <div key={s.step} style={{ padding: '6px 0', borderBottom: `1px solid ${tokens.border}`, fontSize: 12 }}>
                <div><span style={{ color: tokens.accent }}>✓</span> {s.step}. {s.name}</div>
                <div style={{ fontFamily: mono, fontSize: 10.5, color: tokens.muted }}>{s.key}</div>
              </div>
            ))}
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            <div style={card}><div style={{ ...cap, marginBottom: 8 }}>Waterfall · cursors A/B</div><Waterfall data={plots.waterfall} box={sig.box} height={300} cursors /></div>
            <div style={card}><div style={{ ...cap, marginBottom: 8 }}>Spectrum (whole recording)</div><Spectrum data={plots.spectrum} mark={[sig.box.f_lo, sig.box.f_hi]} /></div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 14 }}>
              <div style={card}><div style={{ ...cap, marginBottom: 8 }}>Eye diagram</div><Eye data={plots.eye} /></div>
              <div style={card}><div style={{ ...cap, marginBottom: 8 }}>Tone histogram</div><Histogram data={plots.tone_histogram} /></div>
            </div>
            <div style={card}>
              <div style={{ ...cap, marginBottom: 8 }}>Hypotheses</div>
              {sig.hypotheses.map((h, i) => <div key={i} style={{ fontFamily: mono, fontSize: 12 }}>{h.passed ? '✓' : '✗'} {h.desc} — statistic {h.statistic} vs {h.baseline}</div>)}
            </div>
            <div style={card}>
              <div style={{ ...cap, marginBottom: 8 }}>Audit log · case {p.case_id} (append-only)</div>
              {audit.slice(-12).reverse().map((e, i) => (
                <div key={i} style={{ fontFamily: mono, fontSize: 11.5, color: tokens.muted, padding: '3px 0' }}>
                  {e.timestamp.replace('T', ' ').slice(0, 19)} · {e.event_type} · {e.analyst} · {String((e.details as Record<string, unknown>).file_name ?? (e.details as Record<string, unknown>).file_sha256 ?? '').slice(0, 40)}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

const FactCard: React.FC<{ p: Param; onClick: () => void }> = ({ p, onClick }) => (
  <div onClick={onClick} style={{ ...card, cursor: 'pointer', display: 'flex', flexDirection: 'column', gap: 6 }}>
    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
      <span style={cap}>{LABELS[p.name] ?? p.name}</span><StatusChip status={p.status} />
    </div>
    <span style={{ fontFamily: mono, fontSize: 18, color: tokens.text }}>{fmtParam(p)} <span style={{ fontSize: 12, color: tokens.muted }}>{p.unit ?? ''}</span></span>
    <span style={{ fontSize: 11.5, color: tokens.muted }}>{p.basis}</span>
  </div>
);

const EvidencePanel: React.FC<{ p: Param; plots: Plots | null; box: { f_lo: number; f_hi: number } }> = ({ p, plots, box }) => {
  const pm = p.uncertainty?.plus_minus;
  const num = typeof p.value === 'number' ? p.value : null;
  return (
    <div style={{ ...card, display: 'flex', flexDirection: 'column', gap: 10 }}>
      <span style={cap}>{LABELS[p.name] ?? p.name}</span>
      <span style={{ fontFamily: mono, fontSize: 22 }}>{fmtParam(p)} {p.unit ?? ''}</span>
      {num !== null && pm ? (
        <span style={{ fontFamily: mono, fontSize: 12, color: tokens.muted }}>95% interval ≈ {(num - 1.96 * pm).toFixed(4)} … {(num + 1.96 * pm).toFixed(4)} {p.unit ?? ''} (n = {p.uncertainty?.n ?? '—'})</span>
      ) : null}
      <div style={{ fontSize: 12.5 }}><b>Method.</b> {p.method}</div>
      <div style={{ fontSize: 12.5 }}><b>Basis.</b> {p.basis}</div>
      {p.uncertainty?.note && <div style={{ fontSize: 12.5 }}><b>Uncertainty.</b> {p.uncertainty.note}</div>}
      <div style={{ fontSize: 12.5 }}><b>Source.</b> {p.source}</div>
      {p.evidence.map((e, i) => <div key={i} style={{ fontFamily: mono, fontSize: 12 }}>{e.label}: {String(e.value)}</div>)}
      {plots && (p.name === 'shift' || p.name === 'polarity' || p.name === 'modulation') && <Histogram data={plots.tone_histogram} />}
      {plots && p.name === 'baud' && <Eye data={plots.eye} />}
      {plots && (p.name.startsWith('snr') || p.name === 'centre_offset' || p.name === 'sample_rate') && <Spectrum data={plots.spectrum} mark={[box.f_lo, box.f_hi]} />}
    </div>
  );
};

const Provenance: React.FC<{ res: AnalysisResult }> = ({ res }) => {
  const p = res.provenance;
  const items: [string, string][] = [
    ['SHA-256', p.file_sha256], ['Engine', p.engine_version], ['Config', p.config_sha256.slice(0, 12)],
    ['Model', p.model_sha256 || 'none'], ['Seed', String(p.seed)], ['Analyst', p.analyst],
    ['Started', p.started_at.replace('T', ' ').slice(0, 19) + ' UTC'], ['Runtime', `${res.runtime_ms.total ?? '—'} ms`],
  ];
  return (
    <div style={{ ...card, display: 'flex', flexWrap: 'wrap', gap: '8px 22px' }}>
      <span style={{ ...cap, width: '100%' }}>Provenance · chain of custody</span>
      {items.map(([k, val]) => <span key={k} style={{ fontFamily: mono, fontSize: 11.5 }}><span style={{ color: tokens.muted }}>{k} </span>{val}</span>)}
    </div>
  );
};
