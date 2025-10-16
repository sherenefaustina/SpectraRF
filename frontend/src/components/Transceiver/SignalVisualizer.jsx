import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Activity } from 'lucide-react';

export default function SignalVisualizer({ results }) {
  if (!results || !results.original_signal) {
    return (
      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex items-center space-x-2 mb-4">
          <Activity className="w-6 h-6 text-blue-600" />
          <h3 className="text-xl font-bold">Signal Visualization</h3>
        </div>
        <div className="bg-gray-50 rounded-lg p-12 text-center">
          <Activity className="w-16 h-16 mx-auto text-gray-300 mb-4" />
          <p className="text-gray-500">Run a simulation to see waveforms</p>
        </div>
      </div>
    );
  }

  // Prepare data for charts
  const prepareChartData = (original, modulated, channel, demodulated, time) => {
    const maxPoints = 500; // Limit points for performance
    const step = Math.ceil(original.length / maxPoints);
    const data = [];

    for (let i = 0; i < original.length; i += step) {
      data.push({
        time: time[i]?.toFixed(4) || (i / 44100).toFixed(4),
        original: original[i],
        modulated: modulated[i],
        channel: channel[i],
        demodulated: demodulated[i]
      });
    }

    return data;
  };

  const chartData = prepareChartData(
    results.original_signal,
    results.modulated_signal,
    results.channel_signal,
    results.demodulated_signal,
    results.time_array
  );

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex items-center space-x-2 mb-6">
        <Activity className="w-6 h-6 text-blue-600" />
        <h3 className="text-xl font-bold">Signal Visualization</h3>
      </div>

      <div className="space-y-6">
        {/* Original Signal */}
        <div>
          <h4 className="text-sm font-semibold text-gray-700 mb-3">Original Signal</h4>
          <div className="bg-gray-50 rounded-lg p-4">
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis 
                  dataKey="time" 
                  label={{ value: 'Time (s)', position: 'insideBottom', offset: -5 }}
                />
                <YAxis label={{ value: 'Amplitude', angle: -90, position: 'insideLeft' }} />
                <Tooltip />
                <Line 
                  type="monotone" 
                  dataKey="original" 
                  stroke="#3b82f6" 
                  dot={false}
                  strokeWidth={2}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Modulated Signal */}
        <div>
          <h4 className="text-sm font-semibold text-gray-700 mb-3">Modulated Signal (RF Carrier)</h4>
          <div className="bg-gray-50 rounded-lg p-4">
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis 
                  dataKey="time" 
                  label={{ value: 'Time (s)', position: 'insideBottom', offset: -5 }}
                />
                <YAxis label={{ value: 'Amplitude', angle: -90, position: 'insideLeft' }} />
                <Tooltip />
                <Line 
                  type="monotone" 
                  dataKey="modulated" 
                  stroke="#10b981" 
                  dot={false}
                  strokeWidth={1}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Channel Signal (with noise) */}
        <div>
          <h4 className="text-sm font-semibold text-gray-700 mb-3">Channel Signal (with Noise)</h4>
          <div className="bg-gray-50 rounded-lg p-4">
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis 
                  dataKey="time" 
                  label={{ value: 'Time (s)', position: 'insideBottom', offset: -5 }}
                />
                <YAxis label={{ value: 'Amplitude', angle: -90, position: 'insideLeft' }} />
                <Tooltip />
                <Line 
                  type="monotone" 
                  dataKey="channel" 
                  stroke="#ef4444" 
                  dot={false}
                  strokeWidth={1}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Demodulated Signal */}
        <div>
          <h4 className="text-sm font-semibold text-gray-700 mb-3">Demodulated Signal (Recovered)</h4>
          <div className="bg-gray-50 rounded-lg p-4">
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis 
                  dataKey="time" 
                  label={{ value: 'Time (s)', position: 'insideBottom', offset: -5 }}
                />
                <YAxis label={{ value: 'Amplitude', angle: -90, position: 'insideLeft' }} />
                <Tooltip />
                <Line 
                  type="monotone" 
                  dataKey="demodulated" 
                  stroke="#8b5cf6" 
                  dot={false}
                  strokeWidth={2}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Comparison Chart */}
        <div>
          <h4 className="text-sm font-semibold text-gray-700 mb-3">Original vs Demodulated Comparison</h4>
          <div className="bg-gray-50 rounded-lg p-4">
            <ResponsiveContainer width="100%" height={250}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis 
                  dataKey="time" 
                  label={{ value: 'Time (s)', position: 'insideBottom', offset: -5 }}
                />
                <YAxis label={{ value: 'Amplitude', angle: -90, position: 'insideLeft' }} />
                <Tooltip />
                <Legend />
                <Line 
                  type="monotone" 
                  dataKey="original" 
                  stroke="#3b82f6" 
                  name="Original"
                  dot={false}
                  strokeWidth={2}
                />
                <Line 
                  type="monotone" 
                  dataKey="demodulated" 
                  stroke="#8b5cf6" 
                  name="Demodulated"
                  dot={false}
                  strokeWidth={2}
                  strokeDasharray="5 5"
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}