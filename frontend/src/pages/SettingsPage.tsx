import React, { useState, useEffect } from 'react';
import { Save, Radio, Settings, AlertCircle, Cpu, Bell, ToggleLeft, Loader2 } from 'lucide-react';
import api from '../utils/api';

const SettingsPage: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  
  // Settings state
  const [simMode, setSimMode] = useState(true);
  const [serialPort, setSerialPort] = useState('COM3');
  const [baudRate, setBaudRate] = useState(921600);
  const [wifiChannel, setWifiChannel] = useState(6);
  
  const [emailAlerts, setEmailAlerts] = useState(true);
  const [emailRecipient, setEmailRecipient] = useState('recipient@example.com');
  const [webhookEnabled, setWebhookEnabled] = useState(false);
  const [webhookUrl, setWebhookUrl] = useState('https://example.com/webhook');
  const [desktopAlerts, setDesktopAlerts] = useState(true);

  useEffect(() => {
    const fetchSettings = async () => {
      try {
        const response = await api.get('/api/settings');
        const settings = response.data;
        setSimMode(settings.simulation_mode);
        setEmailAlerts(settings.email_alerts_enabled);
        setEmailRecipient(settings.email_recipient);
        setWebhookEnabled(settings.webhook_enabled);
        setWebhookUrl(settings.webhook_url);
        setDesktopAlerts(settings.desktop_notifications_enabled);

        // Fetch device settings
        const devResponse = await api.get('/api/device');
        setSerialPort(devResponse.data.serial_port);
        setBaudRate(devResponse.data.baud_rate);
        setWifiChannel(devResponse.data.channel);
      } catch (err) {
        console.error('Failed to load settings configs', err);
      } finally {
        setLoading(false);
      }
    };

    fetchSettings();
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError('');
    setSuccess('');

    try {
      // 1. Save global settings
      await api.post('/api/settings', {
        email_alerts_enabled: emailAlerts,
        email_recipient: emailRecipient,
        webhook_enabled: webhookEnabled,
        webhook_url: webhookUrl,
        desktop_notifications_enabled: desktopAlerts,
        simulation_mode: simMode
      });

      // 2. Fetch active device ID to update device configurations
      const devRes = await api.get('/api/device');
      const devId = devRes.data.id;

      await api.patch(`/api/device/${devId}`, {
        serial_port: serialPort,
        baud_rate: baudRate,
        channel: wifiChannel
      });

      setSuccess('All hardware and system configuration parameters updated successfully.');
    } catch (err: any) {
      if (err.response && err.response.data && err.response.data.detail) {
        setError(err.response.data.detail);
      } else {
        setError('Failed to update system parameters. Verify administrator privileges.');
      }
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-[300px]">
        <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-cyan-500" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      
      <div>
        <h1 className="text-3xl font-extrabold text-white tracking-tight">System Configuration</h1>
        <p className="text-sm text-slate-400 mt-1">Adjust RF telemetry hardware thresholds, WiFi parameters, and alerts.</p>
      </div>

      <form onSubmit={handleSave} className="space-y-6">
        
        {success && (
          <div className="bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-sm px-4 py-3 rounded-xl">
            {success}
          </div>
        )}
        {error && (
          <div className="bg-red-500/10 border border-red-500/20 text-red-400 text-sm px-4 py-3 rounded-xl">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          
          {/* Card 1: Hardware Tuning */}
          <div className="glass-card rounded-2xl p-6 space-y-4">
            <div className="flex items-center space-x-3 mb-2 border-b border-slate-800/80 pb-3">
              <Cpu className="h-5 w-5 text-cyan-400" />
              <h3 className="text-md font-bold text-white uppercase tracking-wider">Receiver tuning</h3>
            </div>

            <div className="flex items-center justify-between p-3 bg-slate-950/60 rounded-xl border border-slate-800/80 mb-4">
              <div>
                <span className="text-xs font-semibold text-slate-200">Enable Simulation Mode</span>
                <p className="text-[10px] text-slate-500">Enable to feed simulated CSI waves when ESP32 is absent.</p>
              </div>
              <input
                type="checkbox"
                checked={simMode}
                onChange={(e) => setSimMode(e.target.checked)}
                className="h-4.5 w-4.5 accent-cyan-500 cursor-pointer"
              />
            </div>

            <div className="space-y-3">
              <div>
                <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1.5">Serial Communication Port</label>
                <input
                  type="text"
                  disabled={simMode}
                  value={serialPort}
                  onChange={(e) => setSerialPort(e.target.value)}
                  className="block w-full px-3 py-2.5 border border-slate-800 bg-slate-950/60 disabled:opacity-40 rounded-xl text-slate-200 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500 transition-all font-mono"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1.5">Serial Baud Rate</label>
                  <select
                    disabled={simMode}
                    value={baudRate}
                    onChange={(e) => setBaudRate(Number(e.target.value))}
                    className="block w-full px-3 py-2.5 border border-slate-800 bg-slate-950/60 disabled:opacity-40 rounded-xl text-slate-200 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500 transition-all font-mono"
                  >
                    <option value={115200}>115200</option>
                    <option value={921600}>921600</option>
                    <option value={1152000}>1152000</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1.5">WiFi RF Channel</label>
                  <input
                    type="number"
                    min="1"
                    max="14"
                    disabled={simMode}
                    value={wifiChannel}
                    onChange={(e) => setWifiChannel(Number(e.target.value))}
                    className="block w-full px-3 py-2.5 border border-slate-800 bg-slate-950/60 disabled:opacity-40 rounded-xl text-slate-200 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500 transition-all font-mono"
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Card 2: Alerts Config */}
          <div className="glass-card rounded-2xl p-6 space-y-4">
            <div className="flex items-center space-x-3 mb-2 border-b border-slate-800/80 pb-3">
              <Bell className="h-5 w-5 text-cyan-400" />
              <h3 className="text-md font-bold text-white uppercase tracking-wider">Alert channels</h3>
            </div>

            <div className="space-y-4">
              {/* Desktop Alerts */}
              <div className="flex items-center justify-between p-2">
                <div>
                  <span className="text-xs font-semibold text-slate-200">OS Toast Notifications</span>
                  <p className="text-[10px] text-slate-500">Triggers platform-native alerts for falls.</p>
                </div>
                <input
                  type="checkbox"
                  checked={desktopAlerts}
                  onChange={(e) => setDesktopAlerts(e.target.checked)}
                  className="h-4.5 w-4.5 accent-cyan-500 cursor-pointer"
                />
              </div>

              {/* Email Alerts */}
              <div className="border-t border-slate-800/50 pt-4 space-y-3">
                <div className="flex items-center justify-between">
                  <div>
                    <span className="text-xs font-semibold text-slate-200">SMTP Email Alerts</span>
                    <p className="text-[10px] text-slate-500">Sends alerts when fall anomalies occur.</p>
                  </div>
                  <input
                    type="checkbox"
                    checked={emailAlerts}
                    onChange={(e) => setEmailAlerts(e.target.checked)}
                    className="h-4.5 w-4.5 accent-cyan-500 cursor-pointer"
                  />
                </div>
                <div>
                  <label className="block text-[10px] font-semibold text-slate-500 uppercase tracking-wider mb-1">Alert Email Recipient</label>
                  <input
                    type="email"
                    disabled={!emailAlerts}
                    value={emailRecipient}
                    onChange={(e) => setEmailRecipient(e.target.value)}
                    className="block w-full px-3 py-2 border border-slate-800 bg-slate-950/60 disabled:opacity-40 rounded-xl text-slate-200 text-xs focus:outline-none focus:ring-2 focus:ring-cyan-500/50 transition-all"
                  />
                </div>
              </div>

              {/* Webhook Alerts */}
              <div className="border-t border-slate-800/50 pt-4 space-y-3">
                <div className="flex items-center justify-between">
                  <div>
                    <span className="text-xs font-semibold text-slate-200">Webhook Dispatcher</span>
                    <p className="text-[10px] text-slate-500">Posts JSON payload to target endpoint on events.</p>
                  </div>
                  <input
                    type="checkbox"
                    checked={webhookEnabled}
                    onChange={(e) => setWebhookEnabled(e.target.checked)}
                    className="h-4.5 w-4.5 accent-cyan-500 cursor-pointer"
                  />
                </div>
                <div>
                  <label className="block text-[10px] font-semibold text-slate-500 uppercase tracking-wider mb-1">Webhook Target URL</label>
                  <input
                    type="url"
                    disabled={!webhookEnabled}
                    value={webhookUrl}
                    onChange={(e) => setWebhookUrl(e.target.value)}
                    className="block w-full px-3 py-2 border border-slate-800 bg-slate-950/60 disabled:opacity-40 rounded-xl text-slate-200 text-xs focus:outline-none focus:ring-2 focus:ring-cyan-500/50 transition-all font-mono"
                  />
                </div>
              </div>
            </div>
          </div>

        </div>

        {/* Save button */}
        <div className="flex justify-end">
          <button
            type="submit"
            disabled={saving}
            className="flex items-center space-x-2 px-6 py-3 border border-transparent rounded-xl text-sm font-semibold text-white bg-cyan-600 hover:bg-cyan-500 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-cyan-500 disabled:opacity-50 transition-all shadow-lg shadow-cyan-950/20"
          >
            {saving ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <>
                <Save className="h-4 w-4" />
                <span>Save Parameters</span>
              </>
            )}
          </button>
        </div>

      </form>

    </div>
  );
};

export default SettingsPage;
