import { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { Settings, Key, User, Shield, AlertTriangle, CheckCircle, Info, RefreshCw } from 'lucide-react';
import { systemAPI, userAPI } from '../services/api';

export default function SettingsPage() {
  const { user } = useAuth();
  const [geminiKey, setGeminiKey] = useState('');
  const [hfKey, setHfKey] = useState('');
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);

  const [keyStatus, setKeyStatus] = useState({ 
    has_gemini_key: false, 
    has_huggingface_key: false,
    gemini_key_updated_at: null,
    hf_key_updated_at: null
  });
  const [updating, setUpdating] = useState(false);
  const [saveMessage, setSaveMessage] = useState('');

  useEffect(() => {
    fetchStatus();
    fetchKeyStatus();
  }, []);

  const fetchKeyStatus = async () => {
    try {
      const res = await userAPI.getAIKeys();
      setKeyStatus(res.data);
    } catch (err) {
      console.error('Error fetching key status:', err);
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return null;
    try {
      const date = new Date(dateString);
      return date.toLocaleString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      });
    } catch (e) {
      return null;
    }
  };

  const fetchStatus = async () => {
    setLoading(true);
    try {
      const response = await systemAPI.getStatus();
      setStatus(response.data);
    } catch (error) {
      console.error('Error fetching system status:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateKeys = async () => {
    setUpdating(true);
    setSaveMessage('');
    try {
      await userAPI.updateAIKeys({
        gemini_api_key: geminiKey || null,
        huggingface_api_key: hfKey || null,
      });
      setGeminiKey('');
      setHfKey('');
      setSaveMessage('Keys updated successfully! ✓');
      fetchKeyStatus();
      setTimeout(() => setSaveMessage(''), 3000);
    } catch (err) {
      console.error('Update failed:', err);
      setSaveMessage('Failed to update keys. ✗');
    } finally {
      setUpdating(false);
    }
  };

  const getStatusBanner = () => {
    if (loading || !status) return null;

    if (status.template_only) {
      return (
        <div className="bg-red-50 border border-red-200 rounded-2xl p-5 mb-6">
          <div className="flex items-start gap-4">
            <div className="p-2 bg-red-100 rounded-lg">
              <AlertTriangle className="w-6 h-6 text-red-600" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-red-900">Both AI APIs Unavailable</h3>
              <p className="text-red-700 text-xs mt-1 leading-relaxed">
                Both Gemini and Hugging Face APIs have reached their daily limits. 
                ReplyIQ will use hardcoded fallback templates for all replies until tomorrow.
              </p>
            </div>
          </div>
        </div>
      );
    }

    if (status.fallback_active) {
      return (
        <div className="bg-amber-50 border border-amber-200 rounded-2xl p-5 mb-6">
          <div className="flex items-start gap-4">
            <div className="p-2 bg-amber-100 rounded-lg">
              <Info className="w-6 h-6 text-amber-600" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-amber-900">Gemini 2.0 Flash Lite Unavailable</h3>
              <p className="text-amber-700 text-xs mt-1 leading-relaxed">
                Gemini 2.0 Flash Lite is unavailable for today. It will be available again tomorrow. 
                <span className="font-semibold text-amber-800 ml-1">Responses are currently being generated using Hugging Face API.</span>
              </p>
            </div>
          </div>
        </div>
      );
    }

    return (
      <div className="bg-success-50 border border-success-200 rounded-xl p-3 mb-6 flex items-center gap-3">
        <CheckCircle className="w-4 h-4 text-success-600" />
        <span className="text-success-800 text-xs font-medium">All AI systems are operational.</span>
      </div>
    );
  };

  return (
    <div className="animate-fade-in space-y-6 max-w-3xl">
      {/* Header */}
      <div className="flex justify-between items-end">
        <div>
          <h1 className="text-2xl font-bold text-text-primary flex items-center gap-2">
            <Settings className="w-6 h-6 text-primary-600" />
            Settings
          </h1>
          <p className="text-text-muted text-sm mt-1">Manage account and system status</p>
        </div>
        <button 
          onClick={fetchStatus}
          disabled={loading}
          className="text-xs font-medium text-primary-600 hover:text-primary-700 flex items-center gap-1.5 px-3 py-1.5 border border-border rounded-lg hover:bg-surface-secondary transition-colors"
        >
          <RefreshCw className={`w-3 h-3 ${loading ? 'animate-spin' : ''}`} />
          Refresh Status
        </button>
      </div>

      {/* System Status Banner */}
      {getStatusBanner()}

      {/* Profile */}
      <div className="bg-surface rounded-2xl p-6 border border-border-light shadow-sm">
        <div className="flex items-center gap-3 mb-4">
          <User className="w-5 h-5 text-primary-600" />
          <h2 className="text-sm font-semibold text-text-primary uppercase tracking-wider">Profile</h2>
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium text-text-muted mb-1">Name</label>
            <div className="px-4 py-2.5 rounded-xl bg-surface-secondary border border-border-light text-sm text-text-primary">
              {user?.name || '—'}
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-text-muted mb-1">Email</label>
            <div className="px-4 py-2.5 rounded-xl bg-surface-secondary border border-border-light text-sm text-text-primary">
              {user?.email || '—'}
            </div>
          </div>
        </div>
      </div>

      {/* API Keys Info */}
      <div className="bg-surface rounded-2xl p-6 border border-border-light shadow-sm">
        <div className="flex items-center gap-3 mb-4">
          <Key className="w-5 h-5 text-primary-600" />
          <h2 className="text-sm font-semibold text-text-primary uppercase tracking-wider">AI Configuration</h2>
        </div>

        <div className="bg-blue-50 border border-blue-100 rounded-xl p-4 mb-6 text-[13px] text-blue-700 leading-relaxed shadow-sm">
          <div className="flex gap-2.5">
            <Info className="w-4 h-4 flex-shrink-0 mt-0.5 text-blue-600" />
            <div>
              <strong className="block mb-0.5">Multi-Layer Fallback Active</strong>
              If Gemini (Primary) hits its rate limit, ReplyIQ automatically switches to Hugging Face (Secondary), then to local templates if both fail.
            </div>
          </div>
        </div>

        <div className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-text-primary mb-1.5 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <span className={`w-2 h-2 rounded-full ${keyStatus.has_gemini_key ? 'bg-success' : 'bg-red-400'}`} />
                Personal Gemini API Key
              </div>
              {keyStatus.has_gemini_key ? (
                <span className="text-[10px] bg-success-100 text-success-700 px-1.5 py-0.5 rounded font-bold uppercase">Integrated</span>
              ) : (
                <span className="text-[10px] bg-red-100 text-red-700 px-1.5 py-0.5 rounded font-bold uppercase">Missing</span>
              )}
            </label>
            <input
              type="password"
              value={geminiKey}
              onChange={(e) => setGeminiKey(e.target.value)}
              placeholder={keyStatus.has_gemini_key ? "•••••••••••••••• (Encrypted)" : "Enter your Gemini API Key"}
              className="w-full px-4 py-2.5 rounded-xl border border-border bg-surface-secondary text-sm text-text-primary focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all"
            />
            <p className="text-xs text-text-muted mt-1.5 italic flex justify-between items-center">
              <span>Required for primary generation. Get one at <a href="https://aistudio.google.com/app/apikey" target="_blank" rel="noreferrer" className="text-primary-600 hover:underline">Google AI Studio</a>.</span>
              {keyStatus.gemini_key_updated_at && (
                <span className="text-[10px] text-text-muted not-italic bg-surface-secondary px-2 py-0.5 rounded border border-border-light">
                  Last Modified: {formatDate(keyStatus.gemini_key_updated_at)}
                </span>
              )}
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-text-primary mb-1.5 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <span className={`w-2 h-2 rounded-full ${keyStatus.has_huggingface_key ? 'bg-success' : 'bg-red-400'}`} />
                Personal Hugging Face API Key
              </div>
              {keyStatus.has_huggingface_key ? (
                <span className="text-[10px] bg-success-100 text-success-700 px-1.5 py-0.5 rounded font-bold uppercase">Integrated</span>
              ) : (
                <span className="text-[10px] bg-red-100 text-red-700 px-1.5 py-0.5 rounded font-bold uppercase">Missing</span>
              )}
            </label>
            <input
              type="password"
              value={hfKey}
              onChange={(e) => setHfKey(e.target.value)}
              placeholder={keyStatus.has_huggingface_key ? "•••••••••••••••• (Encrypted)" : "Enter your Hugging Face API Key"}
              className="w-full px-4 py-2.5 rounded-xl border border-border bg-surface-secondary text-sm text-text-primary focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all"
            />
            <p className="text-xs text-text-muted mt-1.5 italic flex justify-between items-center">
              <span>Used for classification and fallback. Get one at <a href="https://huggingface.co/settings/tokens" target="_blank" rel="noreferrer" className="text-primary-600 hover:underline">Hugging Face Settings</a>.</span>
              {keyStatus.hf_key_updated_at && (
                <span className="text-[10px] text-text-muted not-italic bg-surface-secondary px-2 py-0.5 rounded border border-border-light">
                  Last Modified: {formatDate(keyStatus.hf_key_updated_at)}
                </span>
              )}
            </p>
          </div>

          <div className="pt-2 flex items-center justify-between border-t border-border-light mt-4">
             <span className={`text-xs font-medium transition-all ${saveMessage.includes('successfully') ? 'text-success-600' : 'text-danger'}`}>
               {saveMessage}
             </span>
             <button
                onClick={handleUpdateKeys}
                disabled={updating || (!geminiKey && !hfKey)}
                className="flex items-center gap-2 px-6 py-2 bg-primary-600 text-white rounded-xl text-sm font-medium hover:bg-primary-700 transition-colors disabled:opacity-50 shadow-md shadow-primary-200"
              >
                {updating ? 'Updating...' : 'Update API Keys'}
              </button>
          </div>
        </div>
      </div>

      {/* Security */}
      <div className="bg-surface rounded-2xl p-6 border border-border-light shadow-sm">
        <div className="flex items-center gap-3 mb-4">
          <Shield className="w-5 h-5 text-primary-600" />
          <h2 className="text-sm font-semibold text-text-primary uppercase tracking-wider">System Security</h2>
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div className="flex items-center gap-3 p-3 bg-surface-secondary rounded-xl border border-border-light/50">
            <div className="w-2 h-2 bg-success rounded-full" />
            <span className="text-xs text-text-secondary font-medium">JWT Secure</span>
          </div>
          <div className="flex items-center gap-3 p-3 bg-surface-secondary rounded-xl border border-border-light/50">
            <div className="w-2 h-2 bg-success rounded-full" />
            <span className="text-xs text-text-secondary font-medium">Fernet AES-256</span>
          </div>
        </div>
      </div>
    </div>
  );
}
