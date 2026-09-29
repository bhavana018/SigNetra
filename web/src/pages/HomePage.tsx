import React, { useState } from 'react';
import { tokens } from '../theme';
import { StatusChip } from '../components/StatusChip';

interface SystemStatus {
  engineVersion: string;
  offline: boolean;
  bindHost: string;
  catalogue: {
    modulations: number;
    interleavers: number;
    fecCodes: number;
  };
}

export const HomePage: React.FC = () => {
  const [caseId, setCaseId] = useState('CASE-SIH26147');
  const [analyst, setAnalyst] = useState('Analyst Jams');
  const [detectAllSignals, setDetectAllSignals] = useState(true);
  const [paramsOnly, setParamsOnly] = useState(false);

  // System status defaults
  const systemStatus: SystemStatus = {
    engineVersion: '0.1.0',
    offline: true,
    bindHost: '127.0.0.1',
    catalogue: {
      modulations: 10,
      interleavers: 4,
      fecCodes: 4,
    },
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '22px' }}>
      {/* Title & System Status Block */}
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
            Blind analysis and checked decoding of unknown .iq / .wav recordings
          </span>
        </div>

        <span style={{ flexGrow: 1 }} />

        {/* System Status Chips */}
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
            ● OFFLINE · {systemStatus.bindHost}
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
            ENGINE {systemStatus.engineVersion}
          </span>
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
            CATALOGUE {systemStatus.catalogue.modulations} ·{' '}
            {systemStatus.catalogue.interleavers} ·{' '}
            {systemStatus.catalogue.fecCodes}
          </span>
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
              transition: 'border-color 0.2s',
            }}
          >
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
                or <span style={{ color: tokens.accent, textDecoration: 'underline' }}>browse files</span> · one or many · .iq .bin .cfile .raw .wav SigMF · up to 500 MB each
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
                The file never leaves this machine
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

        {/* Right: Work Queue */}
        <div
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
              0 running · 0 waiting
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

          {/* Empty queue placeholder */}
          <div
            style={{
              padding: '40px 24px',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '10px',
              color: tokens.muted,
              fontSize: '13px',
              flexGrow: 1,
            }}
          >
            <span style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: '12px' }}>
              Queue is empty
            </span>
            <span>Drop a recording on the left to begin automated analysis</span>
          </div>
        </div>
      </section>

      {/* Reference Samples Section */}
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

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(4, minmax(0, 1fr))',
            gap: '12px',
          }}
        >
          {/* Real Sample 1 */}
          <div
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
                color: tokens.text,
              }}
            >
              <span style={{ color: tokens.accent }}>●</span> REAL · OFF-AIR
            </span>
            <span style={{ fontSize: '15px', fontWeight: 500, color: tokens.text }}>
              DWD RTTY 50 Bd / 450 Hz
            </span>
            <span
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '11px',
                color: tokens.muted,
              }}
            >
              10100.8 kHz · KiwiSDR Pinneberg
            </span>
          </div>

          {/* Real Sample 2 */}
          <div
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
                color: tokens.text,
              }}
            >
              <span style={{ color: tokens.accent }}>●</span> REAL · OFF-AIR
            </span>
            <span style={{ fontSize: '15px', fontWeight: 500, color: tokens.text }}>
              NAVTEX · SITOR-B
            </span>
            <span
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '11px',
                color: tokens.muted,
              }}
            >
              518 kHz · KiwiSDR Coastal
            </span>
          </div>

          {/* Synthetic Sample 1 */}
          <div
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
                color: tokens.muted,
              }}
            >
              ○ SYNTHETIC
            </span>
            <span style={{ fontSize: '15px', fontWeight: 500, color: tokens.text }}>
              QPSK · block int. · conv K=7
            </span>
            <span
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '11px',
                color: tokens.muted,
              }}
            >
              Ground-truth sidecar included
            </span>
          </div>

          {/* Synthetic Sample 2 */}
          <div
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
                color: tokens.muted,
              }}
            >
              ○ SYNTHETIC
            </span>
            <span style={{ fontSize: '15px', fontWeight: 500, color: tokens.text }}>
              16QAM · Watterson Fading
            </span>
            <span
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '11px',
                color: tokens.muted,
              }}
            >
              ITU-R F.1487 moderate channel
            </span>
          </div>
        </div>
      </section>

      {/* Recent Analyses Table */}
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

          {/* Recent Analyses Rows */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: '1.6fr 1.2fr 0.8fr 1.8fr 1.4fr 0.8fr',
              gap: '14px',
              alignItems: 'center',
              padding: '11px 18px',
              borderBottom: `1px solid ${tokens.border}`,
              fontSize: '13px',
            }}
          >
            <span style={{ fontFamily: "'JetBrains Mono', monospace" }}>dwd_rtty_10100k8.wav</span>
            <span style={{ fontFamily: "'JetBrains Mono', monospace", color: tokens.muted }}>9f3a…c21e</span>
            <span style={{ fontFamily: "'JetBrains Mono', monospace", color: tokens.muted }}>CASE-101</span>
            <span>RTTY 50/450 ITA2</span>
            <span><StatusChip status="CONSISTENT" /></span>
            <span style={{ fontFamily: "'JetBrains Mono', monospace", color: tokens.muted }}>12:40 UTC</span>
          </div>

          <div
            style={{
              display: 'grid',
              gridTemplateColumns: '1.6fr 1.2fr 0.8fr 1.8fr 1.4fr 0.8fr',
              gap: '14px',
              alignItems: 'center',
              padding: '11px 18px',
              fontSize: '13px',
            }}
          >
            <span style={{ fontFamily: "'JetBrains Mono', monospace" }}>synth_bpsk_conv.raw</span>
            <span style={{ fontFamily: "'JetBrains Mono', monospace", color: tokens.muted }}>4b7e…0d19</span>
            <span style={{ fontFamily: "'JetBrains Mono', monospace", color: tokens.muted }}>CASE-101</span>
            <span>BPSK 1200 · conv K=7</span>
            <span><StatusChip status="VERIFIED" check="CRC-16" /></span>
            <span style={{ fontFamily: "'JetBrains Mono', monospace", color: tokens.muted }}>11:15 UTC</span>
          </div>
        </div>
      </section>
    </div>
  );
};
