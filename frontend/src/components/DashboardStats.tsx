import React from 'react';
import { 
  HeartPulse, 
  Users, 
  ShieldAlert, 
  Wifi 
} from 'lucide-react';

interface StatsProps {
  respirationRate: number;
  presence: boolean;
  fallDetected: boolean;
  signalQuality: number;
  rssi: number;
  deviceStatus: string;
}

const DashboardStats: React.FC<StatsProps> = ({
  respirationRate,
  presence,
  fallDetected,
  signalQuality,
  rssi,
  deviceStatus
}) => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      
      {/* 1. Respiration Rate */}
      <div className="glass-card-interactive p-6 rounded-2xl flex items-center justify-between">
        <div>
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Respiration Rate</span>
          <div className="flex items-baseline space-x-1.5 mt-2">
            <h3 className="text-3xl font-extrabold text-white tracking-tight">
              {presence ? respirationRate.toFixed(1) : '0.0'}
            </h3>
            <span className="text-sm font-medium text-slate-400">BPM</span>
          </div>
          <span className="text-[10px] text-slate-500 block mt-1.5">
            {presence ? 'Normal breathing detected' : 'Room is currently empty'}
          </span>
        </div>
        <div className={`p-4 rounded-xl ${presence ? 'bg-cyan-500/10 border border-cyan-500/20' : 'bg-slate-800/40 border border-slate-700/40'}`}>
          <HeartPulse className={`h-6 w-6 ${presence ? 'text-cyan-400 animate-pulse' : 'text-slate-500'}`} />
        </div>
      </div>

      {/* 2. Room Presence */}
      <div className="glass-card-interactive p-6 rounded-2xl flex items-center justify-between">
        <div>
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Presence Status</span>
          <div className="mt-2">
            <h3 className="text-2xl font-bold tracking-tight text-white mt-1">
              {presence ? 'Occupied' : 'Empty'}
            </h3>
          </div>
          <span className="text-[10px] text-slate-500 block mt-3">
            {presence ? 'Human micro-movements detected' : 'No wireless interference'}
          </span>
        </div>
        <div className={`p-4 rounded-xl ${presence ? 'bg-emerald-500/10 border border-emerald-500/20' : 'bg-slate-800/40 border border-slate-700/40'}`}>
          <Users className={`h-6 w-6 ${presence ? 'text-emerald-400' : 'text-slate-500'}`} />
        </div>
      </div>

      {/* 3. Safety Monitoring */}
      <div className={`glass-card p-6 rounded-2xl flex items-center justify-between transition-all duration-300 ${
        fallDetected 
          ? 'bg-red-950/40 border-red-500/40 shadow-red-950/20 shadow-xl' 
          : 'bg-slate-900/60 border-slate-800/80'
      }`}>
        <div>
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Safety Status</span>
          <div className="mt-2">
            <h3 className={`text-2xl font-bold tracking-tight ${fallDetected ? 'text-red-400' : 'text-white'}`}>
              {fallDetected ? 'FALL DETECTED' : 'Safe / Secure'}
            </h3>
          </div>
          <span className="text-[10px] text-slate-500 block mt-3">
            {fallDetected ? 'EMERGENCY: dispatching alerts' : 'Continuous passive sensing'}
          </span>
        </div>
        <div className={`p-4 rounded-xl ${
          fallDetected 
            ? 'bg-red-500/20 border border-red-500/40 pulse-glow-red' 
            : 'bg-emerald-500/10 border border-emerald-500/20'
        }`}>
          <ShieldAlert className={`h-6 w-6 ${fallDetected ? 'text-red-400' : 'text-emerald-400'}`} />
        </div>
      </div>

      {/* 4. Device Connection Status */}
      <div className="glass-card-interactive p-6 rounded-2xl flex items-center justify-between">
        <div>
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Sensor Connection</span>
          <div className="flex items-center space-x-2 mt-2">
            <h3 className="text-2xl font-bold tracking-tight text-white">
              {deviceStatus === 'online' ? 'Active' : deviceStatus === 'error' ? 'Error' : 'Simulating'}
            </h3>
            <span className={`h-2.5 w-2.5 rounded-full ${
              deviceStatus === 'online' ? 'bg-emerald-500' : deviceStatus === 'error' ? 'bg-red-500' : 'bg-yellow-500 animate-pulse'
            }`} />
          </div>
          <span className="text-[10px] text-slate-500 block mt-3">
            {deviceStatus === 'online' ? `Signal strength: ${rssi} dBm` : 'Simulating offline RF field'}
          </span>
        </div>
        <div className={`p-4 rounded-xl ${
          deviceStatus === 'online' ? 'bg-emerald-500/10 border border-emerald-500/20' : 'bg-slate-800/40 border border-slate-700/40'
        }`}>
          <Wifi className={`h-6 w-6 ${deviceStatus === 'online' ? 'text-emerald-400' : 'text-slate-500'}`} />
        </div>
      </div>

    </div>
  );
};

export default DashboardStats;
