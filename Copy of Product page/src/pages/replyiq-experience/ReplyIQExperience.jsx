import React, { useRef, useEffect, useState, useCallback } from 'react';
import { Canvas } from '@react-three/fiber';
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { motion, AnimatePresence } from 'framer-motion';
import Lenis from 'lenis';
import { RobotScene } from './three/RobotScene';
import { UIOverlay } from './ui/UIOverlay';
import { ReplyIQLoader } from '../../components/Loader/ReplyIQLoader';
import { HowItWorksModal } from './ui/HowItWorksModal';

gsap.registerPlugin(ScrollTrigger);

export default function ReplyIQExperience() {
  const containerRef = useRef(null);
  // ─── PERFORMANCE: Use refs instead of state for scroll progress ───
  // This eliminates ~60 React re-renders/sec. Three.js reads directly from the ref.
  const progressRef = useRef(0);
  const smoothedRef = useRef(0);
  // Only use state for the UI overlay scene changes (~11 transitions total)
  const [sceneProgress, setSceneProgress] = useState(0);
  const [isMobile, setIsMobile] = useState(false);
  const [isLoaderDone, setIsLoaderDone] = useState(false);
  const [showWalkthrough, setShowWalkthrough] = useState(false);
  const lastSceneUpdateRef = useRef(0);

  useEffect(() => {
    const checkMobile = () => setIsMobile(window.innerWidth < 768);
    checkMobile();
    window.addEventListener('resize', checkMobile);

    // ─── LENIS SMOOTH SCROLL (lusion.co technique) ───
    const lenis = new Lenis({
      duration: 1.2,          // Smooth deceleration duration
      easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)), // Exponential easing
      orientation: 'vertical',
      smoothWheel: true,
      wheelMultiplier: 1,
      touchMultiplier: 2,
    });

    // Connect Lenis to GSAP ScrollTrigger
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((time) => {
      lenis.raf(time * 1000);
    });
    gsap.ticker.lagSmoothing(0); // Disable GSAP lag smoothing for consistent frame rate

    const ctx = gsap.context(() => {
      ScrollTrigger.create({
        trigger: containerRef.current,
        start: "top top",
        end: "bottom bottom",
        scrub: 1,
        onUpdate: (self) => {
          progressRef.current = self.progress;
        }
      });
    }, containerRef);

    // ─── SMOOTH INTERPOLATION LOOP ───
    // Faster factor (0.12 vs 0.06) for snappier response. 
    // Only triggers React re-render when scene boundary changes.
    let raf;
    const tick = () => {
      const prev = smoothedRef.current;
      smoothedRef.current += (progressRef.current - prev) * 0.12;

      // Update React state only when the delta is significant enough to matter for UI
      // This reduces DOM updates from 60/sec to only when scene text needs to change
      if (Math.abs(smoothedRef.current - lastSceneUpdateRef.current) > 0.005) {
        lastSceneUpdateRef.current = smoothedRef.current;
        setSceneProgress(smoothedRef.current);
      }

      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);

    return () => {
      window.removeEventListener('resize', checkMobile);
      lenis.destroy();
      gsap.ticker.remove(lenis.raf);
      ctx.revert();
      cancelAnimationFrame(raf);
    };
  }, []);

  return (
    <div ref={containerRef} className="relative w-full overflow-x-hidden min-h-screen bg-[#f8fafc]">
      
      {/* PREMIUM LOADER EXPERIENCE */}
      {!isLoaderDone && (
        <ReplyIQLoader onComplete={() => setIsLoaderDone(true)} />
      )}

      {/* SCROLLABLE HEIGHT */}
      <div className="h-[1800vh] w-full pointer-events-none opacity-0" />

      {/* LAYOUT CONTAINER — Full Screen Overlap */}
      <motion.div 
        className="fixed inset-0 w-full h-full"
        style={{ willChange: 'transform' }}
        initial={{ opacity: 0 }}
        animate={{ opacity: isLoaderDone ? 1 : 0 }}
        transition={{ duration: 0.8, ease: "easeOut" }}
      >
        
        {/* HOW IT WORKS — Top Left (matches ReplyIQ brand anchor typography) */}
        <motion.button
          className="absolute top-6 left-6 md:top-10 md:left-10 z-[100] flex items-center gap-2 md:gap-3 bg-white/90 md:bg-transparent px-3 py-1.5 md:p-0 rounded-full md:rounded-none cursor-pointer pointer-events-auto"
          whileHover={{ scale: 1.03 }}
          whileTap={{ scale: 0.97 }}
          onClick={() => setShowWalkthrough(true)}
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: isLoaderDone ? 1 : 0, y: isLoaderDone ? 0 : -10 }}
          transition={{ duration: 0.5, delay: 0.3 }}
        >
          <svg className="w-4 h-4 md:w-5 md:h-5 text-slate-900" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
            <path strokeLinecap="round" strokeLinejoin="round" d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <span className="font-black text-xs md:text-sm uppercase tracking-[0.4em] text-slate-900">How It Works</span>
        </motion.button>

        {/* BRAND ANCHOR */}
        <div className="absolute top-6 right-6 md:top-10 md:right-10 flex items-center gap-2 md:gap-3 z-[100] bg-white/90 md:bg-transparent px-3 py-1.5 md:p-0 rounded-full md:rounded-none">
          <img src="/logo.png" alt="Logo" className="w-6 h-6 md:w-8 md:h-8 object-contain" />
          <span className="font-black text-xs md:text-sm uppercase tracking-[0.4em] text-slate-900">ReplyIQ</span>
        </div>

        {/* BACKGROUND — 3D CANVAS (Performance Tuned) */}
        <div className="absolute inset-x-0 top-0 w-full h-[45vh] md:h-full z-0 overflow-hidden" style={{ willChange: 'transform' }}>
          <Canvas
            camera={{ position: [0, 1.2, 5.5], fov: 30 }}
            dpr={[1, 1.5]}
            gl={{ 
              antialias: true, 
              alpha: true, 
              stencil: false, 
              depth: true,
              powerPreference: 'high-performance',
            }}
            style={{ background: 'transparent' }}
            onCreated={({ camera, gl }) => {
              camera.lookAt(0, 1, 0);
              // Additional renderer optimizations
              gl.info.autoReset = false;
            }}
          >
            <RobotScene progressRef={smoothedRef} isMobile={isMobile} />
          </Canvas>
        </div>

        {/* FOREGROUND — CONTENT (Adaptive Full-Width for Mobile, Right-Split for Desktop) */}
        <div className="absolute inset-x-0 bottom-0 md:inset-0 w-full h-full pointer-events-none z-20" style={{ willChange: 'transform' }}>
          <div 
            className="absolute bottom-0 left-0 w-screen md:left-auto md:right-0 md:w-[40%] h-[55vh] md:h-full bg-white md:bg-transparent pointer-events-none"
          >
            <UIOverlay progress={sceneProgress} isMobile={isMobile} />
          </div>
        </div>

      </motion.div>

      {/* HOW IT WORKS WALKTHROUGH MODAL */}
      <HowItWorksModal
        isOpen={showWalkthrough}
        onClose={() => setShowWalkthrough(false)}
      />
    </div>
  );
}
