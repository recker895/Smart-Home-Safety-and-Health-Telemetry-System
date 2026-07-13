import React from 'react';
import { 
  LayoutDashboard, 
  Activity, 
  LineChart, 
  AlertTriangle, 
  History, 
  Settings, 
  LogOut,
  Radio
} from 'lucide-react';

interface SidebarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  onLogout: () => void;
  userRole?: string;
}

const Sidebar: React.FC<SidebarProps> = ({ activeTab, setActiveTab, onLogout, userRole }) => {
  const menuItems = [
    { id: 'dashboard', name: 'Dashboard', icon: LayoutDashboard },
    { id: 'live', name: 'Live Monitor', icon: Activity },
    { id: 'analytics', name: 'Analytics', icon: LineChart },
    { id: 'alerts', name: 'Alerts & Events', icon: AlertTriangle },
    { id: 'history', name: 'Telemetry History', icon: History },
    { id: 'settings', name: 'Device Settings', icon: Settings },
  ];

  return (
    <aside className="w-64 bg-slate-900 border-r border-slate-800 flex flex-col h-screen sticky top-0">
      {/* Brand Logo Header */}
      <div className="p-6 border-b border-slate-800 flex items-center space-x-3">
        <div className="bg-cyan-500/10 p-2.5 rounded-xl border border-cyan-500/30">
          <Radio className="h-6 w-6 text-cyan-400 animate-pulse" />
        </div>
        <div>
          <h2 className="text-md font-bold tracking-tight text-white uppercase leading-none">Antigravity</h2>
          <span className="text-xs text-slate-400">CSI Telemetry v1.0</span>
        </div>
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 px-4 py-6 space-y-1.5 overflow-y-auto">
        {menuItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              className={`w-full flex items-center space-x-3 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-200 ${
                isActive 
                  ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/20' 
                  : 'text-slate-400 hover:bg-slate-800/50 hover:text-slate-100 border border-transparent'
              }`}
            >
              <Icon className={`h-4.5 w-4.5 ${isActive ? 'text-cyan-400' : 'text-slate-400 group-hover:text-slate-100'}`} />
              <span>{item.name}</span>
            </button>
          );
        })}
      </nav>

      {/* Footer Info & Logout */}
      <div className="p-4 border-t border-slate-800 space-y-3">
        <div className="bg-slate-950/40 p-3 rounded-xl border border-slate-800/60 flex flex-col">
          <span className="text-xs text-slate-500 uppercase font-semibold">User Role</span>
          <span className="text-sm font-medium text-slate-300 capitalize">{userRole || 'User'}</span>
        </div>
        <button
          onClick={onLogout}
          className="w-full flex items-center space-x-3 px-4 py-3 rounded-xl text-sm font-medium text-red-400 hover:bg-red-500/10 border border-transparent hover:border-red-500/20 transition-all duration-200"
        >
          <LogOut className="h-4.5 w-4.5 text-red-400" />
          <span>Sign Out</span>
        </button>
      </div>
    </aside>
  );
};

export default Sidebar;
