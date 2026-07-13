import React, { useState, useEffect } from 'react';
import { Download, Calendar, ArrowLeft, ArrowRight, Table } from 'lucide-react';
import api from '../utils/api';

interface TelemetryRecord {
  id: number;
  timestamp: string;
  rssi: number;
  noise_floor: number;
  presence: boolean;
  fall_detected: boolean;
  anomaly: boolean;
  signal_quality: number;
  csi_amplitude_mean: number;
}

const HistoryPage: React.FC = () => {
  const [telemetry, setTelemetry] = useState<TelemetryRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(0);
  const limit = 20;

  const fetchTelemetry = async () => {
    setLoading(true);
    try {
      const offset = page * limit;
      const response = await api.get(`/api/history/telemetry?limit=${limit}&offset=${offset}`);
      setTelemetry(response.data);
    } catch (err) {
      console.error('Failed to load telemetry history table', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTelemetry();
  }, [page]);

  const handleExport = (format: 'csv' | 'json') => {
    // Generate full link and download it natively via standard anchor
    const token = localStorage.getItem('token');
    const url = `/api/export/telemetry?format=${format}${token ? `&token=${token}` : ''}`;
    
    // Create hidden download trigger
    const link = document.createElement('a');
    link.href = url;
    // Set authentication header in download request by trigger
    // or direct download if browser handles proxy
    link.setAttribute('download', `telemetry_export.${format}`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="space-y-6">
      
      {/* Header Controls */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-extrabold text-white tracking-tight">Telemetry Logging Data</h1>
          <p className="text-sm text-slate-400 mt-1">Audit log of all parsed CSI telemetry windows and quality metrics.</p>
        </div>
        
        {/* Export options */}
        <div className="flex space-x-2">
          <button
            onClick={() => handleExport('csv')}
            className="flex items-center space-x-1.5 px-3 py-2 bg-slate-900 border border-slate-800 text-slate-300 hover:text-white rounded-xl text-xs font-semibold hover:border-slate-700 transition"
          >
            <Download className="h-4 w-4" />
            <span>CSV</span>
          </button>
          <button
            onClick={() => handleExport('json')}
            className="flex items-center space-x-1.5 px-3 py-2 bg-slate-900 border border-slate-800 text-slate-300 hover:text-white rounded-xl text-xs font-semibold hover:border-slate-700 transition"
          >
            <Download className="h-4 w-4" />
            <span>JSON</span>
          </button>
        </div>
      </div>

      {/* Logging Table */}
      <div className="glass-card rounded-2xl overflow-hidden border border-slate-800">
        <div className="overflow-x-auto">
          {loading ? (
            <div className="flex justify-center items-center h-[300px]">
              <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-cyan-500" />
            </div>
          ) : telemetry.length === 0 ? (
            <div className="text-center py-20">
              <Table className="h-10 w-10 text-slate-600 mx-auto mb-3" />
              <p className="text-sm text-slate-500">No telemetry log entries found in the database.</p>
            </div>
          ) : (
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-slate-900/80 border-b border-slate-800 text-slate-400 uppercase tracking-widest text-[9px] font-bold">
                  <th className="py-4 px-6">Timestamp</th>
                  <th className="py-4 px-6">RSSI</th>
                  <th className="py-4 px-6">SNR</th>
                  <th className="py-4 px-6">Presence</th>
                  <th className="py-4 px-6">Safety</th>
                  <th className="py-4 px-6">Signal Quality</th>
                  <th className="py-4 px-6">CSI Mean Amp</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 text-xs">
                {telemetry.map((record) => (
                  <tr key={record.id} className="hover:bg-slate-800/20 transition-all">
                    <td className="py-4 px-6 font-mono text-slate-400">
                      {new Date(record.timestamp).toLocaleString()}
                    </td>
                    <td className="py-4 px-6 font-mono text-slate-200">{record.rssi} dBm</td>
                    <td className="py-4 px-6 font-mono text-slate-200">{record.rssi - record.noise_floor} dB</td>
                    <td className="py-4 px-6">
                      <span className={`px-2 py-0.5 rounded-full font-semibold text-[10px] ${
                        record.presence ? 'bg-emerald-500/10 text-emerald-400' : 'bg-slate-800 text-slate-500'
                      }`}>
                        {record.presence ? 'Present' : 'Absent'}
                      </span>
                    </td>
                    <td className="py-4 px-6">
                      <span className={`px-2 py-0.5 rounded-full font-semibold text-[10px] ${
                        record.fall_detected ? 'bg-red-500/10 text-red-400' : 'bg-slate-800 text-slate-500'
                      }`}>
                        {record.fall_detected ? 'FALL!' : 'Normal'}
                      </span>
                    </td>
                    <td className="py-4 px-6 font-mono text-slate-300">{record.signal_quality.toFixed(1)}%</td>
                    <td className="py-4 px-6 font-mono text-slate-400">{record.csi_amplitude_mean.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* Paging footer */}
        <div className="p-4 border-t border-slate-800 bg-slate-900/40 flex justify-between items-center">
          <span className="text-xs text-slate-500">
            Showing logs page {page + 1} ({limit} entries per page)
          </span>
          <div className="flex space-x-2">
            <button
              onClick={() => setPage(Math.max(0, page - 1))}
              disabled={page === 0}
              className="p-2 bg-slate-900 border border-slate-800 text-slate-400 disabled:opacity-30 rounded-lg hover:border-slate-700 transition"
            >
              <ArrowLeft className="h-4 w-4" />
            </button>
            <button
              onClick={() => setPage(page + 1)}
              disabled={telemetry.length < limit}
              className="p-2 bg-slate-900 border border-slate-800 text-slate-400 disabled:opacity-30 rounded-lg hover:border-slate-700 transition"
            >
              <ArrowRight className="h-4 w-4" />
            </button>
          </div>
        </div>
      </div>

    </div>
  );
};

export default HistoryPage;
