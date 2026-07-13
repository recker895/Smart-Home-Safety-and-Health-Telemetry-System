import React from 'react';

interface RespirationWaveformProps {
  data: number[];
  height?: number;
}

export const RespirationWaveformSVG: React.FC<RespirationWaveformProps> = ({ data, height = 150 }) => {
  // Safe default if data is empty
  const points = data.length > 0 ? data : Array(50).fill(0);
  const max = Math.max(...points, 0.1);
  const min = Math.min(...points, -0.1);
  const range = max - min;

  // Render SVG path
  const width = 500;
  const padding = 10;
  const chartHeight = height - padding * 2;
  const chartWidth = width - padding * 2;

  const getX = (index: number) => padding + (index / (points.length - 1)) * chartWidth;
  const getY = (value: number) => {
    // Map value to SVG coordinate space
    const normalized = (value - min) / (range || 1);
    return padding + chartHeight - normalized * chartHeight;
  };

  let pathD = '';
  if (points.length > 0) {
    pathD = `M ${getX(0)} ${getY(points[0])}`;
    for (let i = 1; i < points.length; i++) {
      pathD += ` L ${getX(i)} ${getY(points[i])}`;
    }
  }

  // Create closed path for area gradient fill
  let areaD = '';
  if (points.length > 0) {
    areaD = `${pathD} L ${getX(points.length - 1)} ${padding + chartHeight} L ${getX(0)} ${padding + chartHeight} Z`;
  }

  return (
    <div className="w-full bg-slate-950/40 rounded-xl p-4 border border-slate-800/60 shadow-inner">
      <div className="flex justify-between items-center mb-3">
        <h4 className="text-xs font-semibold uppercase tracking-wider text-cyan-400">Respiration Waveform</h4>
        <span className="text-[10px] text-slate-500 font-mono">Real-time Phase Output</span>
      </div>
      <div className="relative">
        <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-auto overflow-visible">
          <defs>
            <linearGradient id="waveGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#06b6d4" stopOpacity="0.4" />
              <stop offset="100%" stopColor="#06b6d4" stopOpacity="0.0" />
            </linearGradient>
          </defs>
          
          {/* Horizontal grid lines */}
          <line x1={padding} y1={padding + chartHeight / 2} x2={padding + chartWidth} y2={padding + chartHeight / 2} stroke="#334155" strokeDasharray="3,3" strokeWidth="0.5" />
          <line x1={padding} y1={padding} x2={padding + chartWidth} y2={padding} stroke="#1e293b" strokeWidth="0.5" />
          <line x1={padding} y1={padding + chartHeight} x2={padding + chartWidth} y2={padding + chartHeight} stroke="#1e293b" strokeWidth="0.5" />

          {/* Area under the curve */}
          {areaD && <path d={areaD} fill="url(#waveGradient)" />}

          {/* Glowing line path */}
          {pathD && (
            <path
              d={pathD}
              fill="none"
              stroke="#22d3ee"
              strokeWidth="2.5"
              strokeLinecap="round"
              strokeLinejoin="round"
              className="pulse-glow-cyan"
            />
          )}
        </svg>
      </div>
    </div>
  );
};

interface SignalGaugeProps {
  score: number;
  size?: number;
}

export const SignalGaugeSVG: React.FC<SignalGaugeProps> = ({ score, size = 120 }) => {
  const radius = 40;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (score / 100) * circumference;

  // Determine quality classification
  let color = 'text-cyan-400';
  let label = 'Good';
  if (score < 40) {
    color = 'text-red-500';
    label = 'Poor';
  } else if (score < 70) {
    color = 'text-yellow-500';
    label = 'Fair';
  }

  return (
    <div className="flex flex-col items-center justify-center bg-slate-950/40 rounded-xl p-4 border border-slate-800/60">
      <div className="relative" style={{ width: size, height: size }}>
        <svg className="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
          {/* Inner ring */}
          <circle
            cx="50"
            cy="50"
            r={radius}
            className="stroke-slate-800"
            strokeWidth="8"
            fill="transparent"
          />
          {/* Active progress */}
          <circle
            cx="50"
            cy="50"
            r={radius}
            className={`transition-all duration-500 ease-out ${color}`}
            strokeWidth="8"
            fill="transparent"
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
          />
        </svg>
        {/* Core text */}
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-xl font-bold tracking-tight text-white">{Math.round(score)}%</span>
          <span className={`text-[10px] uppercase font-semibold tracking-wider ${color}`}>{label}</span>
        </div>
      </div>
      <span className="text-xs text-slate-500 uppercase tracking-widest font-semibold mt-3">Signal Quality</span>
    </div>
  );
};

interface RSSILineChartProps {
  history: number[];
  height?: number;
}

export const RSSILineChartSVG: React.FC<RSSILineChartProps> = ({ history, height = 100 }) => {
  const points = history.length > 0 ? history : Array(20).fill(-50);
  const max = Math.max(...points, -30);
  const min = Math.min(...points, -90);
  const range = max - min;

  const width = 300;
  const padding = 8;
  const chartHeight = height - padding * 2;
  const chartWidth = width - padding * 2;

  const getX = (index: number) => padding + (index / (points.length - 1)) * chartWidth;
  const getY = (value: number) => {
    const normalized = (value - min) / (range || 1);
    return padding + chartHeight - normalized * chartHeight;
  };

  let pathD = '';
  if (points.length > 0) {
    pathD = `M ${getX(0)} ${getY(points[0])}`;
    for (let i = 1; i < points.length; i++) {
      pathD += ` L ${getX(i)} ${getY(points[i])}`;
    }
  }

  return (
    <div className="w-full bg-slate-950/40 rounded-xl p-3 border border-slate-800/60">
      <div className="flex justify-between items-center mb-2">
        <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">RSSI Trend (dBm)</span>
        <span className="text-[10px] font-mono text-slate-500">{points[points.length-1]} dBm</span>
      </div>
      <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-auto overflow-visible">
        {pathD && (
          <path
            d={pathD}
            fill="none"
            stroke="#10b981"
            strokeWidth="1.5"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        )}
      </svg>
    </div>
  );
};
