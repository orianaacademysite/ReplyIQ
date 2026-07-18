import React, { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X } from 'lucide-react';
import { CinematicIntro } from './CinematicIntro';
import { WalkthroughSlider } from './WalkthroughSlider';

export const HowItWorksModal = ({ isOpen, onClose }) => {
  // 'intro' → cinematic intro phases, 'walkthrough' → slide deck
  const [phase, setPhase] = useState('intro');

  // Reset phase when modal reopens
  useEffect(() => {
    if (isOpen) {
      setPhase('intro');
    }
  }, [isOpen]);

  // Lock body scroll when modal is open
  useEffect(() => {
    if (isOpen) {
      const prev = document.body.style.overflow;
      document.body.style.overflow = 'hidden';
      return () => { document.body.style.overflow = prev; };
    }
  }, [isOpen]);

  // Escape key to close
  useEffect(() => {
    if (!isOpen) return;
    const handleEsc = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleEsc);
    return () => window.removeEventListener('keydown', handleEsc);
  }, [isOpen, onClose]);

  const handleIntroComplete = useCallback(() => {
    setPhase('walkthrough');
  }, []);

  if (!isOpen) return null;

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          className="fixed inset-0 z-[200] flex items-center justify-center"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.4, ease: 'easeOut' }}
        >
          {/* Backdrop */}
          <motion.div
            className="absolute inset-0 bg-black/70 backdrop-blur-xl"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.3 }}
            onClick={onClose}
          />

          {/* Modal container */}
          <motion.div
            className="relative w-full h-full max-w-[1600px] max-h-[960px] mx-auto"
            initial={{ scale: 0.92, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            exit={{ scale: 0.92, opacity: 0 }}
            transition={{ duration: 0.4, ease: [0.16, 1, 0.3, 1] }}
          >
            {/* Inner wrapper with glass effect */}
            <div className="relative w-full h-full rounded-none md:rounded-3xl overflow-hidden bg-white md:border md:border-slate-200 md:shadow-2xl">
              
              {/* Subtle gradient overlay for premium feel */}
              <div 
                className="absolute inset-0 pointer-events-none z-0"
                style={{
                  background: 'radial-gradient(ellipse at 20% 50%, rgba(59,130,246,0.04) 0%, transparent 60%), radial-gradient(ellipse at 80% 80%, rgba(59,130,246,0.03) 0%, transparent 50%)',
                }}
              />

              {/* Close button — always visible */}
              <motion.button
                className="absolute top-4 right-4 md:top-5 md:right-5 w-10 h-10 rounded-full bg-slate-100 hover:bg-slate-200 border border-slate-200 flex items-center justify-center text-slate-500 hover:text-slate-900 transition-all duration-200 cursor-pointer z-50"
                onClick={onClose}
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.95 }}
                aria-label="Close walkthrough"
              >
                <X className="w-4 h-4" />
              </motion.button>

              {/* Content phases */}
              <AnimatePresence mode="wait">
                {phase === 'intro' && (
                  <CinematicIntro
                    key="intro"
                    onComplete={handleIntroComplete}
                  />
                )}
                {phase === 'walkthrough' && (
                  <WalkthroughSlider key="walkthrough" />
                )}
              </AnimatePresence>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};
