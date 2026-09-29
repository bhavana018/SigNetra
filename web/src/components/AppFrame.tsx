import React from 'react';
import { tokens } from '../theme';

interface AppFrameProps {
  children: React.ReactNode;
  activeNav?: string;
  classificationMarking?: string;
  caseId?: string;
  analyst?: string;
}

export const AppFrame: React.FC<AppFrameProps> = ({
  children,
  activeNav = 'Analyse',
  classificationMarking = 'UNCLASSIFIED · DEMO DATA',
  caseId = 'CASE-SIH26147',
  analyst = 'NTRO Analyst',
}) => {
  return (
    <div
      style={{
        minHeight: '100vh',
        backgroundColor: tokens.bg,
        color: tokens.text,
        display: 'flex',
        flexDirection: 'column',
        fontFamily: "'Space Grotesk', system-ui, -apple-system, sans-serif",
      }}
    >
      {/* Top Classification Banner */}
      <div
        style={{
          height: '22px',
          flexShrink: 0,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          backgroundColor: tokens.bandUnclass,
          fontFamily: "'JetBrains Mono', ui-monospace, monospace",
          fontSize: '11px',
          letterSpacing: '0.16em',
          color: '#E6EBE4',
          userSelect: 'none',
        }}
      >
        {classificationMarking}
      </div>

      {/* Main Header */}
      <header
        style={{
          height: '64px',
          flexShrink: 0,
          display: 'flex',
          alignItems: 'center',
          gap: '16px',
          padding: '0 28px',
          borderBottom: `1px solid ${tokens.border}`,
          backgroundColor: tokens.panel,
        }}
      >
        {/* Logo Mark: 4 white squares in a plus, center square in accent */}
        <svg width="26" height="26" viewBox="0 0 26 26" style={{ flexShrink: 0 }}>
          <rect x="10" y="1" width="6" height="6" rx="1" fill="#ECEFEA" />
          <rect x="1" y="10" width="6" height="6" rx="1" fill="#ECEFEA" />
          <rect x="19" y="10" width="6" height="6" rx="1" fill="#ECEFEA" />
          <rect x="10" y="19" width="6" height="6" rx="1" fill="#ECEFEA" />
          <rect x="10" y="10" width="6" height="6" rx="1" fill={tokens.accent} />
        </svg>

        {/* Wordmark */}
        <span
          style={{
            fontSize: '26px',
            fontWeight: 600,
            letterSpacing: '-0.01em',
            color: tokens.text,
          }}
        >
          SigNetra
        </span>

        {/* Navigation Tabs */}
        <nav style={{ display: 'flex', gap: '4px', marginLeft: '20px' }}>
          {[
            { label: 'Analyse', href: '#' },
            { label: 'Queue', count: 0, href: '#' },
            { label: 'History', href: '#' },
            { label: 'Accuracy', href: '#' },
            { label: 'Scope & limits', href: '#' },
            { label: 'Audit log', href: '#' },
          ].map((item) => {
            const isActive = item.label === activeNav;
            return (
              <a
                key={item.label}
                href={item.href}
                style={{
                  padding: '8px 12px',
                  borderRadius: '8px',
                  fontSize: '14px',
                  color: isActive ? tokens.text : tokens.muted,
                  backgroundColor: isActive ? tokens.panel2 : 'transparent',
                  textDecoration: 'none',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  fontWeight: isActive ? 500 : 400,
                }}
              >
                {item.label}
                {item.count !== undefined && (
                  <span
                    style={{
                      fontFamily: "'JetBrains Mono', monospace",
                      fontSize: '11px',
                      color: tokens.accent,
                    }}
                  >
                    {item.count}
                  </span>
                )}
              </a>
            );
          })}
        </nav>

        <span style={{ flexGrow: 1 }} />

        {/* Case & Analyst Meta */}
        <span
          style={{
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: '11px',
            letterSpacing: '0.12em',
            textTransform: 'uppercase',
            color: tokens.muted,
          }}
        >
          CASE <span style={{ color: tokens.text }}>{caseId}</span>
        </span>
        <span
          style={{
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: '11px',
            letterSpacing: '0.12em',
            textTransform: 'uppercase',
            color: tokens.muted,
            paddingLeft: '14px',
            borderLeft: `1px solid ${tokens.border}`,
          }}
        >
          ANALYST <span style={{ color: tokens.text }}>{analyst}</span>
        </span>
      </header>

      {/* Main Body */}
      <main
        style={{
          flexGrow: 1,
          padding: '24px 36px',
          display: 'flex',
          flexDirection: 'column',
          maxWidth: '1440px',
          width: '100%',
          margin: '0 auto',
          boxSizing: 'border-box',
        }}
      >
        {children}
      </main>

      {/* Bottom Classification Banner */}
      <div
        style={{
          height: '22px',
          flexShrink: 0,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          backgroundColor: tokens.bandUnclass,
          fontFamily: "'JetBrains Mono', ui-monospace, monospace",
          fontSize: '11px',
          letterSpacing: '0.16em',
          color: '#E6EBE4',
          userSelect: 'none',
        }}
      >
        {classificationMarking}
      </div>
    </div>
  );
};
