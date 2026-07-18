import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import AppLayout from './components/AppLayout';
import LoginPage from './pages/LoginPage';
import SignupPage from './pages/SignupPage';
import DashboardPage from './pages/DashboardPage';
import InboxPage from './pages/InboxPage';
import EmailDetailPage from './pages/EmailDetailPage';
import KnowledgeBasePage from './pages/KnowledgeBasePage';
import IntegrationsPage from './pages/IntegrationsPage';
import SettingsPage from './pages/SettingsPage';
import ReplyIQExperience from './pages/replyiq-experience/ReplyIQExperience';

import { useEffect } from 'react';
import { useAuth } from './contexts/AuthContext';

export default function App() {
  return (
    <RouterWrapper>
      <AuthProvider>
        <AppContent />
      </AuthProvider>
    </RouterWrapper>
  );
}

function RouterWrapper({ children }) {
  return <Router>{children}</Router>;
}

function AppContent() {
  const { user, loading, token } = useAuth();
  
  useEffect(() => {
    console.log('[App] Auth State Changed:', { hasUser: !!user, loading, hasToken: !!token });
  }, [user, loading, token]);

  return (
    <Routes>
          {/* Public Routes */}
          <Route path="/login" element={<LoginPage />} />
          <Route path="/signup" element={<SignupPage />} />
          <Route path="/experience" element={<ReplyIQExperience />} />

          {/* Protected Routes */}
          <Route
            element={
              <ProtectedRoute>
                <AppLayout />
              </ProtectedRoute>
            }
          >
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/inbox" element={<InboxPage />} />
            <Route path="/inbox/:id" element={<EmailDetailPage />} />
            <Route path="/knowledge-base" element={<KnowledgeBasePage />} />
            <Route path="/integrations" element={<IntegrationsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Route>

          {/* Redirect */}
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}
