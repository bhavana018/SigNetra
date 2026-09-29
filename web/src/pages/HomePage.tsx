import React, { useEffect, useState } from 'react';
import { tokens } from '../theme';
import { StatusChip, type StatusTier } from '../components/StatusChip';

interface QueueItem {
  job_id: string;
  name: string;
  status: 'queued' | 'running' | 'done' | 'error';
  steps: { step: number; name: string; key: string }[];
  total_steps: number;
  error?: string;
}

interface GallerySample {
  category: 'real' | 'synthetic';
  file_name: string;
  title: string;
  frequency?: number;
  receiver?: string;
  date?: string;
  notes?: string;
  label?: string;
  utc_start?: string;
}

interface HistoryItem {
  job_id: string;
  file_name: string;
  sha256: string;
  case_id: string;
  mode: string;
  status: StatusTier;
  check?: string;
  timestamp: string;
}

interface SystemInfo {
  engine_version: string;
  offline: boolean;
  bind_host: string;
  config_sha256: string;
  model_sha256: string;
  model_hash_valid: boolean;
  catalogue: {
    modulations: number;
    interleavers: number;
    fec_codes: number;
    sync_words: number;
  };
  classification_marking: string;
}

interface HomePageProps {
  onJob: (jobId: string) => void;
  onOpen: (jobId: string) => void;
}

