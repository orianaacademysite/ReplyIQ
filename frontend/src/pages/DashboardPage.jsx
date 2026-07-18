import { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { emailAPI, userAPI } from '../services/api';
import {
  Inbox,
  Mail,
  MailCheck,
  AlertTriangle,
  TrendingUp,
  Sparkles,
  ArrowRight,
  BarChart3,
  CheckCircle2,
  MessageSquareWarning,
  ChevronRight,
} from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';

export default function DashboardPage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [keyStatus, setKeyStatus] = useState({ has_gemini_key: false, has_huggingface_key: false });

  useEffect(() => {
    Promise.all([
      emailAPI.getStats(),
      userAPI.getAIKeys()
    ])
      .then(([statsRes, keysRes]) => {
        setStats(statsRes.data);
        setKeyStatus(keysRes.data);
      })
      .catch((err) => {
        console.error('Fetch failed:', err);
        setStats({ total: 0, unread: 0, drafts_ready: 0, high_priority: 0, medium_priority: 0, low_priority: 0, replied: 0, manual_reply: 0, categories: {} });
      })
      .finally(() => setLoading(false));
  }, []);

  const greeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return 'Good morning';
    if (hour < 17) return 'Good afternoon';
    return 'Good evening';
  };

  const statCards = [
    { label: 'Total Emails', value: stats?.total || 0, icon: Mail, color: 'text-blue-600', bg: 'bg-blue-50', link: '/inbox' },
    { label: 'Unread', value: stats?.unread || 0, icon: Inbox, color: 'text-amber-600', bg: 'bg-amber-50', link: '/inbox?status=unread' },
    { label: 'High Priority', value: stats?.high_priority || 0, icon: AlertTriangle, color: 'text-red-600', bg: 'bg-red-50', link: '/inbox?priority=High' },
    { label: 'Medium Priority', value: stats?.medium_priority || 0, icon: TrendingUp, color: 'text-amber-600', bg: 'bg-amber-50', link: '/inbox?priority=Medium' },
    { label: 'Low Priority', value: stats?.low_priority || 0, icon: CheckCircle2, color: 'text-emerald-600', bg: 'bg-emerald-50', link: '/inbox?priority=Low' },
    { label: 'Drafts Ready', value: stats?.drafts_ready || 0, icon: MailCheck, color: 'text-emerald-600', bg: 'bg-emerald-50', link: '/inbox?status=generated' },
    { label: 'Replied', value: stats?.replied || 0, icon: CheckCircle2, color: 'text-indigo-600', bg: 'bg-indigo-50', link: '/inbox?category=Replied' },
    { label: 'Auto Replied', value: stats?.auto_replied || 0, icon: Sparkles, color: 'text-primary-600', bg: 'bg-primary-50', link: '/inbox?status=auto_sent' },
  ];

  return (
    <div className="animate-fade-in space-y-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-text-primary tracking-tight">
            {greeting()}, {user?.name?.split(' ')[0]} 👋
          </h1>
          <p className="text-text-muted text-sm font-medium mt-1">Here's your email overview for today</p>
        </div>
        <Link
          to="/inbox"
          className="inline-flex items-center gap-2 px-6 py-3 bg-primary-600 text-white rounded-xl text-sm font-bold hover:bg-primary-700 transition-all shadow-lg shadow-primary-200 hover:-translate-y-0.5 active:translate-y-0"
        >
          Open Inbox <ArrowRight className="w-4 h-4" />
        </Link>
      </div>

      {/* API Key Warning */}
      {!loading && (!keyStatus.has_gemini_key || !keyStatus.has_huggingface_key) && (
        <div className="bg-amber-50 border border-amber-200 rounded-2xl p-5 shadow-sm animate-in fade-in slide-in-from-top-4 duration-500">
          <div className="flex items-start gap-4">
            <div className="p-3 bg-amber-100 rounded-xl">
              <AlertTriangle className="w-6 h-6 text-amber-600" />
            </div>
            <div className="flex-1">
              <h3 className="text-sm font-bold text-amber-900 uppercase tracking-tight">AI Integration Required</h3>
              <p className="text-amber-700 text-xs mt-1 leading-relaxed max-w-2xl">
                Personal API keys are missing for {!keyStatus.has_gemini_key && 'Gemini'} {!keyStatus.has_gemini_key && !keyStatus.has_huggingface_key && 'and'} {!keyStatus.has_huggingface_key && 'Hugging Face'}. 
                AI draft generation and classification will use limited system fallbacks until you integrate your own keys.
              </p>
            </div>
            <Link
              to="/settings"
              className="px-4 py-2 bg-amber-600 text-white rounded-lg text-xs font-bold hover:bg-amber-700 transition-colors shadow-sm self-center"
            >
              Setup Keys
            </Link>
          </div>
        </div>
      )}

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {loading ? (
          [1, 2, 3, 4, 5, 6, 7, 8].map((i) => (
            <div key={i} className="premium-card p-6 h-32 animate-pulse-soft rounded-2xl" />
          ))
        ) : (
          statCards.map(({ label, value, icon: Icon, color, bg, link }, i) => (
            <Link
              key={label}
              to={link}
              className="premium-card p-6 rounded-2xl group flex flex-col justify-between hover:shadow-md transition-all active:scale-[0.98]"
              style={{ animationDelay: `${i * 100}ms` }}
            >
              <div className="flex items-center justify-between mb-4">
                <div className={`w-12 h-12 ${bg} rounded-xl flex items-center justify-center transition-transform group-hover:scale-110 duration-300`}>
                  <Icon className={`w-6 h-6 ${color}`} />
                </div>
                <div className="p-1 px-2 bg-surface-tertiary rounded-lg text-[10px] font-bold text-text-muted flex items-center gap-1">
                  <TrendingUp className="w-3 h-3" /> Live
                </div>
              </div>
              <div>
                <p className="text-3xl font-extrabold text-text-primary leading-none">{value}</p>
                <p className="text-[11px] text-text-muted mt-2 font-extrabold uppercase tracking-wider">{label}</p>
              </div>
            </Link>
          ))
        )}
      </div>

      <div className="pt-8 mt-12 border-t border-border-light">
        {/* AI Intelligence Panel - Moved to bottom */}
        <div className="bg-slate-900 rounded-3xl p-8 text-white shadow-2xl relative overflow-hidden flex flex-col md:flex-row items-center justify-between">
          <div className="absolute top-0 right-0 w-48 h-48 bg-primary-500/20 blur-[100px] rounded-full" />
          
          <div className="relative z-10 flex flex-col md:flex-row items-center gap-8 w-full">
            <div className="flex items-center gap-4">
              <div className="p-3 bg-white/10 rounded-2xl backdrop-blur-md">
                <Sparkles className="w-8 h-8 text-primary-400" />
              </div>
              <div>
                <h2 className="text-2xl font-black">AI Intelligence</h2>
                <p className="text-[10px] text-slate-400 font-bold uppercase tracking-widest mt-0.5">Neural Operations Active</p>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-8 flex-1 px-4 border-l border-white/10">
              <div className="py-2">
                <p className="text-[10px] font-black text-primary-400 uppercase tracking-widest mb-1">Queue Status</p>
                <p className="text-3xl font-black tracking-tighter">{stats?.drafts_ready || 0} Ready</p>
              </div>

              {(stats?.manual_reply || 0) > 0 && (
                <div className="flex items-center gap-3 p-4 bg-orange-500/10 border border-orange-500/20 rounded-2xl">
                  <MessageSquareWarning className="w-6 h-6 text-orange-400 shrink-0" />
                  <div>
                    <p className="text-sm font-black text-orange-300">{stats.manual_reply} Large Emails</p>
                    <p className="text-[10px] text-slate-400">Manual review required</p>
                  </div>
                </div>
              )}

              <div className="p-4 bg-white/5 rounded-2xl border border-white/10 backdrop-blur-md flex gap-8 ml-auto">
                <div className="text-center">
                  <p className="text-[10px] text-primary-400 font-black uppercase mb-1">Extraction</p>
                  <p className="text-xs font-bold font-mono">HF BART</p>
                </div>
                <div className="text-center">
                  <p className="text-[10px] text-primary-400 font-black uppercase mb-1">Generation</p>
                  <p className="text-xs font-bold font-mono">Gemini 2.0 Flash Lite</p>
                </div>
              </div>
            </div>

            <Link
              to="/inbox"
              className="py-4 px-10 bg-white text-slate-900 rounded-2xl text-sm font-black hover:bg-slate-100 transition-all shadow-xl whitespace-nowrap active:scale-95"
            >
              Go to Inbox →
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
