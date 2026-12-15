import React from 'react';
import { motion } from 'framer-motion';

export default function WeeklyChart({ data = [] }) {
  const maxVal = Math.max(1, ...data.map((d) => d.completed || 0));

  return (
    <div className="w-full">
      <div className="flex h-44 items-end justify-between gap-2 sm:gap-3 pt-4">
        {data.map((item, idx) => {
          const val = item.completed || 0;
          const heightPct = Math.max(6, Math.round((val / maxVal) * 100));
          return (
            <div key={item.label || idx} className="group flex flex-1 flex-col items-center gap-2">
              <div className="relative flex h-32 w-full items-end justify-center rounded-lg bg-[#E6E9ED] p-1.5 border border-[#C5CCD3]">
                <motion.div
                  initial={{ height: 0 }}
                  animate={{ height: `${val === 0 ? 4 : heightPct}%` }}
                  transition={{ duration: 0.55, delay: idx * 0.04, ease: [0.22, 1, 0.36, 1] }}
                  className={`w-full rounded-md transition-colors ${
                    val > 0
                      ? 'bg-[#0A0A0A] group-hover:bg-neutral-700'
                      : 'bg-[#D9DEE3]'
                  }`}
                />
                <div className="pointer-events-none absolute -top-7 rounded bg-[#0A0A0A] px-2 py-0.5 text-[10px] font-semibold text-white opacity-0 transition-opacity group-hover:opacity-100 whitespace-nowrap">
                  {val} {val === 1 ? 'day' : 'days'}
                </div>
              </div>
              <span className="text-[11px] font-medium text-[#5B6670] group-hover:text-[#0A0A0A]">
                {item.label}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
