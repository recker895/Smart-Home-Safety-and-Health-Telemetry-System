import React, { useState, useEffect } from 'react';
import { ShieldAlert, Check, RefreshCcw, Bell } from 'lucide-react';
import api from '../utils/api';

interface EventLog {
  id: number;
  timestamp: string;
  type: string;
  severity: string;
  description: string;
  acknowledged: boolean;
}

const AlertsPage: React.FC = () => {
  const [events, setEvents] = useState<EventLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<'all' | 'unacknowledged'>('all');

  const fetchEvents = async () => {
    setLoading(true);
    try {
      const response = await api.get('/api/history/events?limit=50');
      setEvents(response.data);
    } catch (err) {
      console.error('Failed to load events log', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchEvents();
  }, []);

  const handleAcknowledge = async (id: number) => {
    try {
      await api.post(`/api/history/events/${id}/acknowledge`);
      // Update state locally
      setEvents(events.map(evt => evt.id === id ? { ...evt, acknowledged: true } : evt));
    } catch (err) {
      console.error('Failed to acknowledge event', err);
    }
  };

  const filteredEvents = events.filter(evt => {
    if (filter === 'unacknowledged') {
      return !evt.acknowledged;
    }
    return true;
  });

  return (
    <div className="space-y-6">
      
      {/* Header Controls */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-extrabold text-white tracking-tight">Security & Fall Alerts</h1>
          <p className="text-sm text-slate-400 mt-1">Review, acknowledge, and audit critical room safety incidents.</p>
        </div>
        <button
          onClick={fetchEvents}
          className="p-2 bg-slate-900 border border-slate-800 text-slate-400 hover:text-white rounded-xl hover:border-slate-700 transition"
        >
          <RefreshCcw className="h-4.5 w-4.5" />
        </button>
      </div>

      {/* Filter Options */}
      <div className="flex space-x-2">
        <button
          onClick={() => setFilter('all')}
          className={`px-4 py-2 text-xs font-semibold rounded-xl border transition ${
            filter === 'all' 
              ? 'bg-cyan-500/10 text-cyan-400 border-cyan-500/20' 
              : 'bg-slate-900 text-slate-400 border-slate-800 hover:border-slate-700'
          }`}
        >
          All Incidents ({events.length})
        </button>
        <button
          onClick={() => setFilter('unacknowledged')}
          className={`px-4 py-2 text-xs font-semibold rounded-xl border transition ${
            filter === 'unacknowledged' 
              ? 'bg-yellow-500/10 text-yellow-400 border-yellow-500/20' 
              : 'bg-slate-900 text-slate-400 border-slate-800 hover:border-slate-700'
          }`}
        >
          Unacknowledged ({events.filter(e => !e.acknowledged).length})
        </button>
      </div>

      {/* Main Alert List */}
      <div className="glass-card rounded-2xl p-6">
        {loading ? (
          <div className="flex justify-center items-center h-[200px]">
            <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-cyan-500" />
          </div>
        ) : filteredEvents.length === 0 ? (
          <div className="text-center py-16 border border-dashed border-slate-800 rounded-2xl">
            <Bell className="h-10 w-10 text-slate-600 mx-auto mb-3" />
            <p className="text-sm text-slate-500">No events match the active filter criteria.</p>
          </div>
        ) : (
          <div className="space-y-4">
            {filteredEvents.map((evt) => (
              <div 
                key={evt.id} 
                className={`p-4 rounded-xl border flex items-center justify-between transition-all ${
                  evt.acknowledged 
                    ? 'bg-slate-950/20 border-slate-800/80 opacity-60' 
                    : evt.severity === 'critical'
                    ? 'bg-red-500/5 border-red-500/20' 
                    : 'bg-yellow-500/5 border-yellow-500/20'
                }`}
              >
                <div className="flex items-center space-x-4">
                  <div className={`p-3 rounded-lg ${
                    evt.severity === 'critical' ? 'bg-red-500/10 text-red-400' : 'bg-yellow-500/10 text-yellow-400'
                  }`}>
                    <ShieldAlert className="h-5 w-5" />
                  </div>
                  <div>
                    <div className="flex items-center space-x-2">
                      <span className="text-sm font-bold text-white capitalize">{evt.type} Warning</span>
                      <span className={`text-[9px] uppercase font-bold px-1.5 py-0.5 rounded-full ${
                        evt.severity === 'critical' ? 'bg-red-500/20 text-red-400' : 'bg-yellow-500/20 text-yellow-400'
                      }`}>
                        {evt.severity}
                      </span>
                    </div>
                    <p className="text-xs text-slate-300 mt-1">{evt.description}</p>
                    <span className="text-[10px] text-slate-500 font-mono block mt-1.5">
                      {new Date(evt.timestamp).toLocaleString()}
                    </span>
                  </div>
                </div>

                {!evt.acknowledged && (
                  <button
                    onClick={() => handleAcknowledge(evt.id)}
                    className="flex items-center space-x-1.5 px-3 py-2 bg-slate-900 hover:bg-slate-800 hover:text-white text-slate-300 text-xs font-semibold rounded-xl border border-slate-800 hover:border-slate-700 transition"
                  >
                    <Check className="h-4 w-4" />
                    <span>Acknowledge</span>
                  </button>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

    </div>
  );
};

export default AlertsPage;
