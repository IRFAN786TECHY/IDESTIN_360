import React from 'react';
import { motion } from 'framer-motion';

export default function CircularProgress({
  percentage = 0,
  size = 160,
  strokeWidth = 10,
  label = 'Completed',
  sublabel,
}) {
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const clamped = Math.max(0, Math.min(100, percentage));
  const offset = circumference - (clamped / 100) * circumference;

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="transparent"
          stroke="#CBD5E1"
          strokeWidth={strokeWidth}
        />
        <motion.circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="transparent"
          stroke="var(--accent)"
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 0.9, ease: [0.22, 1, 0.36, 1] }}
          style={{ filter: 'drop-shadow(0 0 8px var(--accent-glow))' }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
        <span className="font-display text-3xl font-bold tracking-tight text-[#0A0A0A]">
          {Math.round(clamped)}%
        </span>
        <span className="mt-0.5 text-[11px] font-medium uppercase tracking-widest text-slate-600">
          {label}
        </span>
        {sublabel && <span className="mt-0.5 text-[11px] text-slate-600">{sublabel}</span>}
      </div>
    </div>
  );
}
