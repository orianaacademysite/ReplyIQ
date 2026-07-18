import React, { useState, useEffect, useRef, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronLeft, ChevronRight, Play, Pause, X } from 'lucide-react';

const slides = [
  {
    step: 1,
    image: '/how_it_works/1replyiqlogin.png',
    title: 'Secure Setup in Seconds',
    subtitle: 'Get started with ReplyIQ effortlessly.',
    content: 'Sign in with Gmail, create your password, and launch your AI-powered email workspace within minutes.',
  },
  {
    step: 2,
    image: '/how_it_works/2replyiqintegration.png',
    title: 'One-Click Gmail Integration',
    subtitle: 'Connect your inbox. Automate your workflow.',
    content: 'Integrate Gmail securely using OAuth2 Client ID & Secret Key to fetch and manage your latest emails instantly.',
  },
  {
    step: 3,
    image: '/how_it_works/3replyiqsettings.png',
    title: 'Bring Your Own AI APIs',
    subtitle: 'Your AI. Your control.',
    content: 'Use your own Gemini or Hugging Face API keys, or continue seamlessly with ReplyIQ\'s built-in AI infrastructure.',
  },
  {
    step: 4,
    image: '/how_it_works/4replyiqknowledge.png',
    title: 'Train ReplyIQ Like Your Employee',
    subtitle: 'Personalized replies that sound like your brand.',
    content: 'Customize company info, reply tone, email signature, FAQs, priority labels, and auto-reply rules to match your business workflow.',
  },
  {
    step: 5,
    image: '/how_it_works/5replyiqinbox.png',
    title: 'Smart Inbox with AI Insights',
    subtitle: 'Never miss an important email again.',
    content: 'View AI-generated summaries, priority labels, and categorized emails directly inside the ReplyIQ inbox.',
  },
  {
    step: 6,
    image: '/how_it_works/6replyiqresponse.png',
    title: 'AI Replies Ready to Send',
    subtitle: 'Draft smarter. Respond faster.',
    content: 'ReplyIQ generates context-aware email replies, saves them as drafts, labels the AI model used, and lets you edit before sending.',
  },
  {
    step: 7,
    image: '/how_it_works/7replyiqdashboard.png',
    title: 'Powerful Analytics Dashboard',
    subtitle: 'Track your email productivity in real time.',
    content: 'Monitor unread emails, priorities, draft-ready mails, replies, and auto-reply performance — all from one intelligent dashboard.',
  },
];

const AUTO_ROTATE_INTERVAL = 5000;

// Slide direction variants
const slideVariants = {
  enter: (direction) => ({
    x: direction > 0 ? 60 : -60,
    opacity: 0,
    filter: 'blur(3px)',
  }),
  center: {
    x: 0,
    opacity: 1,
    filter: 'blur(0px)',
  },
  exit: (direction) => ({
    x: direction < 0 ? 60 : -60,
    opacity: 0,
    filter: 'blur(3px)',
  }),
};

