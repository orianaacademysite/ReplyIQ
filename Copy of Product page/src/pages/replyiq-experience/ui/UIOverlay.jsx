import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

import { ArrowRight, CheckCircle, MessageSquare } from 'lucide-react';
import { ContactFormModal } from './ContactFormModal';

const scenes = [
  { id: 'hero', start: 0, end: 0.08, title: 'Meet Your AI Email Assistant', subtitle: 'ReplyIQ transforms your inbox into an intelligent workflow — reading, understanding, and replying to emails in real-time.', support: 'Built for professionals who value speed, clarity, and consistency in communication.' },
  { id: 'activation', start: 0.08, end: 0.16, title: 'Always On. Always Listening.', subtitle: 'The moment an email arrives, ReplyIQ activates instantly — no manual sorting, no delays.' },
  { id: 'ingestion', start: 0.16, end: 0.25, title: 'Every Email. Instantly Understood.', subtitle: 'ReplyIQ connects seamlessly with your inbox through secure integrations with Gmail and Zoho Mail.', list: ['Real-time synchronization', 'Secure OAuth 2.0 authentication', 'Encrypted token storage', 'Zero data exposure to external systems'] },
  { id: 'processing', start: 0.25, end: 0.35, title: 'A Multi-Agent AI Pipeline', subtitle: 'ReplyIQ orchestrates a pipeline of specialized AI agents for deep understanding.', pipeline: [{ t: 'Classification', d: 'Intent mapping via local embeddings.' }, { t: 'Summarization', d: 'Concise context at a glance.' }, { t: 'Context Building', d: 'Semantic retrieval from knowledge base.' }, { t: 'Reply Generation', d: 'Drafting across multiple variants.' }, { t: 'Validation', d: 'Tone and safety auditing.' }] },
  { id: 'realtime', start: 0.35, end: 0.44, title: 'From Chaos to Clarity', subtitle: 'Processing in seconds using a hybrid AI strategy designed for performance.', highlights: ['Hybrid LLM + Local ML', 'Low-latency execution', 'Fault-tolerant architecture', 'Token-optimized cost'] },
  { id: 'replies', start: 0.44, end: 0.53, title: 'Replies That Feel Human', subtitle: 'Three distinct styles tailored to your communication needs.', types: [{ name: 'Short', desc: 'Precise and to the point.' }, { name: 'Friendly', desc: 'Warm and professional.' }, { name: 'Detailed', desc: 'Context-rich for complex conversations.' }] },
  { id: 'control', start: 0.53, end: 0.62, title: 'You Stay in Control. Always.', subtitle: 'ReplyIQ enhances your workflow — it doesn’t replace your judgment.', actions: ['Review', 'Edit', 'Approve', 'Send Instantly'] },
  { id: 'knowledge', start: 0.62, end: 0.71, title: 'Learns Your Business.', subtitle: 'Continuously improving by learning from your inputs and patterns.', features: ['KB Integration', 'FAQ Semantic Matching', 'Style Learning', 'Context Adaptation'] },
  { id: 'architecture', start: 0.71, end: 0.80, title: 'Built for Scale and Speed', subtitle: 'Powered by a decoupled architecture to handle high volumes without compromise.', arch: ['Async Execution', 'Idempotent Handling', 'Fault-tolerant Pipelines', 'Background AI Execution'] },
  { id: 'privacy', start: 0.80, end: 0.90, title: 'Privacy First. Always.', subtitle: 'Your data is never exposed or misused. Strict security built into the core.', security: ['End-to-end Encryption', 'Secure OAuth', 'Fernet-encrypted Tokens', 'No AI Data Leakage'] },
  { id: 'outro', start: 0.90, end: 1.0, title: 'Intelligent Email, Simplified', subtitle: 'Transform the way you manage communication with an AI that understands, adapts, and delivers.' }
];

