import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import ReplyIQExperience from './pages/replyiq-experience/ReplyIQExperience';

export default function App() {
  return (
    <Router>
      <Routes>
        <Route path="/experience" element={<ReplyIQExperience />} />
        <Route 
          path="/login" 
          element={
            <div className="flex items-center justify-center min-h-screen bg-slate-50 text-slate-900 font-sans p-6 text-center">
              <div>
                <h1 className="text-3xl font-black mb-4">MOCK LOGIN PAGE</h1>
                <p className="text-slate-500 max-w-md">This is a standalone copy of the Product Page. Real login logic is part of the full application.</p>
                <a href="/experience" className="inline-block mt-6 px-6 py-2.5 bg-blue-600 text-white rounded-full font-bold uppercase tracking-wider text-xs">
                  Go Back to Experience
                </a>
              </div>
            </div>
          } 
        />
        <Route path="*" element={<Navigate to="/experience" replace />} />
      </Routes>
    </Router>
  );
}