export const WalkthroughSlider = () => {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [direction, setDirection] = useState(1);
  const [isPaused, setIsPaused] = useState(false);
  const [zoomedImage, setZoomedImage] = useState(null);
  const intervalRef = useRef(null);

  const goToSlide = useCallback((index, dir) => {
    setDirection(dir);
    setCurrentIndex(index);
  }, []);

  const nextSlide = useCallback(() => {
    const next = (currentIndex + 1) % slides.length;
    goToSlide(next, 1);
  }, [currentIndex, goToSlide]);

  const prevSlide = useCallback(() => {
    const prev = (currentIndex - 1 + slides.length) % slides.length;
    goToSlide(prev, -1);
  }, [currentIndex, goToSlide]);

  // Auto-rotation
  useEffect(() => {
    if (isPaused || zoomedImage) {
      clearInterval(intervalRef.current);
      return;
    }
    intervalRef.current = setInterval(nextSlide, AUTO_ROTATE_INTERVAL);
    return () => clearInterval(intervalRef.current);
  }, [isPaused, zoomedImage, nextSlide]);

  // Keyboard navigation — arrows + spacebar pauses
  useEffect(() => {
    const handleKey = (e) => {
      if (zoomedImage) {
        if (e.key === 'Escape') setZoomedImage(null);
        return;
      }
      if (e.key === 'ArrowRight') { nextSlide(); setIsPaused(true); }
      if (e.key === 'ArrowLeft') { prevSlide(); setIsPaused(true); }
      if (e.key === ' ') { e.preventDefault(); setIsPaused((p) => !p); }
    };
    window.addEventListener('keydown', handleKey);
    return () => window.removeEventListener('keydown', handleKey);
  }, [nextSlide, prevSlide, zoomedImage]);

  // Drag/swipe handler
  const handleDragEnd = (_, info) => {
    const swipeThreshold = 50;
    if (info.offset.x < -swipeThreshold) {
      nextSlide();
    } else if (info.offset.x > swipeThreshold) {
      prevSlide();
    }
    setIsPaused(true);
  };

  // Click on slide area toggles play/pause
  const handleSlideClick = (e) => {
    setIsPaused((prev) => !prev);
  };

  const currentSlide = slides[currentIndex];

  return (
    <motion.div
      className="absolute inset-0 flex flex-col"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.6, ease: 'easeOut' }}
    >
      {/* Main slide area */}
      <div className="flex-1 flex flex-col md:flex-row items-center justify-center gap-4 md:gap-8 lg:gap-12 px-5 sm:px-8 md:px-12 lg:px-20 pt-16 pb-20 md:pt-12 md:pb-16 overflow-hidden">
        
        {/* Screenshot — Left / Top — Glassy card */}
        <div className="w-full md:w-[55%] flex items-center justify-center shrink-0">
          <AnimatePresence mode="wait" custom={direction}>
            <motion.div
              key={`img-${currentIndex}`}
              custom={direction}
              variants={slideVariants}
              initial="enter"
              animate="center"
              exit="exit"
              transition={{ duration: 0.55, ease: [0.25, 0.46, 0.45, 0.94] }}
              className="w-full max-w-xl md:max-w-none"
              drag="x"
              dragConstraints={{ left: 0, right: 0 }}
              dragElastic={0.15}
              onDragEnd={handleDragEnd}
              onClick={handleSlideClick}
              style={{ cursor: 'grab', touchAction: 'pan-y' }}
            >
              {/* Glassy card wrapper */}
              <div 
                className="p-3 md:p-4 rounded-2xl bg-white/60 backdrop-blur-xl border border-white/40 shadow-[0_8px_32px_rgba(0,0,0,0.08),0_2px_8px_rgba(0,0,0,0.04)] hover:shadow-[0_12px_40px_rgba(0,0,0,0.12)] transition-shadow duration-300 cursor-zoom-in"
                onDoubleClick={(e) => {
                  e.stopPropagation();
                  setZoomedImage(currentSlide.image);
                  setIsPaused(true);
                }}
              >
                <div className="rounded-xl overflow-hidden shadow-[0_0_0_2px_rgba(0,0,0,0.8),0_20px_40px_rgba(0,0,0,0.4)] relative">
                  <motion.img
                    src={currentSlide.image}
                    alt={currentSlide.title}
                    loading="lazy"
                    className="w-full h-auto select-none scale-[1.025] origin-center"
                    draggable={false}
                    whileHover={{ scale: 1.035 }}
                    transition={{ duration: 0.3 }}
                  />
                </div>
              </div>
            </motion.div>
          </AnimatePresence>
        </div>

        {/* Content — Right / Bottom */}
        <div className="w-full md:w-[45%] flex items-center" onClick={handleSlideClick}>
          <AnimatePresence mode="wait" custom={direction}>
            <motion.div
              key={`content-${currentIndex}`}
              custom={direction}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -15 }}
              transition={{ duration: 0.55, ease: 'easeOut', delay: 0.1 }}
              className="w-full cursor-pointer"
            >
              {/* Step label */}
              <motion.span
                className="inline-block text-blue-600 font-black text-xs uppercase tracking-[0.3em] font-['Inter'] mb-3"
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.2, duration: 0.3 }}
              >
                Step {String(currentSlide.step).padStart(2, '0')}
              </motion.span>

              {/* Title */}
              <h2 className="text-2xl sm:text-3xl md:text-3xl lg:text-4xl font-black text-slate-900 tracking-tighter leading-[1.05] font-['Inter'] mb-2 md:mb-3 text-balance">
                {currentSlide.title}
              </h2>

              {/* Subtitle */}
              <p className="text-blue-600/60 font-semibold text-xs sm:text-sm uppercase tracking-wider font-['Inter'] mb-3 md:mb-5">
                {currentSlide.subtitle}
              </p>

              {/* Content */}
              <p className="text-slate-500 text-sm sm:text-base leading-relaxed font-medium font-['Inter'] max-w-md">
                {currentSlide.content}
              </p>

              {/* Navigation arrows — desktop */}
              <div className="hidden md:flex items-center gap-3 mt-8">
                <button
                  onClick={(e) => { e.stopPropagation(); prevSlide(); setIsPaused(true); }}
                  className="w-10 h-10 rounded-full bg-slate-100 hover:bg-slate-200 border border-slate-200 flex items-center justify-center text-slate-600 transition-colors duration-200 cursor-pointer"
                  aria-label="Previous slide"
                >
                  <ChevronLeft className="w-4 h-4" />
                </button>
                <button
                  onClick={(e) => { e.stopPropagation(); nextSlide(); setIsPaused(true); }}
                  className="w-10 h-10 rounded-full bg-slate-100 hover:bg-slate-200 border border-slate-200 flex items-center justify-center text-slate-600 transition-colors duration-200 cursor-pointer"
                  aria-label="Next slide"
                >
                  <ChevronRight className="w-4 h-4" />
                </button>

                {/* Play/Pause */}
                <button
                  onClick={(e) => { e.stopPropagation(); setIsPaused((p) => !p); }}
                  className="w-10 h-10 rounded-full bg-slate-50 hover:bg-slate-100 border border-slate-200 flex items-center justify-center text-slate-400 hover:text-slate-700 transition-all duration-200 cursor-pointer ml-1"
                  aria-label={isPaused ? 'Resume auto-play' : 'Pause auto-play'}
                >
                  {isPaused ? <Play className="w-3.5 h-3.5 ml-0.5" /> : <Pause className="w-3.5 h-3.5" />}
                </button>

                {/* Slide counter */}
                <span className="text-xs text-slate-400 font-bold font-['Inter'] tabular-nums tracking-wider ml-2">
                  {String(currentSlide.step).padStart(2, '0')} / {String(slides.length).padStart(2, '0')}
                </span>
              </div>
            </motion.div>
          </AnimatePresence>
        </div>
      </div>

      {/* Bottom controls — progress dots + mobile nav */}
      <div className="absolute bottom-0 left-0 right-0 flex items-center justify-center gap-3 pb-5 md:pb-6 z-10">
        {/* Mobile prev/next */}
        <button
          onClick={(e) => { e.stopPropagation(); prevSlide(); setIsPaused(true); }}
          className="md:hidden w-8 h-8 rounded-full bg-slate-100 flex items-center justify-center text-slate-600 cursor-pointer"
          aria-label="Previous slide"
        >
          <ChevronLeft className="w-3.5 h-3.5" />
        </button>

        {/* Progress dots */}
        <div className="flex items-center gap-2">
          {slides.map((_, i) => (
            <button
              key={i}
              onClick={(e) => { e.stopPropagation(); goToSlide(i, i > currentIndex ? 1 : -1); setIsPaused(true); }}
              className="group relative cursor-pointer p-1"
              aria-label={`Go to slide ${i + 1}`}
            >
              <div
                className={`h-1.5 rounded-full transition-all duration-300 ${
                  i === currentIndex
                    ? 'w-8 bg-blue-600 shadow-[0_0_8px_rgba(59,130,246,0.3)]'
                    : 'w-1.5 bg-slate-300 group-hover:bg-slate-400'
                }`}
              />
            </button>
          ))}
        </div>

        {/* Mobile next */}
        <button
          onClick={(e) => { e.stopPropagation(); nextSlide(); setIsPaused(true); }}
          className="md:hidden w-8 h-8 rounded-full bg-slate-100 flex items-center justify-center text-slate-600 cursor-pointer"
          aria-label="Next slide"
        >
          <ChevronRight className="w-3.5 h-3.5" />
        </button>

        {/* Mobile play/pause */}
        <button
          onClick={(e) => { e.stopPropagation(); setIsPaused((p) => !p); }}
          className="md:hidden w-8 h-8 rounded-full bg-slate-50 flex items-center justify-center text-slate-400 cursor-pointer"
          aria-label={isPaused ? 'Resume' : 'Pause'}
        >
          {isPaused ? <Play className="w-3 h-3 ml-0.5" /> : <Pause className="w-3 h-3" />}
        </button>
      </div>

      {/* Auto-play progress bar */}
      {!isPaused && !zoomedImage && (
        <div className="absolute bottom-0 left-0 right-0 h-[2px] bg-slate-100">
          <motion.div
            className="h-full bg-blue-500/50"
            key={`progress-${currentIndex}`}
            initial={{ width: '0%' }}
            animate={{ width: '100%' }}
            transition={{ duration: AUTO_ROTATE_INTERVAL / 1000, ease: 'linear' }}
          />
        </div>
      )}

      {/* Zoom Modal */}
      <AnimatePresence>
        {zoomedImage && (
          <motion.div
            className="fixed inset-0 z-[300] bg-black/80 backdrop-blur-md flex items-center justify-center p-4 md:p-10 cursor-zoom-out"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setZoomedImage(null)}
          >
            <motion.button
              className="absolute top-4 right-4 md:top-8 md:right-8 w-10 h-10 md:w-12 md:h-12 rounded-full bg-white/10 hover:bg-white/20 flex items-center justify-center text-white z-50 cursor-pointer border border-white/10 transition-colors"
              onClick={() => setZoomedImage(null)}
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.95 }}
            >
              <X className="w-5 h-5 md:w-6 md:h-6" />
            </motion.button>
            <motion.div 
              className="relative max-w-full max-h-full rounded-2xl overflow-hidden shadow-[0_0_0_2px_rgba(0,0,0,0.8),0_20px_50px_rgba(0,0,0,0.5)] cursor-default"
              initial={{ scale: 0.95, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.95, opacity: 0 }}
              transition={{ type: 'spring', damping: 25, stiffness: 300 }}
              onClick={(e) => e.stopPropagation()}
            >
               <img
                 src={zoomedImage}
                 alt="Zoomed Screenshot"
                 className="w-auto h-auto max-w-[95vw] max-h-[90vh] object-contain scale-[1.025] origin-center"
               />
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
};
