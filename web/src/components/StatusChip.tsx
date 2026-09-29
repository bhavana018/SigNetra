import React from 'react';

export type StatusTier =
  | 'VERIFIED'
  | 'CONSISTENT'
  | 'ESTIMATED'
  | 'CONFLICT'
  | 'ANALYST_SET'
  | 'UNKNOWN'
  | 'UNAVAILABLE';

interface StatusChipProps {
  status: StatusTier;
  check?: string;
  style?: React.CSSProperties;
  className?: string;
}

export const StatusChip: React.FC<StatusChipProps> = ({
  status,
  check,
  style,
  className = '',
}) => {
  let label: string = status;
  let chipStyle: React.CSSProperties = {
    fontFamily: "'JetBrains Mono', ui-monospace, monospace",
    fontSize: '11px',
    letterSpacing: '0.06em',
    padding: '3px 8px',
    borderRadius: '6px',
    fontWeight: 500,
    whiteSpace: 'nowrap',
    display: 'inline-flex',
    alignItems: 'center',
    justifyContent: 'center',
  };

  switch (status) {
    case 'VERIFIED':
      label = check ? `VERIFIED · ${check}` : 'VERIFIED';
      chipStyle = {
        ...chipStyle,
        color: '#6FE08A',
        background: 'rgba(111, 224, 138, 0.14)',
      };
      break;

    case 'CONSISTENT':
      label = check ? `CONSISTENT · ${check}` : 'CONSISTENT';
      chipStyle = {
        ...chipStyle,
        color: '#6FE08A',
        border: '1px dashed rgba(111, 224, 138, 0.55)',
        background: 'transparent',
      };
      break;

    case 'ESTIMATED':
      chipStyle = {
        ...chipStyle,
        color: '#7AA7FF',
        background: 'rgba(122, 167, 255, 0.12)',
      };
      break;

    case 'CONFLICT':
      chipStyle = {
        ...chipStyle,
        color: '#F2B75C',
        background: 'rgba(242, 183, 92, 0.12)',
      };
      break;

    case 'ANALYST_SET':
      label = 'ANALYST-SET';
      chipStyle = {
        ...chipStyle,
        color: '#ECEFEA',
        border: '1px solid #8C958F',
        background: 'transparent',
      };
      break;

    case 'UNKNOWN':
    case 'UNAVAILABLE':
    default:
      chipStyle = {
        ...chipStyle,
        color: '#9AA39D',
        background: 'rgba(154, 163, 157, 0.12)',
      };
      break;
  }

  return (
    <span style={{ ...chipStyle, ...style }} className={className}>
      {label}
    </span>
  );
};
