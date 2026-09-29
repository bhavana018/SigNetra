// SigNetra — API types and fetch helpers. Every value on screen comes from here.
import type { StatusTier } from './components/StatusChip';

export interface Uncertainty { plus_minus: number | null; n: number | null; note: string | null }
export interface Evidence { label: string; value: unknown }
export interface Param {
  name: string; value: number | string | boolean; unit: string | null;
  uncertainty: Uncertainty | null; source: string; method: string; basis: string;
  status: StatusTier; evidence: Evidence[];
}
export interface Verification {
  tier: 'HARD' | 'SOFT' | 'NONE'; check: string; passed: boolean; metric: number;
  threshold: number; detail: string; why_not_hard: string | null;
}
export interface SignalResult {
  signal_id: string; box: { f_lo: number; f_hi: number; t0: number; t1: number };
  mode: { label: string; profile: string; match_score: number } | null;
  params: Record<string, Param>;
  hypotheses: { desc: string; statistic: number | null; baseline: number | null; passed: boolean }[];
  text: string | null; verification: Verification;
}
export interface AnalysisResult {
  provenance: {
    file_sha256: string; file_name: string; file_size: number; engine_version: string;
    config_sha256: string; model_sha256: string; analyst: string; case_id: string | null;
    started_at: string; finished_at: string; seed: number;
  };
  file: { format_selected: string; header_info: Record<string, unknown> };
  signals: SignalResult[];
  invariants: { name: string; passed: boolean; detail: string }[];
  runtime_ms: Record<string, number>;
}
export interface Plots {
  spectrum: { f_hz: number[]; db: number[] };
  waterfall: { f_hz: [number, number]; t_s: [number, number]; db_range: [number, number]; rows: number[][] };
  tone_histogram: { x: number[]; count: number[]; unit: string };
  eye: { traces: number[][]; symbols: number };
  steps?: { step: number; name: string; key: string; ms: number }[];
}
export interface Job {
  job_id: string; name: string; case_id: string; analyst: string;
  status: 'queued' | 'running' | 'done' | 'error';
  steps: { step: number; name: string; key: string; ms: number }[];
  log: string[]; total_steps: number; error?: string;
}
export interface AuditEvent { timestamp: string; event_type: string; analyst: string; details: Record<string, unknown> }

async function get<T>(url: string): Promise<T> {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${r.status}`);
  return r.json() as Promise<T>;
}
export const api = {
  job: (id: string) => get<Job>(`/api/jobs/${id}`),
  result: (id: string) => get<AnalysisResult>(`/api/results/${id}`),
  plots: (id: string) => get<Plots>(`/api/results/${id}/plots`),
  audit: (caseId: string) => get<AuditEvent[]>(`/api/audit/${encodeURIComponent(caseId)}`),
};

export const mono = "'JetBrains Mono', ui-monospace, monospace";

export function fmtParam(p: Param): string {
  if (typeof p.value !== 'number') return String(p.value);
  const pm = p.uncertainty?.plus_minus;
  const digits = pm && pm > 0 ? Math.max(0, Math.min(4, -Math.floor(Math.log10(pm)) + 1)) : 2;
  const v = p.value.toFixed(digits);
  return pm && pm > 0 ? `${v} ± ${pm.toFixed(digits)}` : v;
}