export const HomePage: React.FC<HomePageProps> = ({ onJob, onOpen }) => {
  const [caseId, setCaseId] = useState('CASE-SIH26147');
  const [analyst, setAnalyst] = useState('NTRO Analyst');
  const [detectAllSignals, setDetectAllSignals] = useState(true);
  const [paramsOnly, setParamsOnly] = useState(false);

  // Dynamic state loaded strictly from API
  const [systemInfo, setSystemInfo] = useState<SystemInfo | null>(null);
  const [queue, setQueue] = useState<QueueItem[]>([]);
  const [gallery, setGallery] = useState<GallerySample[]>([]);
  const [history, setHistory] = useState<HistoryItem[]>([]);

  useEffect(() => {
    // Fetch system info
    fetch('/api/system')
      .then((res) => (res.ok ? res.json() : null))
      .then((data: SystemInfo | null) => {
        if (data) setSystemInfo(data);
      })
      .catch(() => setSystemInfo(null)); // no invented fallback values

    const loadQueue = () =>
      fetch('/api/queue')
        .then((res) => (res.ok ? res.json() : []))
        .then((data: QueueItem[]) => setQueue(data))
        .catch(() => setQueue([]));
    loadQueue();
    const timer = window.setInterval(loadQueue, 1500);

    // Fetch gallery samples actually present on disk
    fetch('/api/gallery')
      .then((res) => (res.ok ? res.json() : []))
      .then((data: GallerySample[]) => setGallery(data))
      .catch(() => setGallery([]));

    // Fetch past analyses
    fetch('/api/history')
      .then((res) => (res.ok ? res.json() : []))
      .then((data: HistoryItem[]) => setHistory(data))
      .catch(() => setHistory([]));
    return () => window.clearInterval(timer);
  }, []);

  // ---- intake: upload -> queue analysis -> open the Analysing screen
  const [intakeMsg, setIntakeMsg] = useState<string | null>(null);
  const [dragOver, setDragOver] = useState(false);
  const fileInput = React.useRef<HTMLInputElement>(null);

  const startFiles = async (files: FileList | null) => {
    if (!files || files.length === 0) return;
    let firstJob: string | null = null;
    for (const file of Array.from(files)) {
      try {
        setIntakeMsg(`Uploading ${file.name} and hashing (SHA-256)…`);
        const q = new URLSearchParams({ filename: file.name, case_id: caseId, analyst });
        const up = await fetch(`/api/files?${q}`, { method: 'POST', body: file });
        if (!up.ok) {
          const e = await up.json().catch(() => ({ detail: up.statusText }));
          setIntakeMsg(`${file.name}: ${e.detail || 'upload refused'}`);
          continue;
        }
        const info = await up.json();
        const q2 = new URLSearchParams({ case_id: caseId, analyst, name: file.name });
        const jr = await fetch(`/api/analyze/${info.file_id}?${q2}`, { method: 'POST' });
        if (!jr.ok) {
          setIntakeMsg(`${file.name}: could not queue analysis`);
          continue;
        }
        const job = await jr.json();
        if (!firstJob) firstJob = job.job_id;
      } catch {
        setIntakeMsg(`${file.name}: server not reachable`);
      }
    }
    if (firstJob) {
      setIntakeMsg(null);
      onJob(firstJob);
    }
  };

  const analyseSample = async (fileName: string) => {
    const q = new URLSearchParams({ case_id: caseId, analyst });
    const r = await fetch(`/api/gallery/${encodeURIComponent(fileName)}/analyze?${q}`, { method: 'POST' }).catch(() => null);
    if (r && r.ok) onJob((await r.json()).job_id);
    else setIntakeMsg(`${fileName}: could not queue analysis`);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '22px' }}>
      {/* Title & Dynamic System Status Block */}
      <section style={{ display: 'flex', alignItems: 'flex-end', gap: '24px' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
          <h1
            style={{
              margin: 0,
              fontSize: '44px',
              lineHeight: 1,
              fontWeight: 600,
              letterSpacing: '-0.03em',
              color: tokens.text,
            }}
          >
            SigNetra
          </h1>
          <span style={{ color: tokens.muted, fontSize: '15px' }}>
            Blind analysis and checked decoding of unknown radio recordings
          </span>
        </div>

        <span style={{ flexGrow: 1 }} />

        {/* Dynamic System Status Chips */}
        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
          <span
            style={{
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: '11px',
              letterSpacing: '0.06em',
              padding: '3px 8px',
              borderRadius: '6px',
              fontWeight: 500,
              color: tokens.verified,
              backgroundColor: 'rgba(111, 224, 138, 0.14)',
            }}
          >
            ● OFFLINE · {systemInfo?.bind_host ?? 'SERVER NOT REACHABLE'}
          </span>
          <span
            style={{
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: '11px',
              letterSpacing: '0.06em',
              padding: '3px 8px',
              borderRadius: '6px',
              fontWeight: 500,
              color: tokens.text,
              border: `1px solid ${tokens.border2}`,
            }}
          >
            ENGINE {systemInfo?.engine_version ?? '—'}
          </span>
          {systemInfo?.model_hash_valid ? (
            <span
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '11px',
                letterSpacing: '0.06em',
                padding: '3px 8px',
                borderRadius: '6px',
                fontWeight: 500,
                color: tokens.verified,
                backgroundColor: 'rgba(111, 224, 138, 0.14)',
              }}
            >
              MODEL HASH ✓
            </span>
          ) : (
            <span
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '11px',
                letterSpacing: '0.06em',
                padding: '3px 8px',
                borderRadius: '6px',
                fontWeight: 500,
                color: tokens.muted,
                border: `1px solid ${tokens.border2}`,
              }}
            >
              MODEL · none
            </span>
          )}
          {systemInfo?.catalogue && (
            <span
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '11px',
                letterSpacing: '0.06em',
                padding: '3px 8px',
                borderRadius: '6px',
                fontWeight: 500,
                color: tokens.text,
                border: `1px solid ${tokens.border2}`,
              }}
            >
              CATALOGUE {systemInfo.catalogue.modulations} ·{' '}
              {systemInfo.catalogue.interleavers} ·{' '}
              {systemInfo.catalogue.fec_codes}
            </span>
          )}
        </div>
      </section>

      {/* Intake & Queue Grid */}
      <section
        style={{
          display: 'grid',
          gridTemplateColumns: 'minmax(0, 1.25fr) minmax(0, 1fr)',
          gap: '16px',
        }}
      >
        {/* Left: Drop Zone & Intake Options */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
          {/* 200px Tall Drop Zone */}
          <div
            id="drop-zone"
            style={{
              height: '200px',
              borderRadius: '14px',
              backgroundColor: tokens.panel,
              border: `1px dashed ${tokens.border2}`,
              backgroundImage: 'radial-gradient(circle, #27312D 1px, transparent 1.4px)',
              backgroundSize: '14px 14px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '24px',
              padding: '0 24px',
              cursor: 'pointer',
              outline: dragOver ? `2px solid ${tokens.accent}` : 'none',
            }}
            onClick={() => fileInput.current?.click()}
            onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
            onDragLeave={() => setDragOver(false)}
            onDrop={(e) => { e.preventDefault(); setDragOver(false); startFiles(e.dataTransfer.files); }}
          >
            <input ref={fileInput} type="file" multiple accept=".wav,.iq" style={{ display: 'none' }}
                   onChange={(e) => startFiles(e.target.files)} />
            <div
              style={{
                width: '64px',
                height: '64px',
                borderRadius: '18px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                backgroundColor: tokens.panel2,
                border: `1px solid ${tokens.border2}`,
                boxShadow: tokens.glow,
                flexShrink: 0,
              }}
            >
              <svg
                width="28"
                height="28"
                viewBox="0 0 24 24"
                fill="none"
                stroke={tokens.accent}
                strokeWidth="1.8"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <path d="M12 16V4M7 9l5-5 5 5M4 17v2a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-2" />
              </svg>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
              <span style={{ fontSize: '22px', fontWeight: 500, color: tokens.text }}>
                Drop recordings to analyse
              </span>
              <span style={{ color: tokens.muted, fontSize: '14px' }}>
                or <span style={{ color: tokens.accent, textDecoration: 'underline' }}>browse files</span> · up to 500 MB each
              </span>
              <span
                style={{
                  fontFamily: "'JetBrains Mono', monospace",
                  fontSize: '11px',
                  letterSpacing: '0.12em',
                  textTransform: 'uppercase',
                  color: tokens.muted,
                }}
              >
                {intakeMsg ?? 'The file never leaves this machine'}
              </span>
            </div>
          </div>

          {/* Intake Options Card */}
          <div
            style={{
              backgroundColor: tokens.panel,
              border: `1px solid ${tokens.border}`,
              borderRadius: '14px',
              padding: '16px 20px',
              display: 'flex',
              flexDirection: 'column',
              gap: '12px',
            }}
          >
            <span
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '11px',
                letterSpacing: '0.12em',
                textTransform: 'uppercase',
                color: tokens.muted,
              }}
            >
              Intake options
            </span>
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: '100px minmax(0, 1fr)',
                gap: '10px',
                alignItems: 'center',
                fontSize: '13px',
              }}
            >
              <label style={{ color: tokens.muted }}>Case ID</label>
              <input
                id="intake-case-id"
                type="text"
                value={caseId}
                onChange={(e) => setCaseId(e.target.value)}
                style={{
                  padding: '7px 10px',
                  borderRadius: '8px',
                  border: `1px solid ${tokens.border2}`,
                  backgroundColor: tokens.panel2,
                  color: tokens.text,
                  fontFamily: "'JetBrains Mono', monospace",
                  fontSize: '12px',
                }}
              />
            </div>
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: '100px minmax(0, 1fr)',
                gap: '10px',
                alignItems: 'center',
                fontSize: '13px',
              }}
            >
              <label style={{ color: tokens.muted }}>Analyst</label>
              <input
                id="intake-analyst"
                type="text"
                value={analyst}
                onChange={(e) => setAnalyst(e.target.value)}
                style={{
                  padding: '7px 10px',
                  borderRadius: '8px',
                  border: `1px solid ${tokens.border2}`,
                  backgroundColor: tokens.panel2,
                  color: tokens.text,
                  fontFamily: "'JetBrains Mono', monospace",
                  fontSize: '12px',
                }}
              />
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginTop: '4px' }}>
              <label
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  fontSize: '13px',
                  color: tokens.text,
                  cursor: 'pointer',
                }}
              >
                <input
                  type="checkbox"
                  checked={detectAllSignals}
                  onChange={(e) => setDetectAllSignals(e.target.checked)}
                />
                Detect and analyse every signal in the file
              </label>
              <label
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  fontSize: '13px',
                  color: tokens.text,
                  cursor: 'pointer',
                }}
              >
                <input
                  type="checkbox"
                  checked={paramsOnly}
                  onChange={(e) => setParamsOnly(e.target.checked)}
                />
                Parameters only (skip decoding)
              </label>
            </div>

            <span
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '11px',
                color: tokens.muted,
                marginTop: '4px',
              }}
            >
              Every file is hashed (SHA-256) on intake. The original is never modified.
            </span>
          </div>
        </div>

        {/* Right: Work Queue (Strictly from API) */}
        <div
          id="work-queue-card"
          style={{
            backgroundColor: tokens.panel,
            border: `1px solid ${tokens.border}`,
            borderRadius: '14px',
            display: 'flex',
            flexDirection: 'column',
            overflow: 'hidden',
          }}
        >
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '10px',
              padding: '14px 18px',
              borderBottom: `1px solid ${tokens.border}`,
            }}
          >
            <span
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '11px',
                letterSpacing: '0.12em',
                textTransform: 'uppercase',
                color: tokens.text,
              }}
            >
              Work queue
            </span>
            <span
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '12px',
                color: tokens.muted,
              }}
            >
              {queue.length} active
            </span>
            <span style={{ flexGrow: 1 }} />
            <button
              type="button"
              style={{
                padding: '6px 14px',
                borderRadius: '999px',
                fontSize: '12px',
                fontWeight: 500,
                border: `1px solid ${tokens.border2}`,
                color: tokens.text,
                backgroundColor: 'transparent',
                cursor: 'pointer',
              }}
            >
              Add files
            </button>
          </div>

          {/* Queue Content: Empty state or API-driven rows */}
          {queue.length === 0 ? (
            <div
              id="queue-empty-state"
              style={{
                padding: '40px 24px',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '8px',
                color: tokens.muted,
                fontSize: '13px',
                flexGrow: 1,
              }}
            >
              <span
                style={{
                  fontFamily: "'JetBrains Mono', monospace",
                  fontSize: '13px',
                  color: tokens.text,
                }}
              >
                No active jobs
              </span>
              <span>Drop a recording on the left to begin analysis</span>
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column' }}>
              {queue.map((item) => (
                <div
                  key={item.job_id}
                  onClick={() => (item.status === 'done' ? onOpen(item.job_id) : onJob(item.job_id))}
                  style={{
                    cursor: 'pointer',
                    display: 'grid',
                    gridTemplateColumns: 'minmax(0, 1fr) 190px',
                    gap: '12px',
                    alignItems: 'center',
                    padding: '11px 16px',
                    borderBottom: `1px solid ${tokens.border}`,
                    fontSize: '13px',
                  }}
                >
                  <span style={{ fontFamily: "'JetBrains Mono', monospace", overflow: 'hidden', textOverflow: 'ellipsis' }}>{item.name}</span>
                  <span
                    style={{
                      fontFamily: "'JetBrains Mono', monospace",
                      fontSize: '12px',
                      color: item.status === 'error' ? tokens.bad : tokens.accent,
                    }}
                  >
                    {item.status.toUpperCase()} · {item.status === 'error' ? 'see details' : `${item.steps.length}/${item.total_steps} steps`}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      {/* Reference Samples Section (Strictly from /api/gallery) */}
      <section style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
        <div style={{ display: 'flex', alignItems: 'baseline', gap: '14px' }}>
          <span
            style={{
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: '11px',
              letterSpacing: '0.12em',
              textTransform: 'uppercase',
              color: tokens.text,
            }}
          >
            Reference samples
          </span>
          <span style={{ color: tokens.muted, fontSize: '13px' }}>
            Real recordings carry receiver, frequency and UTC timestamp
          </span>
        </div>

        {/* Gallery Content: Empty state or real scanned files */}
        {gallery.length === 0 ? (
          <div
            id="gallery-empty-state"
            style={{
              padding: '28px 20px',
              borderRadius: '14px',
              backgroundColor: tokens.panel,
              border: `1px solid ${tokens.border}`,
              color: tokens.muted,
              fontSize: '13px',
              textAlign: 'center',
              fontFamily: "'JetBrains Mono', monospace",
            }}
          >
            No sample recordings added yet. Verified off-air and synthetic files appear here when placed in data/gallery/ with sidecars.
          </div>
        ) : (
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(4, minmax(0, 1fr))',
              gap: '12px',
            }}
          >
            {gallery.map((sample) => (
              <div
                key={sample.file_name}
                style={{
                  backgroundColor: tokens.panel,
                  border: `1px solid ${tokens.border}`,
                  borderRadius: '14px',
                  padding: '12px 14px',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '6px',
                }}
              >
                <span
                  style={{
                    fontFamily: "'JetBrains Mono', monospace",
                    fontSize: '10.5px',
                    border: `1px solid ${tokens.border2}`,
                    borderRadius: '6px',
                    padding: '2px 6px',
                    alignSelf: 'flex-start',
                    color: sample.category === 'real' ? tokens.text : tokens.muted,
                  }}
                >
                  {sample.category === 'real' ? (
                    <>
                      <span style={{ color: tokens.accent }}>●</span> REAL · OFF-AIR
                    </>
                  ) : (
                    '○ SYNTHETIC'
                  )}
                </span>
                <span style={{ fontSize: '15px', fontWeight: 500, color: tokens.text }}>
                  {sample.title}
                </span>
                <span
                  style={{
                    fontFamily: "'JetBrains Mono', monospace",
                    fontSize: '11px',
                    color: tokens.muted,
                  }}
                >
                  {sample.frequency ? `${sample.frequency / 1000} kHz · ` : ''}
                  {sample.utc_start ? `${sample.utc_start} · ` : ''}
                  {sample.receiver || sample.notes || ''}
                </span>
                <button
                  onClick={() => analyseSample(sample.file_name)}
                  style={{
                    marginTop: '4px', alignSelf: 'flex-start', cursor: 'pointer',
                    background: 'transparent', color: tokens.accent, border: `1px solid ${tokens.border2}`,
                    borderRadius: '8px', padding: '5px 10px', fontSize: '12px',
                  }}
                >
                  Analyse →
                </button>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Recent Analyses Section (Strictly from /api/history) */}
      <section style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
        <div style={{ display: 'flex', alignItems: 'baseline', gap: '14px' }}>
          <span
            style={{
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: '11px',
              letterSpacing: '0.12em',
              textTransform: 'uppercase',
              color: tokens.text,
            }}
          >
            Recent analyses
          </span>
          <span style={{ flexGrow: 1 }} />
          <a href="#" style={{ fontSize: '13px', color: tokens.accent, textDecoration: 'none' }}>
            Full history →
          </a>
        </div>

        <div
          id="history-table"
          style={{
            backgroundColor: tokens.panel,
            border: `1px solid ${tokens.border}`,
            borderRadius: '14px',
            overflow: 'hidden',
          }}
        >
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: '1.6fr 1.2fr 0.8fr 1.8fr 1.4fr 0.8fr',
              gap: '14px',
              alignItems: 'center',
              padding: '11px 18px',
              borderBottom: `1px solid ${tokens.border}`,
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: '11px',
              letterSpacing: '0.12em',
              textTransform: 'uppercase',
              color: tokens.muted,
            }}
          >
            <span>File</span>
            <span>SHA-256</span>
            <span>Case</span>
            <span>Mode</span>
            <span>Result</span>
            <span>When</span>
          </div>

          {/* History Content: Empty state or real past analysis rows */}
          {history.length === 0 ? (
            <div
              id="history-empty-state"
              style={{
                padding: '28px 18px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: tokens.muted,
                fontSize: '13px',
                fontFamily: "'JetBrains Mono', monospace",
              }}
            >
              No past analyses recorded yet. Ingest a recording to start.
            </div>
          ) : (
            history.map((row) => (
              <div
                key={row.job_id}
                onClick={() => onOpen(row.job_id)}
                style={{
                  cursor: 'pointer',
                  display: 'grid',
                  gridTemplateColumns: '1.6fr 1.2fr 0.8fr 1.8fr 1.4fr 0.8fr',
                  gap: '14px',
                  alignItems: 'center',
                  padding: '11px 18px',
                  borderBottom: `1px solid ${tokens.border}`,
                  fontSize: '13px',
                }}
              >
                <span style={{ fontFamily: "'JetBrains Mono', monospace" }}>{row.file_name}</span>
                <span style={{ fontFamily: "'JetBrains Mono', monospace", color: tokens.muted }}>
                  {row.sha256}
                </span>
                <span style={{ fontFamily: "'JetBrains Mono', monospace", color: tokens.muted }}>
                  {row.case_id}
                </span>
                <span>{row.mode}</span>
                <span>
                  <StatusChip status={row.status} check={row.check} />
                </span>
                <span style={{ fontFamily: "'JetBrains Mono', monospace", color: tokens.muted }}>
                  {row.timestamp ? row.timestamp.replace('T', ' ').slice(0, 16) + ' UTC' : ''}
                </span>
              </div>
            ))
          )}
        </div>
      </section>
    </div>
  );
};
