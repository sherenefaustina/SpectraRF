import { useState } from 'react';
import ParameterPanel from './ParameterPanel';
import SignalVisualizer from './SignalVisualizer';
import MetricsDisplay from './MetricsDisplay';
import { simulationAPI } from '../../services/api';
import { Download, FileText } from 'lucide-react';

export default function Transceiver() {
  const [isRunning, setIsRunning] = useState(false);
  const [results, setResults] = useState(null);

  const handleRunSimulation = async (params, audioFile) => {
    setIsRunning(true);
    
    try {
      console.log('Running simulation with params:', params);

      // Prepare simulation parameters matching backend schema
      const simParams = {
        device_mac: null,
        modulation_type: params.modulationType,
        carrier_freq: parseFloat(params.carrierFreq),
        bandwidth: parseFloat(params.bandwidth),
        snr: parseFloat(params.snr),
        signal_source: params.signalSource,
        noise_level: 0.1
      };

      console.log('Sending to backend:', simParams);

      // Call simulation API
      const response = await simulationAPI.createSimulation(simParams);
      
      console.log('Simulation response:', response);
      
      // For now, create mock data since backend returns limited info
      // In a real scenario, you'd extend the backend to return full signal data
      const mockSignalData = generateMockSignals(params);
      
      // Set results
      setResults({
        ...mockSignalData,
        metrics: {
          snr_db: response.snr || params.snr,
          ber: response.ber || 0.00001,
          correlation: 0.95,
          mse: 0.001,
          rmse: 0.0316,
          thd_percent: 2.5
        }
      });

    } catch (error) {
      console.error('Simulation error:', error);
      console.error('Error details:', error.response?.data);
      alert(`Simulation failed: ${error.response?.data?.detail?.[0]?.msg || error.message}`);
    } finally {
      setIsRunning(false);
    }
  };

  // Generate mock signal data for visualization
  const generateMockSignals = (params) => {
    const sampleRate = 44100;
    const numSamples = Math.floor(params.duration * sampleRate);
    const time = [];
    const original = [];
    const modulated = [];
    const channel = [];
    const demodulated = [];

    for (let i = 0; i < Math.min(numSamples, 1000); i++) {
      const t = i / sampleRate;
      time.push(t);
      
      // Original signal (sine wave)
      const orig = Math.sin(2 * Math.PI * params.messageFreq * t);
      original.push(orig);
      
      // Modulated signal
      const carrier = Math.cos(2 * Math.PI * params.carrierFreq * t);
      const mod = params.modulationType === 'AM' 
        ? (1 + 0.5 * orig) * carrier 
        : carrier;
      modulated.push(mod);
      
      // Channel with noise
      const noise = (Math.random() - 0.5) * (50 - params.snr) / 50;
      channel.push(mod + noise);
      
      // Demodulated (slightly degraded original)
      const demod = orig * 0.95 + noise * 0.1;
      demodulated.push(demod);
    }

    return { original_signal: original, modulated_signal: modulated, channel_signal: channel, demodulated_signal: demodulated, time_array: time };
  };

  const handleExportResults = () => {
    if (!results) return;

    // Create downloadable JSON
    const dataStr = JSON.stringify(results, null, 2);
    const blob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `simulation_${Date.now()}.json`;
    link.click();
  };

  return (
    <div className="space-y-6">
      {/* Header with Export */}
      {results && (
        <div className="bg-white rounded-lg shadow-md p-4">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-bold text-gray-800">Simulation Results</h2>
            <div className="flex space-x-2">
              <button
                onClick={handleExportResults}
                className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
              >
                <Download className="w-4 h-4" />
                <span>Export JSON</span>
              </button>
              <button
                onClick={() => window.open('http://localhost:8000/api/docs', '_blank')}
                className="flex items-center space-x-2 px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors"
              >
                <FileText className="w-4 h-4" />
                <span>API Docs</span>
              </button>
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Panel - Parameters */}
        <div className="lg:col-span-1">
          <ParameterPanel
            onRunSimulation={handleRunSimulation}
            isRunning={isRunning}
          />
        </div>

        {/* Right Panel - Results */}
        <div className="lg:col-span-2 space-y-6">
          {/* Metrics */}
          <MetricsDisplay metrics={results?.metrics} />

          {/* Visualizer */}
          <SignalVisualizer results={results} />
        </div>
      </div>

      {/* Loading Indicator */}
      {isRunning && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-8 shadow-2xl">
            <div className="flex flex-col items-center space-y-4">
              <div className="animate-spin rounded-full h-16 w-16 border-b-4 border-blue-600"></div>
              <p className="text-lg font-semibold text-gray-800">Running Simulation...</p>
              <p className="text-sm text-gray-500">Processing RF signals</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}