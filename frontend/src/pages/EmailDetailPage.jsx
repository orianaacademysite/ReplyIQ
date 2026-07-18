import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { emailAPI } from '../services/api';
import {
  ArrowLeft,
  Sparkles,
  Send,
  RefreshCw,
  Edit3,
  Clock,
  Tag,
  AlertTriangle,
  User,
  Copy,
  Check,
  MessageSquareWarning,
  Cpu,
  Zap
} from 'lucide-react';

const AIServiceBadge = ({ service }) => {
  if (service === 'gemini') {
    return (
      <div className="flex items-center gap-1.5 px-3 py-1 bg-blue-50 text-blue-600 rounded-full text-[10px] font-bold border border-blue-100 shadow-sm">
        <Sparkles className="w-3.5 h-3.5" /> Gemini 2.0 Flash Lite
      </div>
    );
  }
  if (service === 'huggingface') {
    return (
      <div className="flex items-center gap-1.5 px-3 py-1 bg-amber-50 text-amber-600 rounded-full text-[10px] font-bold border border-amber-100 shadow-sm">
        <Cpu className="w-3.5 h-3.5" /> HF Qwen
      </div>
    );
  }
  if (service === 'local_template') {
    return (
      <div className="flex items-center gap-1.5 px-3 py-1 bg-slate-50 text-slate-600 rounded-full text-[10px] font-bold border border-slate-100 shadow-sm">
        <AlertTriangle className="w-3.5 h-3.5" /> Local Template
      </div>
    );
  }
  if (service === 'fallback') {
    return (
      <div className="flex items-center gap-1.5 px-3 py-1 bg-slate-50 text-slate-600 rounded-full text-[10px] font-bold border border-slate-100 shadow-sm">
        <AlertTriangle className="w-3.5 h-3.5" /> Fallback
      </div>
    );
  }
  return null;
};

