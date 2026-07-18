import { useState, useEffect } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { emailAPI } from '../services/api';
import {
  Sparkles,
  CheckCircle2,
  AlertCircle,
  ChevronRight,
  Inbox as InboxIcon,
  Filter,
  Search,
  Clock,
  Mail,
  Zap,
  Cpu,
  AlertTriangle,
  RotateCw
} from 'lucide-react';

const categories = [
  'All',
  'Client Request',
  'Support Email',
  'Partnership Request',
  'Promotion',
  'Newsletter',
  'Notification',
  'Manual Reply Required',
  'Replied',
  'Other',
];

const priorityColors = {
  High: 'bg-red-50 text-red-700 border-red-100',
  Medium: 'bg-amber-50 text-amber-700 border-amber-100',
  Low: 'bg-emerald-50 text-emerald-700 border-emerald-100',
};

const categoryColors = {
  'Client Request': 'bg-blue-50 text-blue-700 border-blue-100',
  'Support Email': 'bg-purple-50 text-purple-700 border-purple-100',
  'Partnership Request': 'bg-teal-50 text-teal-700 border-teal-100',
  'Promotion': 'bg-orange-50 text-orange-700 border-orange-100',
  'Newsletter': 'bg-slate-50 text-slate-700 border-slate-100',
  'Notification': 'bg-cyan-50 text-cyan-700 border-cyan-100',
  'Manual Reply Required': 'bg-orange-50 text-orange-700 border-orange-100',
  'Replied': 'bg-indigo-50 text-indigo-700 border-indigo-100',
  'Other': 'bg-slate-50 text-slate-700 border-slate-100',
};

const draftStatusBadge = {
  generated: { label: 'Draft Ready', color: 'bg-indigo-50 text-indigo-700 border-indigo-100', icon: Sparkles },
  edited: { label: 'Edited', color: 'bg-blue-50 text-blue-700 border-blue-100', icon: CheckCircle2 },
  sent: { label: 'Sent', color: 'bg-emerald-50 text-emerald-700 border-emerald-100', icon: CheckCircle2 },
  none: { label: 'No Draft', color: 'bg-slate-50 text-slate-400 border-slate-100', icon: AlertCircle },
};

