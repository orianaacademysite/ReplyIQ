import React, { useState } from 'react';
import { motion } from 'framer-motion';

export const ContactFormModal = ({ isOpen, onClose, onSubmit }) => {
  const [formData, setFormData] = useState({
    name: '',
    company: '',
    phone: '',
    query: ''
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (onSubmit) onSubmit(formData);
    setFormData({ name: '', company: '', phone: '', query: '' });
  };

  if (!isOpen) return null;

  return (
    <motion.div
      className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-[100] pointer-events-auto"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      onClick={onClose}
    >
      <motion.div
        className="bg-white rounded-2xl shadow-2xl p-8 w-full max-w-md mx-4"
        initial={{ scale: 0.85, opacity: 0, y: 30 }}
        animate={{ scale: 1, opacity: 1, y: 0 }}
        exit={{ scale: 0.85, opacity: 0, y: 30 }}
        transition={{ type: 'spring', damping: 25, stiffness: 300 }}
        onClick={(e) => e.stopPropagation()}
      >
        <h2 className="text-2xl font-black text-slate-900 mb-1 font-['Inter'] tracking-tight">Get in Touch</h2>
        <p className="text-sm text-slate-400 font-medium mb-6 font-['Inter']">We'd love to hear from you. Fill in your details below.</p>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-bold text-slate-500 uppercase tracking-widest mb-1.5 font-['Inter']">Your Name</label>
            <input
              type="text"
              name="name"
              placeholder="John Doe"
              value={formData.name}
              onChange={handleChange}
              required
              className="w-full border border-slate-200 rounded-xl px-4 py-3 text-sm text-slate-900 font-medium bg-slate-50/50 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all font-['Inter'] placeholder:text-slate-300"
            />
          </div>
          <div>
            <label className="block text-xs font-bold text-slate-500 uppercase tracking-widest mb-1.5 font-['Inter']">Company Name</label>
            <input
              type="text"
              name="company"
              placeholder="Acme Corp"
              value={formData.company}
              onChange={handleChange}
              required
              className="w-full border border-slate-200 rounded-xl px-4 py-3 text-sm text-slate-900 font-medium bg-slate-50/50 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all font-['Inter'] placeholder:text-slate-300"
            />
          </div>
          <div>
            <label className="block text-xs font-bold text-slate-500 uppercase tracking-widest mb-1.5 font-['Inter']">Phone Number</label>
            <input
              type="tel"
              name="phone"
              placeholder="+91 98765 43210"
              value={formData.phone}
              onChange={handleChange}
              required
              className="w-full border border-slate-200 rounded-xl px-4 py-3 text-sm text-slate-900 font-medium bg-slate-50/50 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all font-['Inter'] placeholder:text-slate-300"
            />
          </div>
          <div>
            <label className="block text-xs font-bold text-slate-500 uppercase tracking-widest mb-1.5 font-['Inter']">Your Query</label>
            <textarea
              name="query"
              placeholder="Tell us what you need help with..."
              rows={3}
              value={formData.query}
              onChange={handleChange}
              required
              className="w-full border border-slate-200 rounded-xl px-4 py-3 text-sm text-slate-900 font-medium bg-slate-50/50 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all resize-none font-['Inter'] placeholder:text-slate-300"
            />
          </div>
          <div className="flex justify-end gap-3 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="px-5 py-2.5 text-sm font-bold text-slate-500 bg-slate-100 rounded-xl hover:bg-slate-200 transition-colors cursor-pointer font-['Inter'] uppercase tracking-wider"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-6 py-2.5 text-sm font-bold text-white bg-blue-600 rounded-xl hover:bg-blue-700 shadow-lg shadow-blue-100 transition-colors cursor-pointer font-['Inter'] uppercase tracking-wider"
            >
              Submit
            </button>
          </div>
        </form>
      </motion.div>
    </motion.div>
  );
};