export const UIOverlay = ({ progress, isMobile }) => {
  
  const [showForm, setShowForm] = useState(false);
  const [showToast, setShowToast] = useState(false);

  const currentScene = scenes.find(s => progress >= s.start && progress <= s.end) || scenes[scenes.length - 1];
  const genericList = currentScene.list || currentScene.highlights || currentScene.actions || currentScene.features || currentScene.arch || currentScene.security;

  const handleButtonClick = () => setShowForm(true);

  const handleFormSubmit = (data) => {
    console.log('Form submitted', data);
    setShowForm(false);
    setShowToast(true);
    setTimeout(() => setShowToast(false), 3000);
  };

  return (
    <>
      <div className="relative w-full h-full pointer-events-none font-['Inter'] flex flex-col justify-center px-6 sm:px-12 md:px-16 overflow-y-auto overflow-x-hidden pt-4 pb-4 md:pt-0 md:pb-0 scrollbar-hide">
        {/* NARRATIVE */}
        <AnimatePresence mode="wait">
          <motion.div
            key={currentScene.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.6 }}
            className="w-full mt-2 md:mt-0 pr-8 md:pr-0"
          >
            <h1 className="text-2xl sm:text-3xl md:text-5xl lg:text-7xl font-black text-slate-900 tracking-tighter mb-2 md:mb-6 leading-[0.95] text-balance">
              {currentScene.title}
            </h1>
            <p className="text-xs sm:text-base md:text-lg lg:text-xl text-slate-500 font-medium leading-relaxed mb-3 md:mb-8 max-w-md hyphens-auto text-balance">
              {currentScene.subtitle}
            </p>
            <div className="space-y-3 pointer-events-auto pb-4 md:pb-10">
              {currentScene.id === 'hero' && (
                <motion.button
                  className="px-6 md:px-10 py-2.5 md:py-4 bg-blue-600 text-white rounded-full font-black uppercase tracking-widest text-[10px] md:text-base shadow-xl shadow-blue-100 cursor-pointer"
                  whileHover={{ scale: 1.05 }}
                  onClick={handleButtonClick}
                >
                  Get Started <ArrowRight className="w-4 h-4 inline ml-2" />
                </motion.button>
              )}
              {genericList && (
                <div className="grid grid-cols-1 gap-2 md:gap-3 mt-2 md:mt-4">
                  {genericList.map(item => (
                    <div key={item} className="flex items-center gap-2 text-slate-600 font-bold text-[10px] sm:text-xs md:text-base uppercase tracking-wider">
                      <CheckCircle className="w-3.5 h-3.5 text-blue-500 shrink-0" /> {item}
                    </div>
                  ))}
                </div>
              )}
              {currentScene.pipeline && (
                <div className="flex md:block overflow-x-auto md:overflow-x-visible gap-3 mt-2 md:mt-6 pb-2 scrollbar-hide snap-x snap-mandatory">
                  {currentScene.pipeline.map((p, i) => (
                    <div key={p.t} className="flex items-start gap-3 md:gap-4 shrink-0 w-[78%] md:w-full snap-align-start bg-slate-50/70 md:bg-transparent p-3 md:p-0 rounded-xl md:rounded-none border border-slate-100 md:border-none">
                      <span className="text-blue-600 font-black text-xs md:text-base pt-0.5">0{i+1}</span>
                      <div>
                        <h4 className="font-black text-slate-900 text-[10px] md:text-base uppercase tracking-widest leading-none">{p.t}</h4>
                        <p className="text-slate-500 text-[9px] md:text-base font-medium leading-tight mt-1">{p.d}</p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
              {currentScene.types && (
                <div className="grid grid-cols-3 md:flex md:flex-col gap-2 md:gap-3 mt-2 md:mt-6">
                  {currentScene.types.map(t => (
                    <div key={t.name} className="p-2 md:p-4 bg-white border border-slate-100 rounded-xl shadow-sm flex items-center justify-center md:justify-between text-center">
                      <h5 className="font-black text-slate-900 text-[10px] sm:text-xs md:text-base uppercase tracking-widest leading-none">{t.name}</h5>
                      <MessageSquare className="w-4 h-4 text-blue-200 shrink-0 hidden md:block" />
                    </div>
                  ))}
                </div>
              )}
              {currentScene.id === 'outro' && (
                <motion.button
                  className="px-6 md:px-10 py-3 md:py-5 bg-blue-600 text-white rounded-2xl font-black uppercase tracking-widest text-[10px] md:text-sm shadow-2xl shadow-blue-100 cursor-pointer"
                  whileHover={{ scale: 1.05 }}
                  onClick={handleButtonClick}
                >
                  Start Today <ArrowRight className="w-4 h-4 inline ml-3" />
                </motion.button>
              )}
            </div>
          </motion.div>
        </AnimatePresence>

        {/* PROGRESS */}
        <div className="absolute right-4 bottom-4 md:right-10 md:bottom-10 flex flex-col items-center gap-2 z-30">
          <div className="w-[1px] h-20 md:h-32 bg-slate-100 relative overflow-hidden">
            <motion.div className="w-full bg-blue-600 absolute top-0" style={{ height: `${progress * 100}%` }} />
          </div>
          <span className="text-[10px] font-black text-blue-600 tabular-nums">{Math.round(progress * 100)}%</span>
        </div>
      </div>

      {/* Contact Form Modal — OUTSIDE pointer-events-none so it's fully interactive */}
      <AnimatePresence>
        {showForm && (
          <ContactFormModal
            isOpen={showForm}
            onClose={() => setShowForm(false)}
            onSubmit={handleFormSubmit}
          />
        )}
      </AnimatePresence>

      {/* Toast Notification — OUTSIDE pointer-events-none so it's visible and clickable */}
      <AnimatePresence>
        {showToast && (
          <motion.div
            className="fixed bottom-8 left-1/2 -translate-x-1/2 bg-blue-600 text-white px-6 py-3 rounded-xl shadow-lg z-[60] pointer-events-auto"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
          >
            Your form has been submitted – our team will contact you shortly.
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
};
