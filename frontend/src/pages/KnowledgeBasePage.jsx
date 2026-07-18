import { useState, useEffect } from 'react';
import { knowledgeAPI } from '../services/api';
import {
  BookOpen,
  Save,
  Plus,
  Trash2,
  Edit3,
  MessageSquare,
  Building2,
  Palette,
  PenTool,
  FileText,
  X,
  Flag,
  Zap,
} from 'lucide-react';

export default function KnowledgeBasePage() {
  const [kb, setKb] = useState({ company_name: '', tone: 'Professional and friendly', signature: '', business_description: '' });
  const [faqs, setFaqs] = useState([]);
  const [priorityKeywords, setPriorityKeywords] = useState([]);
  const [autoReplyRules, setAutoReplyRules] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [newFaq, setNewFaq] = useState({ question: '', answer: '' });
  const [newPriorityKeyword, setNewPriorityKeyword] = useState({ keyword: '', priority_level: 'High' });
  const [newAutoReplyRule, setNewAutoReplyRule] = useState({ rule_text: '' });
  const [showAddFaq, setShowAddFaq] = useState(false);
  const [showAddPriorityKeyword, setShowAddPriorityKeyword] = useState(false);
  const [showAddAutoReplyRule, setShowAddAutoReplyRule] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);

  useEffect(() => {
    Promise.all([
      knowledgeAPI.get(),
      knowledgeAPI.getPriorityKeywords(),
      knowledgeAPI.getAutoReplyRules()
    ])
      .then(([kbRes, pkRes, arRes]) => {
        if (kbRes.data.knowledge_base) {
          setKb(prev => ({ ...prev, ...kbRes.data.knowledge_base }));
        }
        setFaqs(kbRes.data.faqs || []);
        setPriorityKeywords(pkRes.data || []);
        setAutoReplyRules(arRes.data || []);
      })
      .catch((err) => console.error('Load failed:', err))
      .finally(() => setLoading(false));
  }, []);

  const handleSave = async () => {
    setSaving(true);
    try {
      await knowledgeAPI.save(kb);
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 3000);
    } catch (err) {
      console.error('Save failed:', err);
    } finally {
      setSaving(false);
    }
  };

  const handleAddFaq = async () => {
    if (!newFaq.question.trim() || !newFaq.answer.trim()) return;
    try {
      const res = await knowledgeAPI.addFaq(newFaq);
      setFaqs([...faqs, res.data]);
      setNewFaq({ question: '', answer: '' });
      setShowAddFaq(false);
    } catch (err) {
      console.error('Add FAQ failed:', err);
    }
  };

  const handleDeleteFaq = async (faqId) => {
    try {
      await knowledgeAPI.deleteFaq(faqId);
      setFaqs(faqs.filter((f) => f.id !== faqId));
    } catch (err) {
      console.error('Delete FAQ failed:', err);
    }
  };

  const handleAddPriorityKeyword = async () => {
    if (!newPriorityKeyword.keyword.trim()) return;
    try {
      const res = await knowledgeAPI.addPriorityKeyword(newPriorityKeyword);
      setPriorityKeywords([...priorityKeywords, res.data]);
      setNewPriorityKeyword({ keyword: '', priority_level: 'High' });
      setShowAddPriorityKeyword(false);
    } catch (err) {
      console.error('Add Priority Keyword failed:', err);
    }
  };

  const handleDeletePriorityKeyword = async (id) => {
    try {
      await knowledgeAPI.deletePriorityKeyword(id);
      setPriorityKeywords(priorityKeywords.filter((pk) => pk.id !== id));
    } catch (err) {
      console.error('Delete Priority Keyword failed:', err);
    }
  };

  const handleAddAutoReplyRule = async () => {
    if (!newAutoReplyRule.rule_text.trim()) return;
    try {
      const res = await knowledgeAPI.addAutoReplyRule(newAutoReplyRule);
      setAutoReplyRules([...autoReplyRules, res.data]);
      setNewAutoReplyRule({ rule_text: '' });
      setShowAddAutoReplyRule(false);
    } catch (err) {
      console.error('Add AutoReply Rule failed:', err);
    }
  };

  const handleDeleteAutoReplyRule = async (id) => {
    try {
      await knowledgeAPI.deleteAutoReplyRule(id);
      setAutoReplyRules(autoReplyRules.filter((r) => r.id !== id));
    } catch (err) {
      console.error('Delete AutoReply Rule failed:', err);
    }
  };

  if (loading) {
    return (
      <div className="animate-fade-in space-y-4">
        <div className="h-8 w-48 bg-surface-tertiary rounded-lg animate-pulse-soft" />
        <div className="bg-surface rounded-2xl p-6 border border-border-light animate-pulse-soft">
          <div className="h-64 bg-surface-tertiary rounded-xl" />
        </div>
      </div>
    );
  }

  const fields = [
    { key: 'company_name', label: 'Company Name', icon: Building2, placeholder: 'e.g. ABC Tech', type: 'input' },
    { key: 'tone', label: 'Reply Tone', icon: Palette, placeholder: 'e.g. Professional and friendly', type: 'input' },
    { key: 'business_description', label: 'Business Description', icon: FileText, placeholder: 'Describe your business...', type: 'textarea' },
    { key: 'signature', label: 'Email Signature', icon: PenTool, placeholder: 'Thanks & Regards\nYour Team', type: 'textarea' },
  ];

  return (
    <div className="animate-fade-in space-y-6 max-w-3xl">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-text-primary flex items-center gap-2">
            <BookOpen className="w-6 h-6 text-primary-600" />
            Knowledge Base
          </h1>
          <p className="text-text-muted text-sm mt-1">Customize how AI generates replies</p>
        </div>
        <button
          onClick={handleSave}
          disabled={saving}
          className="flex items-center gap-2 px-5 py-2 bg-primary-600 text-white rounded-xl text-sm font-medium hover:bg-primary-700 transition-colors disabled:opacity-50 shadow-md shadow-primary-200"
        >
          <Save className="w-4 h-4" />
          {saving ? 'Saving...' : saveSuccess ? 'Saved ✓' : 'Save Changes'}
        </button>
      </div>

      {/* Company Info */}
      <div className="bg-surface rounded-2xl p-6 border border-border-light space-y-5">
        <h2 className="text-sm font-semibold text-text-primary uppercase tracking-wider">Company Information</h2>
        {fields.map(({ key, label, icon: Icon, placeholder, type }) => (
          <div key={key}>
            <label className="flex items-center gap-2 text-sm font-medium text-text-primary mb-1.5">
              <Icon className="w-4 h-4 text-text-muted" />
              {label}
            </label>
            {type === 'textarea' ? (
              <textarea
                value={kb[key] || ''}
                onChange={(e) => setKb({ ...kb, [key]: e.target.value })}
                placeholder={placeholder}
                rows={3}
                className="w-full px-4 py-2.5 rounded-xl border border-border bg-surface-secondary text-sm text-text-primary focus:outline-none focus:ring-2 focus:ring-primary-500 resize-y transition-all"
              />
            ) : (
              <input
                type="text"
                value={kb[key] || ''}
                onChange={(e) => setKb({ ...kb, [key]: e.target.value })}
                placeholder={placeholder}
                className="w-full px-4 py-2.5 rounded-xl border border-border bg-surface-secondary text-sm text-text-primary focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all"
              />
            )}
          </div>
        ))}
      </div>

      {/* FAQs */}
      <div className="bg-surface rounded-2xl p-6 border border-border-light">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-sm font-semibold text-text-primary uppercase tracking-wider flex items-center gap-2">
            <MessageSquare className="w-4 h-4 text-primary-600" />
            FAQs
          </h2>
          <button
            onClick={() => setShowAddFaq(true)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium text-primary-600 bg-primary-50 hover:bg-primary-100 transition-colors"
          >
            <Plus className="w-3.5 h-3.5" /> Add FAQ
          </button>
        </div>

        {showAddFaq && (
          <div className="bg-primary-50 rounded-xl p-4 mb-4 border border-primary-100 animate-fade-in">
            <div className="flex items-center justify-between mb-3">
              <span className="text-sm font-medium text-primary-700">New FAQ</span>
              <button onClick={() => setShowAddFaq(false)}>
                <X className="w-4 h-4 text-text-muted" />
              </button>
            </div>
            <input
              type="text"
              value={newFaq.question}
              onChange={(e) => setNewFaq({ ...newFaq, question: e.target.value })}
              placeholder="Question"
              className="w-full px-3 py-2 rounded-lg border border-primary-200 bg-white text-sm mb-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
            <textarea
              value={newFaq.answer}
              onChange={(e) => setNewFaq({ ...newFaq, answer: e.target.value })}
              placeholder="Answer"
              rows={2}
              className="w-full px-3 py-2 rounded-lg border border-primary-200 bg-white text-sm mb-2 focus:outline-none focus:ring-2 focus:ring-primary-500 resize-y"
            />
            <button
              onClick={handleAddFaq}
              className="px-4 py-1.5 bg-primary-600 text-white rounded-lg text-xs font-medium hover:bg-primary-700"
            >
              Add
            </button>
          </div>
        )}

        {faqs.length === 0 ? (
          <p className="text-sm text-text-muted">No FAQs added yet. Add FAQs to help AI generate more accurate replies.</p>
        ) : (
          <div className="space-y-3">
            {faqs.map((faq) => (
              <div key={faq.id} className="bg-surface-secondary rounded-xl p-4 border border-border-light group">
                <div className="flex items-start justify-between">
                  <div>
                    <p className="text-sm font-medium text-text-primary mb-1">Q: {faq.question}</p>
                    <p className="text-sm text-text-secondary">A: {faq.answer}</p>
                  </div>
                  <button
                    onClick={() => handleDeleteFaq(faq.id)}
                    className="text-text-muted hover:text-danger opacity-0 group-hover:opacity-100 transition-all"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Priority Keywords */}
      <div className="bg-surface rounded-2xl p-6 border border-border-light">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-sm font-semibold text-text-primary uppercase tracking-wider flex items-center gap-2">
            <Flag className="w-4 h-4 text-primary-600" />
            Priority Keywords
          </h2>
          <button
            onClick={() => setShowAddPriorityKeyword(true)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium text-primary-600 bg-primary-50 hover:bg-primary-100 transition-colors"
          >
            <Plus className="w-3.5 h-3.5" /> Add Keyword
          </button>
        </div>

        {showAddPriorityKeyword && (
          <div className="bg-primary-50 rounded-xl p-4 mb-4 border border-primary-100 animate-fade-in">
            <div className="flex items-center justify-between mb-3">
              <span className="text-sm font-medium text-primary-700">New Priority Rule</span>
              <button onClick={() => setShowAddPriorityKeyword(false)}>
                <X className="w-4 h-4 text-text-muted" />
              </button>
            </div>
            <div className="flex gap-2">
              <input
                type="text"
                value={newPriorityKeyword.keyword}
                onChange={(e) => setNewPriorityKeyword({ ...newPriorityKeyword, keyword: e.target.value })}
                placeholder="Keyword (e.g. Urgent, Billing)"
                className="flex-1 px-3 py-2 rounded-lg border border-primary-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
              <select
                value={newPriorityKeyword.priority_level}
                onChange={(e) => setNewPriorityKeyword({ ...newPriorityKeyword, priority_level: e.target.value })}
                className="px-3 py-2 rounded-lg border border-primary-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="High">High</option>
                <option value="Medium">Medium</option>
                <option value="Low">Low</option>
              </select>
              <button
                onClick={handleAddPriorityKeyword}
                className="px-4 py-2 bg-primary-600 text-white rounded-lg text-xs font-medium hover:bg-primary-700"
              >
                Add
              </button>
            </div>
            <p className="text-[10px] text-text-muted mt-2 italic">Emails containing this keyword will be assigned the chosen priority level.</p>
          </div>
        )}

        {priorityKeywords.length === 0 ? (
          <p className="text-sm text-text-muted">No custom priority keywords yet. Add keywords to automatically prioritize specific topics.</p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {priorityKeywords.map((pk) => (
              <div key={pk.id} className="bg-surface-secondary rounded-xl p-3 border border-border-light group flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase ${
                    pk.priority_level === 'High' ? 'bg-danger/10 text-danger' :
                    pk.priority_level === 'Medium' ? 'bg-warning/10 text-warning' :
                    'bg-success/10 text-success'
                  }`}>
                    {pk.priority_level}
                  </span>
                  <span className="text-sm font-medium text-text-primary">{pk.keyword}</span>
                </div>
                <button
                  onClick={() => handleDeletePriorityKeyword(pk.id)}
                  className="text-text-muted hover:text-danger opacity-0 group-hover:opacity-100 transition-all"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* AutoReply Rules */}
      <div className="bg-surface rounded-2xl p-6 border border-border-light">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-sm font-semibold text-text-primary uppercase tracking-wider flex items-center gap-2">
            <Zap className="w-4 h-4 text-primary-600" />
            AutoReply Rules
          </h2>
          <button
            onClick={() => setShowAddAutoReplyRule(true)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium text-primary-600 bg-primary-50 hover:bg-primary-100 transition-colors"
          >
            <Plus className="w-3.5 h-3.5" /> Add Rule
          </button>
        </div>

        {showAddAutoReplyRule && (
          <div className="bg-primary-50 rounded-xl p-4 mb-4 border border-primary-100 animate-fade-in">
            <div className="flex items-center justify-between mb-3">
              <span className="text-sm font-medium text-primary-700">New AutoReply Rule</span>
              <button onClick={() => setShowAddAutoReplyRule(false)}>
                <X className="w-4 h-4 text-text-muted" />
              </button>
            </div>
            <div className="flex gap-2">
              <input
                type="text"
                value={newAutoReplyRule.rule_text}
                onChange={(e) => setNewAutoReplyRule({ ...newAutoReplyRule, rule_text: e.target.value })}
                placeholder="Core idea (e.g. absence in today's session)"
                className="flex-1 px-4 py-2 rounded-xl border border-primary-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
              <button
                onClick={handleAddAutoReplyRule}
                className="px-5 py-2 bg-primary-600 text-white rounded-xl text-xs font-medium hover:bg-primary-700"
              >
                Add Rule
              </button>
            </div>
            <p className="text-[10px] text-text-muted mt-2 italic">Emails matching this core idea will be replied to and sent automatically.</p>
          </div>
        )}

        {autoReplyRules.length === 0 ? (
          <p className="text-sm text-text-muted">No auto-reply rules yet. Add rules to immediately respond to common inquiries.</p>
        ) : (
          <div className="space-y-3">
            {autoReplyRules.map((rule) => (
              <div key={rule.id} className="bg-surface-secondary rounded-xl p-4 border border-border-light group flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <Zap className="w-4 h-4 text-primary-500" />
                  <span className="text-sm font-medium text-text-primary italic">"{rule.rule_text}"</span>
                </div>
                <button
                  onClick={() => handleDeleteAutoReplyRule(rule.id)}
                  className="text-text-muted hover:text-danger opacity-0 group-hover:opacity-100 transition-all p-1.5"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
