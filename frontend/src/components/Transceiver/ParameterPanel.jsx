import { useState } from 'react';
import { Settings, Upload } from 'lucide-react';

export default function ParameterPanel({ onRunSimulation, isRunning }) {
  const [params, setParams] = useState({
    modulationType: 'AM',
    carrierFreq: 10000,
    bandwidth: 20,
    snr: 20,
    signalSource: 'synthetic',
    messageFreq: 1000,
    duration: 1.0,
    addFading: false,
    addInterference: false,
    addMultipath: false
  });

  const [audioFile, setAudioFile] = useState(null);

  const handleChange = (field, value) => {
    setParams(prev => ({ ...prev, [field]: value }));
  };

  const handleAudioUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      setAudioFile(file);
      handleChange('signalSource', 'audio');
    }
  };

  const handleSubmit = () => {
    onRunSimulation(params, audioFile);
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex items-center space-x-2 mb-6">
        <Settings className="w-6 h-6 text-blue-600" />
        <h3 className="text-xl font-bold">Simulation Parameters</h3>
      </div>

      <div className="space-y-6">
        {/* Signal Source */}
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Signal Source
          </label>
          <div className="grid grid-cols-3 gap-2">
            <button
              type="button"
              onClick={() => handleChange('signalSource', 'synthetic')}
              className={`px-4 py-2 rounded-lg font-medium transition-all ${
                params.signalSource === 'synthetic'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              Synthetic
            </button>
            <button
              type="button"
              onClick={() => handleChange('signalSource', 'audio')}
              className={`px-4 py-2 rounded-lg font-medium transition-all ${
                params.signalSource === 'audio'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              Audio File
            </button>
            <button
              type="button"
              onClick={() => handleChange('signalSource', 'real_signal')}
              className={`px-4 py-2 rounded-lg font-medium transition-all ${
                params.signalSource === 'real_signal'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              Real Signal
            </button>
          </div>
        </div>

        {/* Modulation Type */}
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Modulation Type
          </label>
          <div className="grid grid-cols-3 gap-2">
            {['AM', 'FM', 'PM'].map(type => (
              <button
                key={type}
                type="button"
                onClick={() => handleChange('modulationType', type)}
                className={`px-4 py-2 rounded-lg font-medium transition-all ${
                  params.modulationType === type
                    ? 'bg-green-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                {type}
              </button>
            ))}
          </div>
        </div>

        {/* Carrier Frequency */}
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Carrier Frequency: {params.carrierFreq} Hz
          </label>
          <input
            type="range"
            min="1000"
            max="50000"
            step="1000"
            value={params.carrierFreq}
            onChange={(e) => handleChange('carrierFreq', Number(e.target.value))}
            className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
          />
          <div className="flex justify-between text-xs text-gray-500 mt-1">
            <span>1 kHz</span>
            <span>50 kHz</span>
          </div>
        </div>

        {/* SNR */}
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            SNR: {params.snr} dB
          </label>
          <input
            type="range"
            min="0"
            max="50"
            step="1"
            value={params.snr}
            onChange={(e) => handleChange('snr', Number(e.target.value))}
            className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
          />
          <div className="flex justify-between text-xs text-gray-500 mt-1">
            <span>0 dB</span>
            <span>50 dB</span>
          </div>
        </div>

        {/* Bandwidth */}
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Bandwidth: {params.bandwidth} Hz
          </label>
          <input
            type="range"
            min="10"
            max="100"
            step="5"
            value={params.bandwidth}
            onChange={(e) => handleChange('bandwidth', Number(e.target.value))}
            className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
          />
        </div>

        {/* Duration */}
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Duration: {params.duration} seconds
          </label>
          <input
            type="range"
            min="0.5"
            max="5"
            step="0.5"
            value={params.duration}
            onChange={(e) => handleChange('duration', Number(e.target.value))}
            className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
          />
        </div>

        {/* Channel Effects */}
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-3">
            Channel Effects
          </label>
          <div className="space-y-2">
            <label className="flex items-center space-x-2">
              <input
                type="checkbox"
                checked={params.addFading}
                onChange={(e) => handleChange('addFading', e.target.checked)}
                className="w-4 h-4 text-blue-600"
              />
              <span className="text-sm text-gray-700">Add Fading</span>
            </label>
            <label className="flex items-center space-x-2">
              <input
                type="checkbox"
                checked={params.addInterference}
                onChange={(e) => handleChange('addInterference', e.target.checked)}
                className="w-4 h-4 text-blue-600"
              />
              <span className="text-sm text-gray-700">Add Interference</span>
            </label>
            <label className="flex items-center space-x-2">
              <input
                type="checkbox"
                checked={params.addMultipath}
                onChange={(e) => handleChange('addMultipath', e.target.checked)}
                className="w-4 h-4 text-blue-600"
              />
              <span className="text-sm text-gray-700">Add Multipath</span>
            </label>
          </div>
        </div>

        {/* Run Button */}
        <button
          onClick={handleSubmit}
          disabled={isRunning}
          className={`w-full py-3 rounded-lg font-semibold transition-all ${
            isRunning
              ? 'bg-gray-400 cursor-not-allowed'
              : 'bg-green-600 hover:bg-green-700 text-white shadow-lg'
          }`}
        >
          {isRunning ? 'Running Simulation...' : 'Run Simulation'}
        </button>
      </div>
    </div>
  );
}