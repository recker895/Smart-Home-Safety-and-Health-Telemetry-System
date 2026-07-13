import React, { useState, useEffect, useRef } from 'react';
import Sidebar from './components/Sidebar';
import LoginPage from './pages/LoginPage';
import DashboardPage from './pages/DashboardPage';
import LiveMonitorPage from './pages/LiveMonitorPage';
import AnalyticsPage from './pages/AnalyticsPage';
import AlertsPage from './pages/AlertsPage';
import HistoryPage from './pages/HistoryPage';
import SettingsPage from './pages/SettingsPage';
import api from './utils/api';

interface EventLog {
  id: number;
  timestamp: string;
  type: string;
  severity: string;
  description: string;
  acknowledged: boolean;
}

const App: React.FC = () => {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [username, setUsername] = useState('');
  const [activeTab, setActiveTab] = useState('dashboard');
  const [deviceStatus, setDeviceStatus] = useState('offline');
  const [recentEvents, setRecentEvents] = useState<EventLog[]>([]);

  // Real-time telemetry state
  const [liveData, setLiveData] = useState({
    timestamp: '',
    rssi: -55,
    noise_floor: -95,
    presence: false,
    respiration_rate: 16.0,
    fall_detected: false,
    anomaly: false,
    signal_quality: 90.0,
    waveform: Array(50).fill(0.0) // Rolling window of respiration data
  });

  const wsRef = useRef<WebSocket | null>(null);

  // Check login state on mount
  useEffect(() => {
    const token = localStorage.getItem('token');
    const savedUser = localStorage.getItem('username');
    if (token && savedUser) {
      setIsLoggedIn(true);
      setUsername(savedUser);
    }
  }, []);

  const handleLoginSuccess = (token: string, user: string) => {
    localStorage.setItem('token', token);
    localStorage.setItem('username', user);
    setIsLoggedIn(true);
    setUsername(user);
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('username');
    setIsLoggedIn(false);
    if (wsRef.current) {
      wsRef.current.close();
    }
  };

  // Poll system status, device configurations, and recent events
  useEffect(() => {
    if (!isLoggedIn) return;

    const pollStatus = async () => {
      try {
        const statusRes = await api.get('/api/status');
        setDeviceStatus(statusRes.data.device.status);

        // Fetch recent unacknowledged security events
        const eventsRes = await api.get('/api/history/events?limit=5');
        const unacknowledged = eventsRes.data.filter((e: EventLog) => !e.acknowledged);
        setRecentEvents(unacknowledged);
      } catch (err) {
        console.error('Error fetching dashboard status', err);
      }
    };

    pollStatus();
    const interval = setInterval(pollStatus, 5000);
    return () => clearInterval(interval);
  }, [isLoggedIn]);

  // Establish real-time WebSocket connection
  useEffect(() => {
    if (!isLoggedIn) return;

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    // Match local API server when in local environment (development on port 3000 vs 8000)
    const host = window.location.port === '3000' ? 'localhost:8000' : window.location.host;
    const wsUrl = `${protocol}//${host}/api/live/ws`;

    const connectWebSocket = () => {
      const ws = new WebSocket(wsUrl);
      wsRef.current = ws;

      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        setLiveData(data);
      };

      ws.onclose = () => {
        console.log('Telemetry WebSocket connection closed. Attempting reconnect in 3s...');
        setTimeout(connectWebSocket, 3000);
      };

      ws.onerror = (err) => {
        console.error('WebSocket connection error:', err);
        ws.close();
      };
    };

    connectWebSocket();
    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [isLoggedIn]);

  const handleAcknowledgeEvent = async (id: number) => {
    try {
      await api.post(`/api/history/events/${id}/acknowledge`);
      setRecentEvents(recentEvents.filter(evt => evt.id !== id));
    } catch (err) {
      console.error('Failed to acknowledge event', err);
    }
  };

  if (!isLoggedIn) {
    return <LoginPage onLoginSuccess={handleLoginSuccess} />;
  }

  return (
    <div className="flex h-screen overflow-hidden bg-slate-950">
      {/* Sidebar Navigation */}
      <Sidebar 
        activeTab={activeTab} 
        setActiveTab={setActiveTab} 
        onLogout={handleLogout} 
        userRole={username === 'admin' ? 'admin' : 'user'}
      />

      {/* Main Content Area */}
      <main className="flex-1 overflow-y-auto bg-slate-950 p-8 relative">
        {/* Glow panels */}
        <div className="absolute top-0 right-0 w-[400px] h-[400px] bg-cyan-500/5 rounded-full blur-[100px] pointer-events-none" />
        
        <div className="max-w-7xl mx-auto relative z-10">
          {activeTab === 'dashboard' && (
            <DashboardPage
              liveData={liveData}
              deviceStatus={deviceStatus}
              recentEvents={recentEvents}
              onAcknowledgeEvent={handleAcknowledgeEvent}
            />
          )}
          {activeTab === 'live' && (
            <LiveMonitorPage liveData={liveData} />
          )}
          {activeTab === 'analytics' && (
            <AnalyticsPage />
          )}
          {activeTab === 'alerts' && (
            <AlertsPage />
          )}
          {activeTab === 'history' && (
            <HistoryPage />
          )}
          {activeTab === 'settings' && (
            <SettingsPage />
          )}
        </div>
      </main>
    </div>
  );
};

export default App;
