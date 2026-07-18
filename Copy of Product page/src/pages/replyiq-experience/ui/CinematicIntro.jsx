import React, { useEffect, useState, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

// Floating particle component for ambient background effect
const FloatingParticle = ({ delay, duration, left, size }) => (
  <motion.div
    className="absolute rounded-full pointer-events-none"
    style={{
      left: `${left}%`,
      bottom: '-10px',
      width: size,
      height: size,
      background: 'radial-gradient(circle, rgba(59,130,246,0.25) 0%, rgba(59,130,246,0) 70%)',
    }}
    initial={{ y: 0, opacity: 0 }}
    animate={{
      y: [0, -window.innerHeight * 0.8],
      opacity: [0, 0.6, 0.6, 0],
      x: [0, Math.random() * 40 - 20],
    }}
    transition={{
      duration,
      delay,
      ease: 'linear',
      repeat: Infinity,
    }}
  />
);

export const CinematicIntro = ({ onComplete }) => {
  const [phase, setPhase] = useState(1); // 1 = hook, 2 = reveal

  // Generate particles once with useMemo
  const particles = useMemo(() =>
    Array.from({ length: 12 }, (_, i) => ({
      id: i,
      delay: Math.random() * 2,
      duration: 4 + Math.random() * 3,
      left: Math.random() * 100,
      size: `${4 + Math.random() * 8}px`,
    })), []
  );

  useEffect(() => {
    // Phase 1 displays for ~1.2s, then transition to Phase 2
    const t1 = setTimeout(() => setPhase(2), 1200);
    // Phase 2 displays for ~4s, then complete
    const t2 = setTimeout(() => onComplete(), 5400);

    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
    };
  }, [onComplete]);

  return (
    <motion.div
      className="absolute inset-0 flex items-center justify-center overflow-hidden"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0, y: -40 }}
      transition={{ duration: 0.5, ease: 'easeInOut' }}
    >
      {/* Ambient floating particles */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        {particles.map((p) => (
          <FloatingParticle key={p.id} {...p} />
        ))}
      </div>

      {/* Subtle radial glow behind text */}
      <div
        className="absolute w-[500px] h-[500px] rounded-full pointer-events-none"
        style={{
          background: 'radial-gradient(circle, rgba(59,130,246,0.08) 0%, transparent 70%)',
          filter: 'blur(40px)',
        }}
      />

      {/* Phase content */}
      <AnimatePresence mode="wait">
        {phase === 1 && (
          <motion.div
            key="hook"
            className="relative text-center z-10 px-6"
            initial={{ opacity: 0, scale: 0.8, filter: 'blur(12px)' }}
            animate={{ opacity: 1, scale: 1, filter: 'blur(0px)' }}
            exit={{ opacity: 0, scale: 1.1, filter: 'blur(6px)' }}
            transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
          >
            <h1
              className="text-6xl sm:text-7xl md:text-8xl lg:text-9xl font-black text-slate-900 tracking-tighter leading-none font-['Inter'] select-none"
              style={{
                textShadow: '0 0 40px rgba(59,130,246,0.15)',
              }}
            >
              7
              <span className="block text-2xl sm:text-3xl md:text-4xl font-bold tracking-wide mt-2 text-blue-600/80"
                style={{ textShadow: '0 0 20px rgba(59,130,246,0.15)' }}
              >
                for a reason
              </span>
            </h1>

            {/* Animated glow pulse ring */}
            <motion.div
              className="absolute inset-0 -z-10 flex items-center justify-center pointer-events-none"
              animate={{
                scale: [1, 1.2, 1],
                opacity: [0.3, 0.6, 0.3],
              }}
              transition={{ duration: 2, repeat: Infinity, ease: 'easeInOut' }}
            >
              <div
                className="w-40 h-40 md:w-56 md:h-56 rounded-full"
                style={{
                  background: 'radial-gradient(circle, rgba(59,130,246,0.1) 0%, transparent 70%)',
                }}
              />
            </motion.div>
          </motion.div>
        )}

        {phase === 2 && (
          <motion.div
            key="reveal"
            className="relative text-center z-10 px-6 max-w-3xl"
            initial={{ opacity: 0, scale: 0.9, filter: 'blur(8px)' }}
            animate={{ opacity: 1, scale: 1, filter: 'blur(0px)' }}
            exit={{ opacity: 0, y: -30, filter: 'blur(4px)' }}
            transition={{ duration: 0.7, ease: [0.16, 1, 0.3, 1] }}
          >
            <motion.h1
              className="text-3xl sm:text-4xl md:text-5xl lg:text-6xl font-black text-slate-900 tracking-tighter leading-[1.05] font-['Inter'] select-none text-balance"
              style={{
                textShadow: '0 0 30px rgba(59,130,246,0.1)',
              }}
              animate={{
                textShadow: [
                  '0 0 20px rgba(59,130,246,0.05)',
                  '0 0 40px rgba(59,130,246,0.15)',
                  '0 0 20px rgba(59,130,246,0.05)',
                ],
              }}
              transition={{ duration: 2, ease: 'easeInOut', repeat: 1 }}
            >
              7 Reasons Why People Use{' '}
              <span className="text-blue-600">ReplyIQ</span>
            </motion.h1>

            <motion.p
              className="text-sm sm:text-base md:text-lg text-slate-500 font-medium mt-4 md:mt-6 font-['Inter']"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4, duration: 0.5 }}
            >
              AI-powered email management built for modern teams.
            </motion.p>

            {/* Decorative line */}
            <motion.div
              className="mx-auto mt-6 h-[2px] bg-gradient-to-r from-transparent via-blue-500/50 to-transparent"
              initial={{ width: 0 }}
              animate={{ width: '60%' }}
              transition={{ delay: 0.3, duration: 0.8, ease: 'easeOut' }}
            />
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
};
