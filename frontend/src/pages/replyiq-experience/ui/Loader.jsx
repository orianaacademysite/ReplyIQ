import React from 'react';
import { useProgress } from '@react-three/drei';
import { motion } from 'framer-motion';

export const Loader = () => {
  const { progress } = useProgress();
  
  return (
    <div className="fixed inset-0 z-50 flex flex-col items-center justify-center bg-[#f8fafc]">
      <motion.div 
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="text-center"
      >
        <img src="/logo.png" alt="Logo" className="w-16 h-16 mb-8 mx-auto animate-pulse" />
        <div className="w-64 h-1.5 bg-slate-100 rounded-full overflow-hidden">
          <motion.div 
            className="h-full bg-blue-600"
            initial={{ width: 0 }}
            animate={{ width: `${progress}%` }}
          />
        </div>
        <p className="mt-4 text-xs font-black uppercase tracking-[0.3em] text-slate-400">
          Initializing AI Agent... {Math.round(progress)}%
        </p>
      </motion.div>
    </div>
  );
};
