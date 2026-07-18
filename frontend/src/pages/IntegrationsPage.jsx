import { useState, useEffect } from 'react';
import { integrationAPI } from '../services/api';
import {
  Link2,
  Mail,
  Plus,
  Trash2,
  ExternalLink,
  CheckCircle2,
  AlertCircle,
  Loader2,
  X,
} from 'lucide-react';

export default function IntegrationsPage() {
  const [accounts, setAccounts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showGmailForm, setShowGmailForm] = useState(false);
  const [showZohoForm, setShowZohoForm] = useState(false);
  const [gmailCreds, setGmailCreds] = useState({ client_id: '', client_secret: '' });
  const [zohoCreds, setZohoCreds] = useState({ client_id: '', client_secret: '' });
  const [connecting, setConnecting] = useState(false);
  const [message, setMessage] = useState('');

  useEffect(() => {
    loadIntegrations();

    // Check for callback params
    const params = new URLSearchParams(window.location.search);
    if (params.get('success')) {
      setMessage(`Successfully connected ${params.get('success')}!`);
      window.history.replaceState({}, '', '/integrations');
    } else if (params.get('error')) {
      setMessage(`Connection failed: ${params.get('error')}`);
      window.history.replaceState({}, '', '/integrations');
    }
  }, []);

  const loadIntegrations = () => {
    integrationAPI.getAll()
      .then((res) => setAccounts(res.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  const handleGmailConnect = async () => {
    if (!gmailCreds.client_id || !gmailCreds.client_secret) return;
    setConnecting(true);
    try {
      const res = await integrationAPI.connectGmail(gmailCreds);
      window.location.href = res.data.auth_url;
    } catch (err) {
      setMessage('Failed to start Gmail connection');
      setConnecting(false);
    }
  };

  const handleZohoConnect = async () => {
    if (!zohoCreds.client_id || !zohoCreds.client_secret) return;
    setConnecting(true);
    try {
      const res = await integrationAPI.connectZoho(zohoCreds);
      window.location.href = res.data.auth_url;
    } catch (err) {
      setMessage('Failed to start Zoho connection');
      setConnecting(false);
    }
  };

  const handleDisconnect = async (accountId) => {
    try {
      await integrationAPI.disconnect(accountId);
      setAccounts(accounts.filter((a) => a.id !== accountId));
    } catch (err) {
      console.error('Disconnect failed:', err);
    }
  };

  return (
    <div className="animate-fade-in space-y-6 max-w-3xl">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-text-primary flex items-center gap-2">
          <Link2 className="w-6 h-6 text-primary-600" />
          Integrations
        </h1>
        <p className="text-text-muted text-sm mt-1">Connect your email accounts</p>
      </div>

      {message && (
        <div className={`p-4 rounded-xl text-sm flex items-center gap-2 ${
          message.includes('Successfully') ? 'bg-emerald-50 border border-emerald-200 text-emerald-700' : 'bg-red-50 border border-red-200 text-red-700'
        }`}>
          {message.includes('Successfully') ? <CheckCircle2 className="w-4 h-4" /> : <AlertCircle className="w-4 h-4" />}
          {message}
          <button onClick={() => setMessage('')} className="ml-auto"><X className="w-4 h-4" /></button>
        </div>
      )}

      {/* Connected Accounts */}
      {accounts.length > 0 && (
        <div className="bg-surface rounded-2xl p-6 border border-border-light">
          <h2 className="text-sm font-semibold text-text-primary uppercase tracking-wider mb-4">Connected Accounts</h2>
          <div className="space-y-3">
            {accounts.map((acc) => (
              <div key={acc.id} className="flex items-center justify-between bg-surface-secondary rounded-xl p-4 border border-border-light">
                <div className="flex items-center gap-3">
                  <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${
                    acc.provider === 'gmail' ? 'bg-red-50' : 'bg-blue-50'
                  }`}>
                    <Mail className={`w-5 h-5 ${acc.provider === 'gmail' ? 'text-red-500' : 'text-blue-500'}`} />
                  </div>
                  <div>
                    <p className="text-sm font-medium text-text-primary capitalize">{acc.provider}</p>
                    <p className="text-xs text-text-muted">{acc.email_address || 'Connected'}</p>
                  </div>
                </div>
                <button
                  onClick={() => handleDisconnect(acc.id)}
                  className="text-text-muted hover:text-danger transition-colors"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Connect New */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Gmail Card */}
        <div className="bg-surface rounded-2xl p-6 border border-border-light">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-12 h-12 bg-red-50 rounded-xl flex items-center justify-center">
              <Mail className="w-6 h-6 text-red-500" />
            </div>
            <div>
              <h3 className="text-sm font-semibold text-text-primary">Gmail</h3>
              <p className="text-xs text-text-muted">Connect via Google OAuth</p>
            </div>
          </div>

          {showGmailForm ? (
            <div className="space-y-3 animate-fade-in">
              <input
                type="text"
                value={gmailCreds.client_id}
                onChange={(e) => setGmailCreds({ ...gmailCreds, client_id: e.target.value })}
                placeholder="Google OAuth Client ID"
                className="w-full px-3 py-2 rounded-lg border border-border bg-surface-secondary text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
              <input
                type="password"
                value={gmailCreds.client_secret}
                onChange={(e) => setGmailCreds({ ...gmailCreds, client_secret: e.target.value })}
                placeholder="Google OAuth Client Secret"
                className="w-full px-3 py-2 rounded-lg border border-border bg-surface-secondary text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
              <div className="flex gap-2">
                <button
                  onClick={handleGmailConnect}
                  disabled={connecting}
                  className="flex-1 flex items-center justify-center gap-2 py-2 bg-red-500 text-white rounded-lg text-sm font-medium hover:bg-red-600 disabled:opacity-50"
                >
                  {connecting ? <Loader2 className="w-4 h-4 animate-spin" /> : <ExternalLink className="w-4 h-4" />}
                  {connecting ? 'Connecting...' : 'Connect'}
                </button>
                <button
                  onClick={() => setShowGmailForm(false)}
                  className="px-3 py-2 bg-surface-tertiary rounded-lg text-sm text-text-secondary hover:bg-gray-200"
                >
                  Cancel
                </button>
              </div>
            </div>
          ) : (
            <button
              onClick={() => setShowGmailForm(true)}
              className="w-full flex items-center justify-center gap-2 py-2.5 bg-surface-tertiary text-text-secondary rounded-xl text-sm font-medium hover:bg-gray-200 transition-colors"
            >
              <Plus className="w-4 h-4" /> Connect Gmail
            </button>
          )}
        </div>

        {/* Zoho Card */}
        <div className="bg-surface rounded-2xl p-6 border border-border-light">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-12 h-12 bg-blue-50 rounded-xl flex items-center justify-center">
              <Mail className="w-6 h-6 text-blue-500" />
            </div>
            <div>
              <h3 className="text-sm font-semibold text-text-primary">Zoho Mail</h3>
              <p className="text-xs text-text-muted">Connect via Zoho OAuth</p>
            </div>
          </div>

          {showZohoForm ? (
            <div className="space-y-3 animate-fade-in">
              <input
                type="text"
                value={zohoCreds.client_id}
                onChange={(e) => setZohoCreds({ ...zohoCreds, client_id: e.target.value })}
                placeholder="Zoho Client ID"
                className="w-full px-3 py-2 rounded-lg border border-border bg-surface-secondary text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
              <input
                type="password"
                value={zohoCreds.client_secret}
                onChange={(e) => setZohoCreds({ ...zohoCreds, client_secret: e.target.value })}
                placeholder="Zoho Client Secret"
                className="w-full px-3 py-2 rounded-lg border border-border bg-surface-secondary text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
              <div className="flex gap-2">
                <button
                  onClick={handleZohoConnect}
                  disabled={connecting}
                  className="flex-1 flex items-center justify-center gap-2 py-2 bg-blue-500 text-white rounded-lg text-sm font-medium hover:bg-blue-600 disabled:opacity-50"
                >
                  {connecting ? <Loader2 className="w-4 h-4 animate-spin" /> : <ExternalLink className="w-4 h-4" />}
                  {connecting ? 'Connecting...' : 'Connect'}
                </button>
                <button
                  onClick={() => setShowZohoForm(false)}
                  className="px-3 py-2 bg-surface-tertiary rounded-lg text-sm text-text-secondary hover:bg-gray-200"
                >
                  Cancel
                </button>
              </div>
            </div>
          ) : (
            <button
              onClick={() => setShowZohoForm(true)}
              className="w-full flex items-center justify-center gap-2 py-2.5 bg-surface-tertiary text-text-secondary rounded-xl text-sm font-medium hover:bg-gray-200 transition-colors"
            >
              <Plus className="w-4 h-4" /> Connect Zoho Mail
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
