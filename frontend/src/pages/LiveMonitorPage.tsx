import React, { useState, useEffect } from 'react';
import { RespirationWaveformSVG, SignalGaugeSVG } from '../components/LiveCharts';
import { Play, Pause, Activity, UserCheck, ShieldAlert } from 'lucide-react';

interface LiveMonitorProps {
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
}

const LiveMonitorPage: React.FC<LiveMonitorProps> = ({ liveData }) => {
  const [isPaused, setIsPaused] = useState(false);
  const [frozenData, setFrozenData] = useState<typeof liveData | null>(null);

  // Handle stream freeze/unfreeze
  useEffect(() => {
    if (!isPaused) {
      setFrozenData(null);
    }
  }, [isPaused]);

  const currentData = isPaused ? (frozenData || liveData) : liveData;

  // Calculate breathing visualization amplitude (for avatar scaling)
  // We use the last value of the waveform, normalize it, and scale a circle radius.
  const lastWaveformVal = currentData.waveform[currentData.waveform.length - 1] || 0.0;
  // Standard normalize around +/- 0.5
  const breathFactor = Math.min(1.1, Math.max(0.9, 1.0 + lastWaveformVal * 0.15));

  const handlePauseToggle = () => {
    if (!isPaused) {
      setFrozenData({ ...liveData });
    }
    setIsPaused(!isPaused);
  };

  return (
    <div className="space-y-6">
      
      {/* Header controls */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-extrabold text-white tracking-tight">RF Field Live Waveforms</h1>
          <p className="text-sm text-slate-400 mt-1">Real-time WiFi Channel State Information (CSI) signal analytics feed.</p>
        </div>
        <button
          onClick={handlePauseToggle}
          className={`flex items-center space-x-2 px-4 py-2 rounded-xl text-sm font-semibold border transition ${
            isPaused 
              ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20 hover:bg-emerald-500/20' 
              : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-white hover:border-slate-700'
          }`}
        >
          {isPaused ? (
            <>
              <Play className="h-4.5 w-4.5" />
              <span>Resume Stream</span>
            </>
          ) : (
            <>
              <Pause className="h-4.5 w-4.5" />
              <span>Freeze Frame</span>
            </>
          )}
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Left Col: High Def Waveform (Span 2) */}
        <div className="lg:col-span-2 space-y-6">
          <div className="glass-card rounded-2xl p-6">
            <div className="flex justify-between items-center mb-6">
              <div className="flex items-center space-x-2">
                <span className={`h-2.5 w-2.5 rounded-full ${isPaused ? 'bg-slate-500' : 'bg-red-500 animate-ping'}`} />
                <h3 className="text-lg font-bold text-white tracking-tight">Live CSI Phase Shift</h3>
              </div>
              <span className="text-xs font-mono text-slate-500">Sampling Rate: 10 Hz</span>
            </div>
            
            <RespirationWaveformSVG data={currentData.waveform} height={200} />
            
            <div className="grid grid-cols-3 gap-4 mt-6">
              <div className="bg-slate-950/40 p-4 rounded-xl border border-slate-800/60">
                <span className="text-[10px] uppercase font-semibold text-slate-500 block">WiFi Channel</span>
                <span className="text-lg font-bold text-white font-mono mt-1 block">CH 6 (2.437 GHz)</span>
              </div>
              <div className="bg-slate-950/40 p-4 rounded-xl border border-slate-800/60">
                <span className="text-[10px] uppercase font-semibold text-slate-500 block">Subcarrier Count</span>
                <span className="text-lg font-bold text-white font-mono mt-1 block">64 Subcarriers</span>
              </div>
              <div className="bg-slate-950/40 p-4 rounded-xl border border-slate-800/60">
                <span className="text-[10px] uppercase font-semibold text-slate-500 block">Frame Seq ID</span>
                <span className="text-lg font-bold text-white font-mono mt-1 block">Continuous</span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Col: Breathing Avatar & Stats (Span 1) */}
        <div className="glass-card rounded-2xl p-6 flex flex-col justify-between">
          <div className="text-center">
            <h3 className="text-lg font-bold text-white tracking-tight">Respiration Visualizer</h3>
            <p className="text-xs text-slate-400 mt-1">Expanding chest model derived from WiFi reflections.</p>
          </div>

          {/* Animated SVG Breathing Circle Avatar */}
          <div className="my-8 flex justify-center items-center relative">
            <svg width="180" height="180" className="overflow-visible">
              <defs>
                <radialGradient id="breathGlow" cx="50%" cy="50%" r="50%">
                  <stop offset="0%" stopColor="#22d3ee" stopOpacity="0.4" />
                  <stop offset="60%" stopColor="#0891b2" stopOpacity="0.1" />
                  <stop offset="100%" stopColor="#0f172a" stopOpacity="0" />
                </radialGradient>
              </defs>
              
              {/* Outer expanding background pulse */}
              <circle
                cx="90"
                cy="90"
                r={60 * breathFactor}
                fill="url(#breathGlow)"
                className="transition-all duration-100 ease-out"
              />
              
              {/* Core chest wall model */}
              <circle
                cx="90"
                cy="90"
                r={40 * breathFactor}
                fill="none"
                stroke="#22d3ee"
                strokeWidth="3"
                className="transition-all duration-100 ease-out"
              />
              
              {/* Center indicator */}
              <circle
                cx="90"
                cy="90"
                r="10"
                fill="#22d3ee"
                className="animate-pulse"
              />
            </svg>
            <div className="absolute inset-0 flex flex-col items-center justify-center pt-2">
              <span className="text-2xl font-black text-white font-mono">
                {currentData.presence ? currentData.respiration_rate.toFixed(0) : '0'}
              </span>
              <span className="text-[10px] text-cyan-400 font-bold uppercase tracking-widest mt-0.5">BPM</span>
            </div>
          </div>

          {/* Detailed States list */}
          <div className="space-y-3">
            <div className="flex items-center justify-between p-3 bg-slate-950/60 rounded-xl border border-slate-800">
              <div className="flex items-center space-x-2.5">
                <UserCheck className={`h-4.5 w-4.5 ${currentData.presence ? 'text-emerald-400' : 'text-slate-500'}`} />
                <span className="text-xs text-slate-300">Room Presence</span>
              </div>
              <span className={`text-xs font-semibold px-2 py-0.5 rounded-full ${
                currentData.presence ? 'bg-emerald-500/10 text-emerald-400' : 'bg-slate-800 text-slate-500'
              }`}>
                {currentData.presence ? 'Occupied' : 'Empty'}
              </span>
            </div>

            <div className="flex items-center justify-between p-3 bg-slate-950/60 rounded-xl border border-slate-800">
              <div className="flex items-center space-x-2.5">
                <ShieldAlert className={`h-4.5 w-4.5 ${currentData.fall_detected ? 'text-red-400 animate-bounce' : 'text-slate-500'}`} />
                <span className="text-xs text-slate-300">Fall Detection</span>
              </div>
              <span className={`text-xs font-semibold px-2 py-0.5 rounded-full ${
                currentData.fall_detected ? 'bg-red-500/10 text-red-400' : 'bg-slate-800 text-slate-500'
              }`}>
                {currentData.fall_detected ? 'FALL!' : 'Safe'}
              </span>
            </div>
          </div>
        </div>

      </div>

    </div>
  );
};

export default LiveMonitorPage;
