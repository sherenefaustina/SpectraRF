import { useState } from 'react';
import { X, Wifi, Bluetooth, Clock } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

export default function DeviceDetail({ device, history, onClose }) {
  if (!device) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full mx-4 max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="sticky top-0 bg-white border-b px-6 py-4 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className={`p-2 rounded-lg ${
              device.device_type === 'wifi' 
                ? 'bg-blue-100 text-blue-600' 
                : 'bg-purple-100 text-purple-600'
            }`}>
              {device.device_type === 'wifi' ? (
                <Wifi className="w-6 h-6" />
              ) : (
                <Bluetooth className="w-6 h-6" />
              )}
            </div>
            <div>
              <h2 className="text-xl font-bold">
                {device.ssid || device.device_name || 'Unknown Device'}
              </h2>
              <p className="text-sm text-gray-500">{device.mac_address}</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <X className="w-6 h-6" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 space-y-6">
          {/* Device Information */}
          <div>
            <h3 className="text-lg font-semibold mb-3">Device Information</h3>
            <div className="grid grid-cols-2 gap-4">
              <div className="bg-gray-50 p-4 rounded-lg">
                <p className="text-sm text-gray-500">Device Type</p>
                <p className="font-semibold capitalize">{device.device_type}</p>
              </div>
              <div className="bg-gray-50 p-4 rounded-lg">
                <p className="text-sm text-gray-500">MAC Address</p>
                <p className="font-semibold">{device.mac_address}</p>
              </div>
              <div className="bg-gray-50 p-4 rounded-lg">
                <p className="text-sm text-gray-500">Signal Strength</p>
                <p className="font-semibold">{device.rssi.toFixed(1)} dBm</p>
              </div>
              {device.channel && (
                <div className="bg-gray-50 p-4 rounded-lg">
                  <p className="text-sm text-gray-500">Channel</p>
                  <p className="font-semibold">{device.channel}</p>
                </div>
              )}
              {device.frequency && (
                <div className="bg-gray-50 p-4 rounded-lg">
                  <p className="text-sm text-gray-500">Frequency</p>
                  <p className="font-semibold">{device.frequency.toFixed(1)} MHz</p>
                </div>
              )}
              {device.vendor && (
                <div className="bg-gray-50 p-4 rounded-lg">
                  <p className="text-sm text-gray-500">Vendor</p>
                  <p className="font-semibold">{device.vendor}</p>
                </div>
              )}
            </div>
          </div>

          {/* RSSI History Chart */}
          <div>
            <h3 className="text-lg font-semibold mb-3">Signal Strength History</h3>
            <div className="bg-gray-50 p-4 rounded-lg">
              {history && history.length > 0 ? (
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={history}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="time" />
                    <YAxis domain={[-100, -20]} />
                    <Tooltip />
                    <Line 
                      type="monotone" 
                      dataKey="rssi" 
                      stroke="#3b82f6" 
                      strokeWidth={2}
                      dot={{ r: 4 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              ) : (
                <div className="h-64 flex items-center justify-center text-gray-500">
                  No history data available
                </div>
              )}
            </div>
          </div>

          {/* Timestamps */}
          <div className="grid grid-cols-2 gap-4">
            <div className="flex items-start space-x-3 p-4 bg-blue-50 rounded-lg">
              <Clock className="w-5 h-5 text-blue-600 mt-1" />
              <div>
                <p className="text-sm text-gray-600">First Seen</p>
                <p className="font-semibold">
                  {device.first_seen 
                    ? new Date(device.first_seen).toLocaleString() 
                    : 'N/A'}
                </p>
              </div>
            </div>
            <div className="flex items-start space-x-3 p-4 bg-green-50 rounded-lg">
              <Clock className="w-5 h-5 text-green-600 mt-1" />
              <div>
                <p className="text-sm text-gray-600">Last Seen</p>
                <p className="font-semibold">
                  {device.last_seen 
                    ? new Date(device.last_seen).toLocaleString() 
                    : 'N/A'}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}