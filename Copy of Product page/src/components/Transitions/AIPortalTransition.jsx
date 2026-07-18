import React, { useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

export const AIPortalTransition = ({ isVisible, onComplete }) => {
  useEffect(() => {
    if (!isVisible) return;
    
    // Clean 300ms fade to match the native /login page background
    const timer = setTimeout(() => {
      onComplete();
    }, 300);

    return () => clearTimeout(timer);
  }, [isVisible, onComplete]);

  return (
    <AnimatePresence>
      {isVisible && (
        <motion.div 
          className="fixed inset-0 z-[99999] pointer-events-none bg-[#fcfdfe]"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.3, ease: "easeInOut" }}
        />
      )}
    </AnimatePresence>
  );
};
