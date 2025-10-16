import { Wifi, Bluetooth, Signal, Trash2 } from 'lucide-react';

export default function DeviceList({ devices, onSelectDevice, onDeleteDevice }) {
  const getSignalStrength = (rssi) => {
    if (rssi >= -50) return { color: 'text-green-600', label: 'Excellent' };
    if (rssi >= -60) return { color: 'text-blue-600', label: 'Good' };
    if (rssi >= -70) return { color: 'text-yellow-600', label: 'Fair' };
    return { color: 'text-red-600', label: 'Weak' };
  };

  const getSignalBars = (rssi) => {
    if (rssi >= -50) return 4;
    if (rssi >= -60) return 3;
    if (rssi >= -70) return 2;
    return 1;
  };

  if (!devices || devices.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow-md p-8 text-center">
        <Signal className="w-16 h-16 mx-auto text-gray-300 mb-4" />
        <p className="text-gray-500 text-lg">No devices found</p>
        <p className="text-gray-400 text-sm mt-2">Start scanning to detect nearby devices</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-md overflow-hidden">
      <div className="px-6 py-4 bg-gray-50 border-b">
        <h3 className="text-lg font-semibold">Detected Devices ({devices.length})</h3>
      </div>
      
      <div className="divide-y">
        {devices.map((device, index) => {
          const signal = getSignalStrength(device.rssi);
          const bars = getSignalBars(device.rssi);
          
          return (
            <div
              key={device.mac_address || index}
              className="p-4 hover:bg-gray-50 transition-colors cursor-pointer"
              onClick={() => onSelectDevice(device)}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4 flex-1">
                  {/* Device Type Icon */}
                  <div className={`p-3 rounded-lg ${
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

                  {/* Device Info */}
                  <div className="flex-1">
                    <h4 className="font-semibold text-gray-900">
                      {device.ssid || device.device_name || 'Unknown Device'}
                    </h4>
                    <p className="text-sm text-gray-500">{device.mac_address}</p>
                    <div className="flex items-center space-x-4 mt-1">
                      {device.channel && (
                        <span className="text-xs text-gray-500">
                          Channel: {device.channel}
                        </span>
                      )}
                      {device.vendor && (
                        <span className="text-xs text-gray-500">
                          {device.vendor}
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Signal Strength */}
                  <div className="text-right">
                    <div className={`font-semibold ${signal.color}`}>
                      {device.rssi.toFixed(1)} dBm
                    </div>
                    <div className="text-xs text-gray-500">{signal.label}</div>
                    
                    {/* Signal Bars */}
                    <div className="flex space-x-1 mt-2 justify-end">
                      {[1, 2, 3, 4].map((bar) => (
                        <div
                          key={bar}
                          className={`w-1 rounded-full ${
                            bar <= bars ? signal.color.replace('text', 'bg') : 'bg-gray-300'
                          }`}
                          style={{ height: `${bar * 4}px` }}
                        ></div>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Delete Button */}
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    onDeleteDevice(device.mac_address);
                  }}
                  className="ml-4 p-2 text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                  title="Delete device"
                >
                  <Trash2 className="w-5 h-5" />
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}