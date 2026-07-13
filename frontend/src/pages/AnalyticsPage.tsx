import React, { useState, useEffect } from 'react';
import { LineChart, BarChart2, TrendingUp, Calendar, Heart } from 'lucide-react';
import api from '../utils/api';

interface TelemetryRecord {
  id: number;
  timestamp: string;
  presence: boolean;
  fall_detected: boolean;
  signal_quality: number;
  csi_amplitude_mean: float;
}

const AnalyticsPage: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [history, setHistory] = useState<TelemetryRecord[]>([]);
  const [stats, setStats] = useState({
    avgPresence: 0,
    totalFalls: 0,
    avgSignalQuality: 0,
    activeHours: 0
  });

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const response = await api.get('/api/history/telemetry?limit=300');
        setHistory(response.data);
        
        // Calculate statistics
        if (response.data.length > 0) {
          const presenceCount = response.data.filter((r: any) => r.presence).length;
          const fallCount = response.data.filter((r: any) => r.fall_detected).length;
          const signalSum = response.data.reduce((acc: number, r: any) => acc + r.signal_quality, 0);
          
          setStats({
            avgPresence: (presenceCount / response.data.length) * 100,
            totalFalls: fallCount,
            avgSignalQuality: signalSum / response.data.length,
            activeHours: Math.round((presenceCount * 10) / 3600) // Approx active hours (10 sec sampling windows)
          });
        }
      } catch (err) {
        console.error('Failed to load historical analytics', err);
      } finally {
        setLoading(false);
      }
    };

    fetchHistory();
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-[400px]">
        <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-cyan-500" />
      </div>
    );
  }

  // Generate simple SVG bar chart representing Signal Quality over the last 12 samples
  const chartSamples = history.slice(0, 12).reverse();
  const maxVal = 100;
  const chartHeight = 120;
  const chartWidth = 400;

  return (
    <div className="space-y-6">
      
      <div>
        <h1 className="text-3xl font-extrabold text-white tracking-tight">System & Health Analytics</h1>
        <p className="text-sm text-slate-400 mt-1">Aggregated historical metrics of wireless sensing field.</p>
      </div>

      {/* Grid of Key Performance Indicators */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        
        <div className="glass-card p-6 rounded-2xl">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Occupancy Rate</span>
              <h3 className="text-3xl font-extrabold text-white tracking-tight mt-2">
                {stats.avgPresence.toFixed(1)}%
              </h3>
              <p className="text-[10px] text-slate-500 mt-1.5">Percentage of time human was detected in the zone.</p>
            </div>
            <div className="bg-cyan-500/10 p-3 rounded-xl border border-cyan-500/20 text-cyan-400">
              <TrendingUp className="h-6 w-6" />
            </div>
          </div>
        </div>

        <div className="glass-card p-6 rounded-2xl">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Fall Incidents</span>
              <h3 className="text-3xl font-extrabold text-red-400 tracking-tight mt-2">
                {stats.totalFalls}
              </h3>
              <p className="text-[10px] text-slate-500 mt-1.5">Total registered fall events recorded historically.</p>
            </div>
            <div className="bg-red-500/10 p-3 rounded-xl border border-red-500/20 text-red-400">
              <ShieldAlert className="h-6 w-6" />
            </div>
          </div>
        </div>

        <div className="glass-card p-6 rounded-2xl">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Average Signal Link</span>
              <h3 className="text-3xl font-extrabold text-emerald-400 tracking-tight mt-2">
                {stats.avgSignalQuality.toFixed(1)}%
              </h3>
              <p className="text-[10px] text-slate-500 mt-1.5">Mean multi-path channel score over telemetry logs.</p>
            </div>
            <div className="bg-emerald-500/10 p-3 rounded-xl border border-emerald-500/20 text-emerald-400">
              <Heart className="h-6 w-6" />
            </div>
          </div>
        </div>

      </div>

      {/* Charts Area */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        
        {/* Signal quality historical chart */}
        <div className="glass-card rounded-2xl p-6">
          <div className="flex justify-between items-center mb-6">
            <h3 className="text-lg font-bold text-white tracking-tight">Signal Quality Trend</h3>
            <span className="text-xs text-slate-500">Last 12 Data Snapshots</span>
          </div>
          
          <div className="flex justify-center items-end h-[160px] border-b border-l border-slate-800/80 p-2">
            {chartSamples.length === 0 ? (
              <p className="text-xs text-slate-500">No historical records available to chart.</p>
            ) : (
              chartSamples.map((sample, idx) => {
                const heightPercentage = (sample.signal_quality / maxVal) * chartHeight;
                return (
                  <div key={sample.id} className="flex-1 flex flex-col items-center mx-1 group relative">
                    {/* Tooltip */}
                    <div className="absolute bottom-full mb-2 bg-slate-900 text-[10px] font-mono px-1.5 py-0.5 rounded border border-slate-700 opacity-0 group-hover:opacity-100 transition duration-150 z-10">
                      {sample.signal_quality.toFixed(0)}%
                    </div>
                    {/* Bar */}
                    <div 
                      style={{ height: `${heightPercentage}px` }} 
                      className="w-full bg-cyan-500/20 hover:bg-cyan-500/40 border-t border-cyan-400/40 rounded-t transition-all duration-200"
                    />
                    {/* Label */}
                    <span className="text-[8px] text-slate-500 mt-2 font-mono">
                      {new Date(sample.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                    </span>
                  </div>
                );
              })
            )}
          </div>
        </div>

        {/* Statistical Summary Panel */}
        <div className="glass-card rounded-2xl p-6">
          <h3 className="text-lg font-bold text-white tracking-tight mb-4">Sensing Health Metrics</h3>
          
          <div className="space-y-4">
            <div>
              <div className="flex justify-between text-xs mb-1.5">
                <span className="text-slate-400">Time Occupied</span>
                <span className="text-slate-200 font-medium">{stats.activeHours} hours active</span>
              </div>
              <div className="h-2 w-full bg-slate-950 rounded-full overflow-hidden border border-slate-800">
                <div style={{ width: `${stats.avgPresence}%` }} className="h-full bg-cyan-500 rounded-full" />
              </div>
            </div>

            <div>
              <div className="flex justify-between text-xs mb-1.5">
                <span className="text-slate-400">Average Wireless Signal Health</span>
                <span className="text-slate-200 font-medium">{stats.avgSignalQuality.toFixed(0)}%</span>
              </div>
              <div className="h-2 w-full bg-slate-950 rounded-full overflow-hidden border border-slate-800">
                <div style={{ width: `${stats.avgSignalQuality}%` }} className="h-full bg-emerald-500 rounded-full" />
              </div>
            </div>

            <div className="pt-4 border-t border-slate-800/80 grid grid-cols-2 gap-4">
              <div className="bg-slate-950/40 p-3 rounded-xl border border-slate-800/60">
                <span className="text-[10px] text-slate-500 uppercase font-semibold">Total Telemetry Packets</span>
                <span className="text-lg font-bold text-white font-mono block mt-1">{history.length}</span>
              </div>
              <div className="bg-slate-950/40 p-3 rounded-xl border border-slate-800/60">
                <span className="text-[10px] text-slate-500 uppercase font-semibold">Active Sensor Mode</span>
                <span className="text-lg font-bold text-cyan-400 block mt-1">Contactless</span>
              </div>
            </div>
          </div>
        </div>

      </div>

    </div>
  );
};

export default AnalyticsPage;
