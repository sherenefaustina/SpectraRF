import { Radio, Activity } from 'lucide-react';

export default function Header() {
  return (
    <header className="bg-gradient-to-r from-blue-600 to-blue-800 text-white shadow-lg">
      <div className="container mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <Radio className="w-8 h-8" />
            <div>
              <h1 className="text-2xl font-bold">SpectraRF</h1>
              <p className="text-sm text-blue-200">Wireless Signal Analyzer with Virtual RF Transceiver Simulation</p>
            </div>
          </div>
          
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2 bg-blue-700 px-4 py-2 rounded-lg">
              <Activity className="w-5 h-5 text-green-400 animate-pulse" />
              <span className="text-sm">System Active</span>
            </div>
            <div className="text-right">
              <p className="text-xs text-blue-200">Version</p>
              <p className="text-sm font-semibold">1.0.0</p>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}