export default function InboxPage() {
  const [emails, setEmails] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [lastSynced, setLastSynced] = useState(null);
  const [showFilters, setShowFilters] = useState(false);
  const [searchParams] = useSearchParams();
  const [activeCategories, setActiveCategories] = useState(() => {
    const cat = searchParams.get('category');
    return cat ? [cat] : ['All'];
  });
  const [activePriority, setActivePriority] = useState(() => {
    return searchParams.get('priority') || '';
  });
  const [searchQuery, setSearchQuery] = useState('');

  const fetchEmails = () => {
    const params = {};
    if (activeCategories.length > 0 && !activeCategories.includes('All')) {
      params.category = activeCategories.join(',');
    }
    if (activePriority) params.priority = activePriority;
    if (searchQuery) params.search = searchQuery;

    // Handle virtual status filtering
    const statusParam = searchParams.get('status');
    if (statusParam) params.status = statusParam;

    emailAPI.getAll(params)
      .then((res) => setEmails(res.data))
      .catch(() => setEmails([]))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    setLoading(true);
    fetchEmails();
  }, [activeCategories, activePriority, searchParams]);

  useEffect(() => {
    const timeout = setTimeout(() => {
      setLoading(true);
      fetchEmails();
    }, 400);
    return () => clearTimeout(timeout);
  }, [searchQuery]);

  // Auto-refresh logic (every 60 seconds, only when tab is visible)
  useEffect(() => {
    let interval;
    const startPoll = () => {
      interval = setInterval(() => {
        if (document.visibilityState === 'visible') {
          console.log('[Auto-Refresh] Polling for new emails...');
          fetchEmails();
        }
      }, 60000); // 60 seconds
    };
    startPoll();
    return () => clearInterval(interval);
  }, [activeCategories, activePriority, searchParams]);

  const handleRefresh = async () => {
    setRefreshing(true);
    try {
      const res = await emailAPI.syncEmails();
      setLastSynced(res.data.synced_at);
      if (res.data.new_emails_found > 0) {
        console.log(`[Sync] Found ${res.data.new_emails_found} new email(s)`);
      }
      fetchEmails();
    } catch (err) {
      console.error('Sync failed:', err);
      // Fallback: try legacy refresh
      try {
        await emailAPI.refreshEmails();
        fetchEmails();
      } catch (e2) {
        console.error('Refresh fallback also failed:', e2);
      }
    } finally {
      setTimeout(() => setRefreshing(false), 1000);
    }
  };

  const toggleCategory = (cat) => {
    if (cat === 'All') {
      setActiveCategories(['All']);
      return;
    }
    
    let newCats = activeCategories.filter(c => c !== 'All');
    if (newCats.includes(cat)) {
      newCats = newCats.filter(c => c !== cat);
      if (newCats.length === 0) newCats = ['All'];
    } else {
      newCats = [...newCats, cat];
    }
    setActiveCategories(newCats);
  };

  return (
    <div className="animate-fade-in space-y-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div>
          <h1 className="text-3xl font-extrabold text-text-primary tracking-tight flex items-center gap-3">
            <div className="p-2 bg-primary-100 rounded-xl">
              <InboxIcon className="w-7 h-7 text-primary-600" />
            </div>
            Smart AI Inbox
          </h1>
          <p className="text-text-muted text-sm font-medium mt-1">Intelligently categorized by your AI assistant</p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={handleRefresh}
            disabled={refreshing || loading}
            className={`p-2 rounded-xl border border-border transition-all flex items-center justify-center bg-white hover:bg-surface-secondary shadow-sm ${refreshing ? 'animate-spin' : ''}`}
            title="Refresh Inbox"
          >
            <RotateCw className={`w-5 h-5 ${refreshing ? 'text-primary-600' : 'text-text-muted'}`} />
          </button>
          {lastSynced && (
            <span className="text-[10px] text-text-muted font-medium hidden sm:inline">
              Synced {new Date(lastSynced).toLocaleTimeString()}
            </span>
          )}
          <div className="px-3 py-1 bg-surface-tertiary rounded-full text-xs font-bold text-text-muted border border-border">
            {emails.length} emails
          </div>
        </div>
      </div>

      {/* Search & Tabs */}
      <div className="space-y-4">
        <div className="relative group">
          <Search className="absolute left-5 top-1/2 -translate-y-1/2 w-5 h-5 text-text-muted group-focus-within:text-primary-600 transition-colors" />
          <input
            id="inbox-search"
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search by sender, subject or AI summary..."
            className="w-full pl-14 pr-6 py-4 rounded-2xl border border-border bg-white text-sm font-medium text-text-primary focus:outline-none focus:ring-4 focus:ring-primary-500/10 focus:border-primary-500 transition-all shadow-sm"
          />
        </div>

        {/* Action Bar: Tabs + Filter Icon */}
        <div className="flex flex-wrap items-center gap-3 pb-2">
          <div className="flex items-center gap-2">
            <button
              onClick={() => toggleCategory('All')}
              className={`px-5 py-2 rounded-xl text-xs font-bold whitespace-nowrap transition-all border ${
                activeCategories.includes('All')
                  ? 'bg-primary-600 text-white border-primary-600 shadow-lg shadow-primary-200'
                  : 'bg-white border-border text-text-secondary hover:bg-surface-secondary hover:border-slate-300'
              }`}
            >
              All
            </button>
            
            <div className="relative">
              <button 
                onClick={() => setShowFilters(!showFilters)}
                className={`flex items-center gap-2 px-4 py-2 border rounded-xl transition-all font-bold text-xs group ${showFilters ? 'bg-primary-50 border-primary-200 text-primary-600' : 'bg-white border-border text-text-muted hover:bg-surface-secondary'}`}
              >
                <Filter className={`w-4 h-4 ${showFilters ? 'text-primary-600' : 'group-hover:text-text-primary'}`} />
                Filter
                {activeCategories.filter(c => c !== 'All').length > 0 && (
                  <span className="ml-1 px-1.5 py-0.5 bg-primary-600 text-white rounded-md text-[10px]">
                    {activeCategories.filter(c => c !== 'All').length}
                  </span>
                )}
              </button>
              
              {showFilters && (
                <div className="absolute left-0 mt-2 w-64 bg-white border border-border rounded-2xl shadow-2xl z-50 p-2 animate-in fade-in slide-in-from-top-1 duration-200">
                  <p className="text-[10px] font-black text-text-muted uppercase tracking-widest p-2 mb-1">Select Categories</p>
                  <div className="max-h-72 overflow-y-auto space-y-1 p-1">
                    {categories.filter(c => c !== 'All').map((cat) => (
                      <button
                        key={cat}
                        onClick={() => toggleCategory(cat)}
                        className={`w-full text-left px-4 py-3 rounded-xl text-xs font-bold transition-all flex items-center justify-between group ${
                          activeCategories.includes(cat)
                            ? 'bg-primary-600 text-white shadow-md'
                            : 'text-text-secondary hover:bg-surface-secondary'
                        }`}
                      >
                        {cat}
                        {activeCategories.includes(cat) && <CheckCircle2 className="w-4 h-4 text-white" />}
                      </button>
                    ))}
                  </div>
                  <div className="mt-2 p-2 border-t border-border-light flex justify-between">
                    <button 
                      onClick={() => { setActiveCategories(['All']); setShowFilters(false); }}
                      className="text-[10px] font-bold text-text-muted hover:text-red-500 transition-colors"
                    >
                      Clear All
                    </button>
                    <button 
                      onClick={() => setShowFilters(false)}
                      className="text-[10px] font-bold text-primary-600 hover:text-primary-700"
                    >
                      Done
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
          
          <div className="flex flex-wrap items-center gap-2">
            {activeCategories.filter(c => c !== 'All').map(cat => (
              <div key={cat} className="flex items-center gap-2 px-3 py-1.5 bg-primary-50 border border-primary-200 rounded-lg text-[10px] font-bold text-primary-700">
                {cat}
                <button 
                  onClick={() => toggleCategory(cat)}
                  className="hover:text-primary-900 transition-colors ml-1"
                >
                  ✕
                </button>
              </div>
            ))}
            
            {activePriority && (
              <div className="flex items-center gap-2 px-3 py-1.5 bg-amber-50 border border-amber-200 rounded-lg text-[10px] font-bold text-amber-700">
                Priority: {activePriority}
                <button 
                  onClick={() => setActivePriority('')}
                  className="hover:text-amber-900 transition-colors ml-1"
                >
                  ✕
                </button>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Email List */}
      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3, 4, 5].map((i) => (
            <div key={i} className="bg-surface rounded-2xl p-5 border border-border-light animate-pulse-soft">
              <div className="h-20 bg-surface-tertiary rounded-xl" />
            </div>
          ))}
        </div>
      ) : emails.length === 0 ? (
        <div className="bg-surface rounded-2xl p-12 border border-border-light text-center">
          <Mail className="w-12 h-12 text-text-muted mx-auto mb-3" />
          <h3 className="text-lg font-semibold text-text-primary">No emails found</h3>
          <p className="text-sm text-text-muted mt-1">Connect your email account from the Integrations page</p>
        </div>
      ) : (
        <div className="space-y-2">
          {emails.map((email, i) => {
            const draft = draftStatusBadge[email.draft_status] || draftStatusBadge.none;
            const DraftIcon = draft.icon;
            return (
              <Link
                key={email.id}
                to={`/inbox/${email.id}`}
                className="block bg-surface rounded-2xl p-5 border border-border-light hover:shadow-lg hover:shadow-black/5 transition-all duration-300 group"
                style={{ animationDelay: `${i * 50}ms` }}
              >
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1.5">
                      {!email.is_read && (
                        <div className="w-2 h-2 bg-primary-500 rounded-full shrink-0" />
                      )}
                      <span className="text-sm font-semibold text-text-primary truncate">
                        {email.sender_name || email.sender}
                      </span>
                      <span className="text-xs text-text-muted flex items-center gap-1 shrink-0">
                        <Clock className="w-3 h-3" />
                        {email.received_at ? new Date(email.received_at).toLocaleDateString() : '—'}
                      </span>
                    </div>

                    <h3 className="text-sm font-medium text-text-primary mb-1 truncate">
                      {email.subject || 'No Subject'}
                    </h3>

                    {email.ai_summary && (
                      <p className="text-xs text-text-muted line-clamp-1 flex items-center gap-1 mb-2">
                        <Sparkles className="w-3 h-3 text-primary-400 shrink-0" />
                        {email.ai_summary}
                      </p>
                    )}

                    <div className="flex items-center gap-2 flex-wrap">
                      {email.ai_category && (
                        <span className={`px-2 py-0.5 rounded-full text-[10px] font-medium ${categoryColors[email.ai_category] || 'bg-slate-100 text-slate-700'}`}>
                          {email.ai_category}
                        </span>
                      )}
                      {email.draft_status === 'sent' && (
                        <div className="flex items-center gap-1.5 px-2.5 py-1 bg-indigo-100 text-indigo-700 rounded-lg text-[10px] font-black uppercase tracking-wider border border-indigo-200">
                          <CheckCircle2 className="w-3 h-3" /> Replied
                        </div>
                      )}
                      {email.draft_status === 'auto_sent' && (
                        <div className="flex items-center gap-1.5 px-2.5 py-1 bg-primary-100 text-primary-700 rounded-lg text-[10px] font-black uppercase tracking-wider border border-primary-200 shadow-sm shadow-primary-100">
                          <Sparkles className="w-3 h-3" /> Auto Replied
                        </div>
                      )}
                      {email.draft_status === 'generated' && (
                        <div className="flex items-center gap-1.5 px-2.5 py-1 bg-emerald-100 text-emerald-700 rounded-lg text-[10px] font-black uppercase tracking-wider border border-emerald-200">
                          <Zap className="w-3 h-3" /> Draft Ready
                        </div>
                      )}
                      {email.draft_status === 'none' && (
                        <div className="px-2.5 py-1 bg-slate-100 text-slate-500 rounded-lg text-[10px] font-black uppercase tracking-wider border border-slate-200">
                          No Draft
                        </div>
                      )}
                      
                      {email.ai_service && (
                        <div className={`flex items-center gap-1 px-2 py-1 rounded-lg text-[10px] font-bold border ${
                          email.ai_service === 'gemini' 
                            ? 'bg-blue-50 text-blue-600 border-blue-100' 
                            : email.ai_service === 'huggingface'
                              ? 'bg-amber-50 text-amber-600 border-amber-100'
                              : 'bg-slate-50 text-slate-500 border-slate-100'
                        }`}>
                          {email.ai_service === 'gemini' ? <Sparkles className="w-3 h-3" /> : (email.ai_service === 'local_template' ? <AlertTriangle className="w-3 h-3" /> : <Cpu className="w-3 h-3" />)}
                          {email.ai_service === 'gemini' ? 'Gemini' : email.ai_service === 'huggingface' ? 'HF' : 'Local Template'}
                        </div>
                      )}
                    </div>
                  </div>

                  <ChevronRight className="w-5 h-5 text-text-muted opacity-0 group-hover:opacity-100 transition-opacity shrink-0 mt-1" />
                </div>
              </Link>
            );
          })}
        </div>
      )}
    </div>
  );
}
