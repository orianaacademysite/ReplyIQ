import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import {
  LayoutDashboard,
  Inbox,
  BookOpen,
  Link2,
  Settings,
  LogOut,
  Sparkles,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react';
import { useState } from 'react';

const navItems = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/inbox', icon: Inbox, label: 'Inbox' },
  { to: '/knowledge-base', icon: BookOpen, label: 'Knowledge Base' },
  { to: '/integrations', icon: Link2, label: 'Integrations' },
  { to: '/settings', icon: Settings, label: 'Settings' },
];

export default function Sidebar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [collapsed, setCollapsed] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <aside
      className={`sticky top-0 h-screen bg-surface border-r border-border shrink-0 flex flex-col transition-all duration-300 z-50 shadow-sm ${
        collapsed ? 'w-[72px]' : 'w-[280px]'
      }`}
    >
      {/* Logo Section */}
      <div className="h-20 px-6 flex items-center gap-3 border-b border-border-light overflow-hidden">
        <div className="w-10 h-10 bg-white rounded-xl flex items-center justify-center shrink-0 shadow-lg shadow-slate-100">
          <img src="/logo.png" alt="Logo" className="w-7 h-7 object-contain" />
        </div>
        {!collapsed && (
          <div className="animate-fade-in">
            <h1 className="text-xl font-bold text-text-primary tracking-tight">
              Reply<span className="text-primary-600">IQ</span>
            </h1>
            <p className="text-[10px] text-text-muted font-bold uppercase tracking-wider -mt-0.5">AI assistant</p>
          </div>
        )}
      </div>

      {/* Navigation */}
      <div className="flex-1 px-4 py-8 space-y-2 overflow-y-auto">
        {navItems.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-semibold transition-all duration-200 group relative ${
                isActive
                  ? 'bg-primary-50 text-primary-700'
                  : 'text-text-secondary hover:bg-surface-secondary hover:text-text-primary'
              }`
            }
          >
            <Icon className={`w-5 h-5 shrink-0 ${collapsed ? 'mx-auto' : ''}`} />
            {!collapsed && <span className="animate-fade-in">{label}</span>}
            {!collapsed && (
              <div className="absolute right-4 opacity-0 group-hover:opacity-100 transition-opacity">
                <ChevronRight className="w-3 h-3" />
              </div>
            )}
          </NavLink>
        ))}
      </div>

      {/* AI Performance Card */}
      {!collapsed && (
        <div className="mx-4 mb-4 p-4 bg-gradient-to-br from-slate-900 to-slate-800 rounded-2xl border border-white/5 animate-fade-in shadow-xl">
          <div className="flex items-center gap-2 mb-2">
            <Sparkles className="w-4 h-4 text-primary-400" />
            <span className="text-xs font-bold text-white">Advanced AI</span>
          </div>
          <p className="text-[10px] text-slate-400 leading-relaxed font-medium">
            Powered by Gemini 2.0 Flash Lite & Qwen2.5 7B
          </p>
        </div>
      )}

      {/* User Session */}
      <div className="p-4 border-t border-border-light bg-surface-secondary/50">
        {!collapsed && user && (
          <div className="px-2 mb-3 animate-fade-in">
            <p className="text-sm font-bold text-text-primary truncate">{user.name}</p>
            <p className="text-[11px] text-text-muted truncate font-medium">{user.email}</p>
          </div>
        )}
        <button
          onClick={handleLogout}
          className="flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-bold text-danger hover:bg-red-50 transition-all w-full group"
        >
          <LogOut className={`w-5 h-5 shrink-0 ${collapsed ? 'mx-auto' : ''}`} />
          {!collapsed && <span>Logout</span>}
        </button>
      </div>

      {/* Collapse Toggle Button */}
      <button
        onClick={() => setCollapsed(!collapsed)}
        className="absolute -right-3 top-24 w-6 h-6 bg-surface border border-border rounded-full flex items-center justify-center hover:bg-primary-50 hover:border-primary-200 transition-all shadow-md group z-50"
      >
        {collapsed ? (
          <ChevronRight className="w-3.5 h-3.5 text-text-muted group-hover:text-primary-600" />
        ) : (
          <ChevronLeft className="w-3.5 h-3.5 text-text-muted group-hover:text-primary-600" />
        )}
      </button>
    </aside>
  );
}
