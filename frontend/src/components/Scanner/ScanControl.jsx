import { useState } from 'react';
import { Play, Square, Wifi, Bluetooth } from 'lucide-react';

export default function ScanControl({ onStartScan, onStopScan, isScanning }) {
  const [scanType, setScanType] = useState('both');

  const handleStart = () => {
    onStartScan(scanType);
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6 mb-6">
      <h3 className="text-lg font-semibold mb-4">Scan Controls</h3>
      
      <div className="flex flex-col md:flex-row gap-4 items-center">
        {/* Scan Type Selection */}
        <div className="flex gap-2">
          <button
            onClick={() => setScanType('both')}
            className={`flex items-center space-x-2 px-4 py-2 rounded-lg font-medium transition-all ${
              scanType === 'both'
                ? 'bg-blue-600 text-white shadow-lg'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            <Wifi className="w-4 h-4" />
            <Bluetooth className="w-4 h-4" />
            <span>Both</span>
          </button>
          
          <button
            onClick={() => setScanType('wifi')}
            className={`flex items-center space-x-2 px-4 py-2 rounded-lg font-medium transition-all ${
              scanType === 'wifi'
                ? 'bg-blue-600 text-white shadow-lg'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            <Wifi className="w-4 h-4" />
            <span>WiFi Only</span>
          </button>
          
          <button
            onClick={() => setScanType('bluetooth')}
            className={`flex items-center space-x-2 px-4 py-2 rounded-lg font-medium transition-all ${
              scanType === 'bluetooth'
                ? 'bg-blue-600 text-white shadow-lg'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            <Bluetooth className="w-4 h-4" />
            <span>Bluetooth Only</span>
          </button>
        </div>

        {/* Start/Stop Buttons */}
        <div className="flex gap-2 ml-auto">
          {!isScanning ? (
            <button
              onClick={handleStart}
              className="flex items-center space-x-2 px-6 py-2 bg-green-600 text-white rounded-lg font-semibold hover:bg-green-700 transition-colors shadow-lg"
            >
              <Play className="w-5 h-5" />
              <span>Start Scan</span>
            </button>
          ) : (
            <button
              onClick={onStopScan}
              className="flex items-center space-x-2 px-6 py-2 bg-red-600 text-white rounded-lg font-semibold hover:bg-red-700 transition-colors shadow-lg"
            >
              <Square className="w-5 h-5" />
              <span>Stop Scan</span>
            </button>
          )}
        </div>
      </div>

      {/* Status Indicator */}
      {isScanning && (
        <div className="mt-4 flex items-center space-x-2 text-green-600">
          <div className="w-3 h-3 bg-green-600 rounded-full animate-pulse"></div>
          <span className="font-medium">Scanning for {scanType === 'both' ? 'WiFi & Bluetooth' : scanType === 'wifi' ? 'WiFi' : 'Bluetooth'} devices...</span>
        </div>
      )}
    </div>
  );
}