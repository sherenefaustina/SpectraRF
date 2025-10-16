import { useState, useEffect } from 'react';
import { 
  BarChart, Bar, PieChart, Pie, LineChart, Line, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer 
} from 'recharts';
import { 
  TrendingUp, Wifi, Bluetooth, Radio, Activity, 
  Download, RefreshCw, Clock, Signal 
} from 'lucide-react';
import { deviceAPI, simulationAPI, statsAPI } from '../../services/api';

export default function Analytics() {
  const [stats, setStats] = useState(null);
  const [devices, setDevices] = useState([]);
  const [simulations, setSimulations] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAnalyticsData();
  }, []);

  const loadAnalyticsData = async () => {
    setLoading(true);
    try {
      const [statsData, devicesData, simulationsData] = await Promise.all([
        statsAPI.getStats(),
        deviceAPI.getDevices(),
        simulationAPI.getSimulations(20)
      ]);

      setStats(statsData);
      setDevices(devicesData);
      setSimulations(simulationsData);
    } catch (error) {
      console.error('Error loading analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = () => {
    loadAnalyticsData();
  };

  const handleExportAll = () => {
    const data = {
      stats,
      devices,
      simulations,
      exportedAt: new Date().toISOString()
    };

    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `analytics_${Date.now()}.json`;
    link.click();
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading analytics...</p>
        </div>
      </div>
    );
  }

  // Prepare chart data
  const deviceTypeData = [
    { name: 'WiFi', value: stats?.wifi_devices || 0, color: '#3b82f6' },
    { name: 'Bluetooth', value: stats?.bluetooth_devices || 0, color: '#8b5cf6' }
  ];

  const channelData = devices
    .filter(d => d.channel)
    .reduce((acc, d) => {
      const existing = acc.find(item => item.channel === d.channel);
      if (existing) {
        existing.count++;
      } else {
        acc.push({ channel: d.channel, count: 1 });
      }
      return acc;
    }, [])
    .sort((a, b) => a.channel - b.channel);

  const rssiData = devices.map((d, i) => ({
    device: i + 1,
    rssi: d.rssi,
    name: d.ssid || d.device_name || d.mac_address
  }));

  const recentActivity = simulations.slice(0, 10).reverse().map((sim, i) => ({
    time: i + 1,
    snr: sim.snr || 20,
    ber: Math.abs(Math.log10(sim.ber || 0.00001))
  }));

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow-md p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <Activity className="w-8 h-8 text-blue-600" />
            <div>
              <h2 className="text-2xl font-bold text-gray-800">Analytics Dashboard</h2>
              <p className="text-sm text-gray-500">Comprehensive system insights and statistics</p>
            </div>
          </div>
          <div className="flex space-x-2">
            <button
              onClick={handleRefresh}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              <RefreshCw className="w-4 h-4" />
              <span>Refresh</span>
            </button>
            <button
              onClick={handleExportAll}
              className="flex items-center space-x-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
            >
              <Download className="w-4 h-4" />
              <span>Export All</span>
            </button>
          </div>
        </div>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-gradient-to-br from-blue-500 to-blue-600 text-white rounded-lg shadow-lg p-6">
          <div className="flex items-center justify-between mb-2">
            <Wifi className="w-8 h-8 opacity-80" />
            <span className="text-3xl font-bold">{stats?.total_devices || 0}</span>
          </div>
          <p className="text-sm opacity-90">Total Devices</p>
          <p className="text-xs opacity-75 mt-1">
            {stats?.recent_devices_24h || 0} in last 24h
          </p>
        </div>

        <div className="bg-gradient-to-br from-purple-500 to-purple-600 text-white rounded-lg shadow-lg p-6">
          <div className="flex items-center justify-between mb-2">
            <Bluetooth className="w-8 h-8 opacity-80" />
            <span className="text-3xl font-bold">{stats?.bluetooth_devices || 0}</span>
          </div>
          <p className="text-sm opacity-90">Bluetooth Devices</p>
          <p className="text-xs opacity-75 mt-1">Active connections</p>
        </div>

        <div className="bg-gradient-to-br from-green-500 to-green-600 text-white rounded-lg shadow-lg p-6">
          <div className="flex items-center justify-between mb-2">
            <Radio className="w-8 h-8 opacity-80" />
            <span className="text-3xl font-bold">{stats?.total_simulations || 0}</span>
          </div>
          <p className="text-sm opacity-90">Simulations Run</p>
          <p className="text-xs opacity-75 mt-1">
            {stats?.recent_simulations_24h || 0} today
          </p>
        </div>

        <div className="bg-gradient-to-br from-orange-500 to-orange-600 text-white rounded-lg shadow-lg p-6">
          <div className="flex items-center justify-between mb-2">
            <Signal className="w-8 h-8 opacity-80" />
            <span className="text-3xl font-bold">
              {devices.length > 0 
                ? (devices.reduce((sum, d) => sum + d.rssi, 0) / devices.length).toFixed(1)
                : 'N/A'}
            </span>
          </div>
          <p className="text-sm opacity-90">Avg Signal (dBm)</p>
          <p className="text-xs opacity-75 mt-1">Across all devices</p>
        </div>
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Device Type Distribution */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-bold mb-4">Device Type Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={deviceTypeData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, value }) => `${name}: ${value}`}
                outerRadius={100}
                fill="#8884d8"
                dataKey="value"
              >
                {deviceTypeData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Channel Usage */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-bold mb-4">WiFi Channel Occupancy</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={channelData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="channel" label={{ value: 'Channel', position: 'insideBottom', offset: -5 }} />
              <YAxis label={{ value: 'Devices', angle: -90, position: 'insideLeft' }} />
              <Tooltip />
              <Bar dataKey="count" fill="#3b82f6" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Charts Row 2 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* RSSI Distribution */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-bold mb-4">Signal Strength (RSSI) by Device</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={rssiData.slice(0, 15)}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="device" label={{ value: 'Device #', position: 'insideBottom', offset: -5 }} />
              <YAxis label={{ value: 'RSSI (dBm)', angle: -90, position: 'insideLeft' }} />
              <Tooltip 
                content={({ active, payload }) => {
                  if (active && payload && payload.length) {
                    return (
                      <div className="bg-white p-2 border rounded shadow">
                        <p className="text-xs font-semibold">{payload[0].payload.name}</p>
                        <p className="text-xs">{payload[0].value.toFixed(1)} dBm</p>
                      </div>
                    );
                  }
                  return null;
                }}
              />
              <Bar dataKey="rssi" fill="#10b981" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Simulation Performance */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-bold mb-4">Recent Simulation Performance</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={recentActivity}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="time" label={{ value: 'Simulation #', position: 'insideBottom', offset: -5 }} />
              <YAxis yAxisId="left" label={{ value: 'SNR (dB)', angle: -90, position: 'insideLeft' }} />
              <YAxis yAxisId="right" orientation="right" label={{ value: '-log10(BER)', angle: 90, position: 'insideRight' }} />
              <Tooltip />
              <Legend />
              <Line yAxisId="left" type="monotone" dataKey="snr" stroke="#3b82f6" strokeWidth={2} name="SNR (dB)" />
              <Line yAxisId="right" type="monotone" dataKey="ber" stroke="#ef4444" strokeWidth={2} name="-log10(BER)" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Recent Simulations Table */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-lg font-bold mb-4">Recent Simulations</h3>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">ID</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Modulation</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Carrier (Hz)</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">SNR (dB)</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">BER</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Time</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {simulations.slice(0, 10).map((sim) => (
                <tr key={sim.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm">{sim.id}</td>
                  <td className="px-4 py-3 text-sm">
                    <span className="px-2 py-1 bg-blue-100 text-blue-700 rounded text-xs font-medium">
                      {sim.modulation_type}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-sm">{sim.carrier_freq?.toLocaleString()}</td>
                  <td className="px-4 py-3 text-sm">{sim.snr?.toFixed(2) || 'N/A'}</td>
                  <td className="px-4 py-3 text-sm">{sim.ber?.toExponential(2) || 'N/A'}</td>
                  <td className="px-4 py-3 text-sm text-gray-500">
                    {new Date(sim.created_at).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {simulations.length === 0 && (
            <div className="text-center py-8 text-gray-500">
              No simulations found. Run a simulation to see data here.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}