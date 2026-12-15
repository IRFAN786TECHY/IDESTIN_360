import React from 'react';
import { motion } from 'framer-motion';

export default function LoadingScreen({
  title = 'Architecting Your Placement Roadmap',
  subtitle = 'Synthesizing daily topics, exercises, interview prompts, and projects...',
}) {
  return (
    <div className="fixed inset-0 z-50 flex flex-col items-center justify-center bg-[#DCE6F2]/90 backdrop-blur-md px-6">
      <div className="w-full max-w-md rounded-2xl border border-[#C5CCD3] bg-[#F1F3F5] p-8 text-center shadow-xl">
        <div className="mx-auto mb-6 flex h-12 w-12 items-center justify-center rounded-xl border border-[#C5CCD3] bg-[#DCE6F2]">
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ repeat: Infinity, duration: 1.4, ease: 'linear' }}
            className="h-5 w-5 rounded-full border-2 border-[#C5CCD3] border-t-[#0A0A0A]"
          />
        </div>
        <h3 className="font-display text-lg font-semibold tracking-tight text-[#0A0A0A]">{title}</h3>
        <p className="mt-2 text-xs leading-relaxed text-[#5B6670]">{subtitle}</p>
        <div className="mt-6 h-1 w-full overflow-hidden rounded-full bg-[#D9DEE3]">
          <motion.div
            initial={{ x: '-100%' }}
            animate={{ x: '100%' }}
            transition={{ repeat: Infinity, duration: 1.2, ease: 'easeInOut' }}
            className="h-full w-1/2 rounded-full bg-[#0A0A0A]"
          />
        </div>
      </div>
    </div>
  );
}