export default function EmailDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [email, setEmail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [replies, setReplies] = useState(null);
  const [selectedReply, setSelectedReply] = useState('');
  const [editing, setEditing] = useState(false);
  const [sending, setSending] = useState(false);
  const [regenerating, setRegenerating] = useState(false);
  const [copied, setCopied] = useState(false);
  const [sendSuccess, setSendSuccess] = useState(false);

  useEffect(() => {
    emailAPI.getById(id)
      .then((res) => {
        setEmail(res.data);
        if (res.data.draft_reply) {
          setSelectedReply(res.data.draft_reply);
        }
      })
      .catch(() => navigate('/inbox'))
      .finally(() => setLoading(false));
  }, [id]);

  const handleRegenerate = async () => {
    setRegenerating(true);
    try {
      const res = await emailAPI.regenerateReply(id);
      setReplies(res.data);
      // Default to the friendly variant after regeneration
      setSelectedReply(res.data.friendly_reply);
    } catch (err) {
      console.error('Regenerate failed:', err);
    } finally {
      setRegenerating(false);
    }
  };

  const handleSend = async () => {
    if (!selectedReply.trim()) return;
    setSending(true);
    try {
      await emailAPI.sendReply(id, { reply_text: selectedReply });
      setSendSuccess(true);
      setTimeout(() => navigate('/inbox'), 2000);
    } catch (err) {
      console.error('Send failed:', err);
    } finally {
      setSending(false);
    }
  };

  const handleCopy = () => {
    navigator.clipboard.writeText(selectedReply);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (loading) {
    return (
      <div className="animate-fade-in space-y-4">
        <div className="h-8 w-32 bg-surface-tertiary rounded-lg animate-pulse-soft" />
        <div className="bg-surface rounded-2xl p-6 border border-border-light animate-pulse-soft">
          <div className="h-64 bg-surface-tertiary rounded-xl" />
        </div>
      </div>
    );
  }

  if (!email) return null;

  const isManualReply = email?.ai_category === 'Manual Reply Required';
  const priorityColors = { High: 'text-red-600 bg-red-50', Medium: 'text-amber-600 bg-amber-50', Low: 'text-green-600 bg-green-50' };

  return (
    <div className="animate-fade-in space-y-5 max-w-4xl">
      {/* Back Button */}
      <button
        onClick={() => navigate('/inbox')}
        className="flex items-center gap-2 text-sm text-text-secondary hover:text-text-primary transition-colors"
      >
        <ArrowLeft className="w-4 h-4" />
        Back to Inbox
      </button>

      {/* Success Banner */}
      {sendSuccess && (
        <div className="fixed top-24 left-1/2 -translate-x-1/2 z-[100] p-4 bg-emerald-600 text-white shadow-2xl rounded-2xl flex items-center gap-3 animate-in fade-in slide-in-from-top-4 duration-300 min-w-[320px]">
          <div className="bg-white/20 p-2 rounded-full">
            <Check className="w-5 h-5" />
          </div>
          <div>
            <p className="font-bold">Sent Successfully!</p>
            <p className="text-xs opacity-90 text-emerald-50">Redirecting to your smart inbox...</p>
          </div>
        </div>
      )}

      {/* Manual Reply Warning Banner */}
      {isManualReply && (
        <div className="p-4 bg-orange-50 border border-orange-200 rounded-xl text-sm text-orange-700 flex items-center gap-3">
          <MessageSquareWarning className="w-5 h-5 shrink-0" />
          <div>
            <p className="font-semibold">Manual Reply Required</p>
            <p className="text-xs mt-0.5 opacity-80">
              This email is too long for AI auto-reply. Please compose your reply manually in the editor below.
            </p>
          </div>
        </div>
      )}

      {/* Email Header */}
      <div className="bg-surface rounded-2xl p-6 border border-border-light">
        <div className="flex items-start justify-between mb-4">
          <div>
            <h1 className="text-xl font-bold text-text-primary mb-2">{email.subject || 'No Subject'}</h1>
            <div className="flex items-center gap-3 text-sm text-text-secondary">
              <span className="flex items-center gap-1.5">
                <User className="w-4 h-4" />
                {email.sender_name || email.sender}
              </span>
              <span className="flex items-center gap-1.5">
                <Clock className="w-4 h-4" />
                {email.received_at ? new Date(email.received_at).toLocaleString() : '—'}
              </span>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {email.ai_priority && (
              <span className={`px-3 py-1 rounded-full text-xs font-medium ${priorityColors[email.ai_priority] || 'bg-gray-50 text-gray-600'}`}>
                {email.ai_priority} Priority
              </span>
            )}
            {email.ai_category && (
              <span className="px-3 py-1 rounded-full text-xs font-medium bg-primary-50 text-primary-700">
                {email.ai_category}
              </span>
            )}
          </div>
        </div>

        {/* AI Summary */}
        {email.ai_summary && (
          <div className="bg-gradient-to-r from-primary-50 to-purple-50 rounded-xl p-4 mb-4 border border-primary-100">
            <div className="flex items-center gap-2 mb-1">
              <Sparkles className="w-4 h-4 text-primary-600" />
              <span className="text-xs font-semibold text-primary-700">AI Summary</span>
            </div>
            <p className="text-sm text-text-secondary">{email.ai_summary}</p>
          </div>
        )}

        {/* Original Email Body */}
        <div className="border-t border-border-light pt-4">
          <h3 className="text-sm font-semibold text-text-primary mb-2">Original Email</h3>
          <div className="text-sm text-text-secondary whitespace-pre-wrap leading-relaxed max-h-64 overflow-y-auto">
            {email.body || email.snippet || 'No body content'}
          </div>
        </div>
      </div>

      {/* Reply Section */}
      <div className="bg-surface rounded-2xl p-6 border border-border-light">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-3">
            <div className={`p-2 rounded-xl scale-90 ${email.ai_service === 'gemini' ? 'bg-blue-50 text-blue-600' : email.ai_service === 'huggingface' ? 'bg-amber-50 text-amber-600' : 'bg-primary-50 text-primary-600'}`}>
              {email.ai_service === 'huggingface' ? <Cpu className="w-5 h-5" /> : <Sparkles className="w-5 h-5" />}
            </div>
            <div>
              <h2 className="text-lg font-extrabold text-text-primary">AI Suggested Reply</h2>
              <p className="text-[10px] text-text-muted font-bold uppercase tracking-tight">
                Generated by {
                  email.ai_service === 'huggingface' ? 'Hugging Face Qwen2.5-7B-Instruct' : 
                  email.ai_service === 'local_template' ? 'ReplyIQ Local Engine' :
                  email.ai_service === 'fallback' ? 'Smart Fallback Engine' : 
                  'Google Gemini 2.0 Flash Lite'
                }
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {(replies?.ai_service || email.ai_service) && <AIServiceBadge service={replies?.ai_service || email.ai_service} />}
          </div>
        </div>

        {/* Reply Options */}
        {replies && (
          <div className="grid grid-cols-3 gap-2 mb-4">
            {[
              { key: 'short_reply', label: 'Short' },
              { key: 'friendly_reply', label: 'Friendly' },
              { key: 'detailed_reply', label: 'Detailed' },
            ].map(({ key, label }) => (
              <button
                key={key}
                onClick={() => { setSelectedReply(replies[key]); setEditing(false); }}
                className={`px-3 py-2 rounded-xl text-xs font-medium transition-all ${
                  selectedReply === replies[key]
                    ? 'bg-primary-600 text-white shadow-md'
                    : 'bg-surface-tertiary text-text-secondary hover:bg-primary-50'
                }`}
              >
                {label}
              </button>
            ))}
          </div>
        )}

        {/* Reply Content */}
        <div className="relative">
          {editing ? (
            <textarea
              value={selectedReply}
              onChange={(e) => setSelectedReply(e.target.value)}
              className="w-full min-h-[160px] p-4 rounded-xl border border-border bg-surface-secondary text-sm text-text-primary focus:outline-none focus:ring-2 focus:ring-primary-500 resize-y"
            />
          ) : (
            <div className="p-4 rounded-xl bg-surface-secondary border border-border-light text-sm text-text-secondary whitespace-pre-wrap min-h-[120px]">
              {selectedReply || 'Click "Regenerate" to generate AI reply suggestions'}
            </div>
          )}
        </div>

        {/* Actions */}
        <div className="flex items-center justify-between mt-4">
          <div className="flex items-center gap-2">
            <button
              onClick={() => setEditing(!editing)}
              className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-sm font-medium text-text-secondary bg-surface-tertiary hover:bg-gray-200 transition-colors"
            >
              <Edit3 className="w-4 h-4" />
              {editing ? 'Preview' : 'Edit'}
            </button>
            <button
              onClick={handleCopy}
              className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-sm font-medium text-text-secondary bg-surface-tertiary hover:bg-gray-200 transition-colors"
            >
              {copied ? <Check className="w-4 h-4 text-success" /> : <Copy className="w-4 h-4" />}
              {copied ? 'Copied!' : 'Copy'}
            </button>
          </div>
          <button
            onClick={handleSend}
            disabled={sending || !selectedReply.trim()}
            className="flex items-center gap-2 px-6 py-2.5 bg-gradient-to-r from-primary-600 to-primary-700 text-white rounded-xl text-sm font-semibold hover:from-primary-700 hover:to-primary-800 transition-all disabled:opacity-50 shadow-lg shadow-primary-200"
          >
            {sending ? (
              <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
            ) : (
              <Send className="w-4 h-4" />
            )}
            {sending ? 'Sending...' : 'Send Reply'}
          </button>
        </div>
      </div>
    </div>
  );
}
