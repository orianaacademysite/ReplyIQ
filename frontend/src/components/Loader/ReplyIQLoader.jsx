import React, { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

export const ReplyIQLoader = ({ onComplete }) => {
  const [step, setStep] = useState(0);

  useEffect(() => {
    // Orchestrate the micro-experience timeline
    const t1 = setTimeout(() => setStep(1), 400);  // Step 1: AI Processing begins
    const t2 = setTimeout(() => setStep(2), 900);  // Step 2: Reply Generation begins
    const t3 = setTimeout(() => setStep(3), 1300); // Step 3: Transition/Fade Out begins
    const t4 = setTimeout(() => onComplete(), 1600); // Final unmount
    
    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
      clearTimeout(t3);
      clearTimeout(t4);
    };
  }, [onComplete]);

  return (
    <AnimatePresence>
      {step < 3 && (
        <motion.div 
          className="fixed inset-0 z-[9999] bg-white flex items-center justify-center overflow-hidden"
          exit={{ opacity: 0, filter: "blur(10px)", scale: 1.05 }}
          transition={{ duration: 0.3, ease: "easeOut" }}
        >
          <div className="relative w-[300px] h-[100px] flex items-center justify-center">

            {/* --- STEP 1: EMAIL INPUT --- */}
            {/* Small envelope outline appears on the left, then travels to the center core */}
            <motion.div
              className="absolute left-10 z-20 flex items-center justify-center w-8 h-8 rounded-full bg-blue-50/80 shadow-[0_0_15px_rgba(37,99,235,0.2)] border border-blue-100 backdrop-blur-md"
              initial={{ x: -20, scale: 0, opacity: 0, filter: "blur(8px)" }}
              animate={{
                x: step >= 1 ? 84 : 0,           // Travel ~84px to center
                scale: step >= 1 ? 0.3 : 1,      // Shrink tightly into the AI core
                opacity: step >= 1 ? 0 : 1,      // Fade out exactly as it hits the core
                filter: step >= 1 ? "blur(4px)" : "blur(0px)" // Slight motion blur
              }}
              transition={{ duration: 0.4, ease: "easeInOut" }}
            >
              {/* Minimal geometric envelope shape */}
              <div className="w-3.5 h-[10px] box-border border-2 border-blue-600 rounded-[2px] relative overflow-hidden">
                 <div className="absolute top-0 left-0 right-0 border-t-2 border-blue-600 scale-[1.5] rotate-[25deg] origin-top-left translate-y-[-2px] translate-x-[1px]" />
              </div>
            </motion.div>

            {/* --- STEP 2: AI PROCESSING CORE --- */}
            {/* Logo pulses in the center to represent AI "understanding" the email */}
            <motion.div
              className="absolute z-10 flex items-center justify-center w-14 h-14 rounded-full bg-white border border-blue-100"
              initial={{ scale: 0.8, opacity: 0 }}
              animate={{
                scale: step === 1 ? 1.05 : 1,    // Subtle pulse exactly when dot arrives
                opacity: step >= 2 ? 0.8 : 1,    // Relax slightly when replies emit
                boxShadow: step === 1 
                    ? "0 0 40px rgba(37,99,235,0.4)" 
                    : "0 0 10px rgba(37,99,235,0.1)"
              }}
              transition={{ duration: 0.4, ease: "easeInOut" }}
            >
              <img src="/logo.png" alt="AI Core" className="w-8 h-8 object-contain drop-shadow-[0_0_8px_rgba(37,99,235,0.2)]" />
              
              {/* Single lightning-fast scanning orbit ring */}
              <AnimatePresence>
                {step === 1 && (
                  <motion.div
                    className="absolute inset-[-6px] rounded-full border-t-[3px] border-r-[3px] border-blue-500/80"
                    initial={{ rotate: 0, opacity: 0, scale: 0.9 }}
                    animate={{ rotate: 360, opacity: [0, 1, 0], scale: 1.1 }}
                    exit={{ opacity: 0 }}
                    transition={{ duration: 0.5, ease: "linear" }}
                  />
                )}
              </AnimatePresence>
            </motion.div>

            {/* --- STEP 3: REPLY GENERATION --- */}
            {/* Lines expand outward from the core to the right slightly staggered like typing */}
            <div className="absolute right-10 flex flex-col justify-center gap-[6px] w-[60px] translate-x-4">
              {[0, 1, 2].map((i) => (
                <motion.div
                  key={i}
                  className="h-1.5 bg-blue-100 rounded-full overflow-hidden relative"
                  style={{ width: i === 1 ? '60%' : '100%', originX: 0 }}
                  initial={{ scaleX: 0, opacity: 0 }}
                  animate={{
                    scaleX: step >= 2 ? 1 : 0,
                    opacity: step >= 2 ? 1 : 0
                  }}
                  transition={{
                    duration: 0.3,
                    delay: step >= 2 ? i * 0.08 : 0,  // Stagger typing effect
                    ease: "easeOut"
                  }}
                >
                  <div className="absolute inset-0 bg-blue-600/40" />
                </motion.div>
              ))}
            </div>

          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};
