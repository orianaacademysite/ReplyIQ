import { createContext, useContext, useState, useEffect } from 'react';
import { authAPI } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('replyiq_token'));
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    console.log('[AuthContext] Effect running, token:', !!token);
    if (token) {
      console.log('[AuthContext] Calling getMe...');
      authAPI.getMe()
        .then((res) => {
          console.log('[AuthContext] getMe success:', res.data.email);
          setUser(res.data);
        })
        .catch((err) => {
          console.error('[AuthContext] getMe failed:', err.message);
          localStorage.removeItem('replyiq_token');
          localStorage.removeItem('replyiq_user');
          setToken(null);
        })
        .finally(() => {
          console.log('[AuthContext] Loading set to false');
          setLoading(false);
        });
    } else {
      console.log('[AuthContext] No token, loading set to false');
      setLoading(false);
    }
  }, [token]);

  const login = async (email, password) => {
    const res = await authAPI.login({ email, password });
    const { access_token, user: userData } = res.data;
    localStorage.setItem('replyiq_token', access_token);
    localStorage.setItem('replyiq_user', JSON.stringify(userData));
    setToken(access_token);
    setUser(userData);
    return userData;
  };

  const signup = async (name, email, password) => {
    const res = await authAPI.signup({ name, email, password });
    const { access_token, user: userData } = res.data;
    localStorage.setItem('replyiq_token', access_token);
    localStorage.setItem('replyiq_user', JSON.stringify(userData));
    setToken(access_token);
    setUser(userData);
    return userData;
  };

  const logout = () => {
    localStorage.removeItem('replyiq_token');
    localStorage.removeItem('replyiq_user');
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, token, loading, login, signup, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used within AuthProvider');
  return context;
}
