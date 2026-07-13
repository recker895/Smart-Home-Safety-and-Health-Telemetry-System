import React from 'react';
import DashboardStats from '../components/DashboardStats';
import { RespirationWaveformSVG, SignalGaugeSVG, RSSILineChartSVG } from '../components/LiveCharts';
import { ShieldAlert, RefreshCcw } from 'lucide-react';

interface EventLog {
  id: number;
  timestamp: string;
  type: string;
  severity: string;
  description: string;
}

interface DashboardPageProps {
  liveData: {
    timestamp: string;
    rssi: number;
    noise_floor: number;
    presence: boolean;
    respiration_rate: number;
    fall_detected: boolean;
    anomaly: boolean;
    signal_quality: number;
    waveform: number[];
  };
  deviceStatus: string;
  recentEvents: EventLog[];
  onAcknowledgeEvent: (id: number) => void;
}

const DashboardPage: React.FC<DashboardPageProps> = ({
  liveData,
  deviceStatus,
  recentEvents,
  onAcknowledgeEvent
}) => {
  return (
    <div className="space-y-6">
      
      {/* 1. Header Area */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-extrabold text-white tracking-tight">Active Room Telemetry</h1>
          <p className="text-sm text-slate-400 mt-1">Passive RF sensing dashboard for respiratory telemetry and safety alerts.</p>
        </div>
      </div>

      {/* 2. Top-level telemetry statistics */}
      <DashboardStats
        respirationRate={liveData.respiration_rate}
        presence={liveData.presence}
        fallDetected={liveData.fall_detected}
        signalQuality={liveData.signal_quality}
        rssi={liveData.rssi}
        deviceStatus={deviceStatus}
      />

      {/* 3. Main graphs layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Respiration wave visualizer (Span 2) */}
        <div className="lg:col-span-2 glass-card rounded-2xl p-6 flex flex-col justify-between">
          <div>
            <h3 className="text-lg font-bold text-white tracking-tight">Respiratory Health</h3>
            <p className="text-xs text-slate-400 mt-1">Passive subcarrier variance indicating micro-chest displacement from breathing.</p>
          </div>
          <div className="mt-6">
            <RespirationWaveformSVG data={liveData.waveform} />
          </div>
        </div>

        {/* Signal Quality Details (Span 1) */}
        <div className="glass-card rounded-2xl p-6 flex flex-col justify-between">
          <div>
            <h3 className="text-lg font-bold text-white tracking-tight">Signal Analysis</h3>
            <p className="text-xs text-slate-400 mt-1">Health evaluation of the multi-path WiFi CSI propagation channels.</p>
          </div>
          <div className="my-4 flex justify-center">
            <SignalGaugeSVG score={liveData.signal_quality} />
          </div>
          <div className="space-y-3">
            <div className="flex justify-between text-xs border-b border-slate-800/80 pb-2">
              <span className="text-slate-400">RSSI Amplitude</span>
              <span className="font-mono text-slate-200">{liveData.rssi} dBm</span>
            </div>
            <div className="flex justify-between text-xs border-b border-slate-800/80 pb-2">
              <span className="text-slate-400">Noise Floor</span>
              <span className="font-mono text-slate-200">{liveData.noise_floor} dBm</span>
            </div>
            <div className="flex justify-between text-xs">
              <span className="text-slate-400">Estimated SNR</span>
              <span className="font-mono text-slate-200">{liveData.rssi - liveData.noise_floor} dB</span>
            </div>
          </div>
        </div>

      </div>

      {/* 4. Bottom Area: Alerts and RSSI Line graph */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        
        {/* Recent safety alerts log */}
        <div className="glass-card rounded-2xl p-6">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-lg font-bold text-white tracking-tight">Safety alerts & events log</h3>
            <span className="bg-slate-800 text-slate-300 text-[10px] px-2 py-0.5 rounded-full font-bold">Live updates</span>
          </div>
          <div className="space-y-3 max-h-[220px] overflow-y-auto pr-1">
            {recentEvents.length === 0 ? (
              <div className="text-center py-8 border border-dashed border-slate-800 rounded-xl">
                <p className="text-sm text-slate-500">No safety warnings triggered in the past 24 hours.</p>
              </div>
            ) : (
              recentEvents.map((evt) => (
                <div 
                  key={evt.id} 
                  className={`p-3 rounded-xl border flex items-center justify-between transition-all ${
                    evt.severity === 'critical' 
                      ? 'bg-red-500/5 border-red-500/20' 
                      : 'bg-yellow-500/5 border-yellow-500/20'
                  }`}
                >
                  <div className="flex items-center space-x-3">
                    <ShieldAlert className={`h-5 w-5 ${evt.severity === 'critical' ? 'text-red-400' : 'text-yellow-400'}`} />
                    <div>
                      <p className="text-xs font-semibold text-slate-200">{evt.description}</p>
                      <span className="text-[10px] text-slate-500">{new Date(evt.timestamp).toLocaleString()}</span>
                    </div>
                  </div>
                  <button
                    onClick={() => onAcknowledgeEvent(evt.id)}
                    className="text-[10px] text-slate-400 hover:text-white px-2.5 py-1 bg-slate-800 hover:bg-slate-700 rounded-lg transition"
                  >
                    Ack
                  </button>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Mini chart of RSSI telemetry values */}
        <div className="glass-card rounded-2xl p-6 flex flex-col justify-between">
          <div>
            <h3 className="text-lg font-bold text-white tracking-tight">RF Signal Stability</h3>
            <p className="text-xs text-slate-400 mt-1">Wifi RSSI signal trace indicating raw signal amplitude stability.</p>
          </div>
          <div className="mt-4">
            <RSSILineChartSVG history={Array(20).fill(liveData.rssi)} />
          </div>
        </div>

      </div>

    </div>
  );
};

export default DashboardPage;
