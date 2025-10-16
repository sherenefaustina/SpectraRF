import { TrendingUp, Activity, AlertCircle, CheckCircle } from 'lucide-react';

export default function MetricsDisplay({ metrics }) {
  if (!metrics) {
    return (
      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex items-center space-x-2 mb-4">
          <TrendingUp className="w-6 h-6 text-blue-600" />
          <h3 className="text-xl font-bold">Performance Metrics</h3>
        </div>
        <div className="bg-gray-50 rounded-lg p-12 text-center">
          <TrendingUp className="w-16 h-16 mx-auto text-gray-300 mb-4" />
          <p className="text-gray-500">Run a simulation to see metrics</p>
        </div>
      </div>
    );
  }

  const getStatusColor = (value, thresholds) => {
    if (value >= thresholds.excellent) return 'text-green-600 bg-green-100';
    if (value >= thresholds.good) return 'text-blue-600 bg-blue-100';
    if (value >= thresholds.fair) return 'text-yellow-600 bg-yellow-100';
    return 'text-red-600 bg-red-100';
  };

  const getStatusIcon = (value, thresholds) => {
    if (value >= thresholds.good) return <CheckCircle className="w-5 h-5" />;
    return <AlertCircle className="w-5 h-5" />;
  };

  const snrStatus = getStatusColor(metrics.snr_db, { excellent: 20, good: 10, fair: 5 });
  const corrStatus = getStatusColor(metrics.correlation, { excellent: 0.95, good: 0.85, fair: 0.7 });
  const berStatus = metrics.ber < 0.001 ? 'text-green-600 bg-green-100' : 
                    metrics.ber < 0.01 ? 'text-yellow-600 bg-yellow-100' : 
                    'text-red-600 bg-red-100';

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex items-center space-x-2 mb-6">
        <TrendingUp className="w-6 h-6 text-blue-600" />
        <h3 className="text-xl font-bold">Performance Metrics</h3>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {/* SNR */}
        <div className={`p-4 rounded-lg ${snrStatus}`}>
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-semibold">SNR</span>
            {getStatusIcon(metrics.snr_db, { good: 10 })}
          </div>
          <div className="text-2xl font-bold">{metrics.snr_db.toFixed(2)} dB</div>
          <p className="text-xs mt-1 opacity-80">Signal-to-Noise Ratio</p>
        </div>

        {/* BER */}
        <div className={`p-4 rounded-lg ${berStatus}`}>
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-semibold">BER</span>
            {metrics.ber < 0.01 ? <CheckCircle className="w-5 h-5" /> : <AlertCircle className="w-5 h-5" />}
          </div>
          <div className="text-2xl font-bold">{metrics.ber.toExponential(2)}</div>
          <p className="text-xs mt-1 opacity-80">Bit Error Rate</p>
        </div>

        {/* Correlation */}
        <div className={`p-4 rounded-lg ${corrStatus}`}>
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-semibold">Correlation</span>
            {getStatusIcon(metrics.correlation, { good: 0.85 })}
          </div>
          <div className="text-2xl font-bold">{metrics.correlation.toFixed(4)}</div>
          <p className="text-xs mt-1 opacity-80">Signal Similarity</p>
        </div>

        {/* MSE */}
        <div className="p-4 rounded-lg bg-gray-100 text-gray-700">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-semibold">MSE</span>
            <Activity className="w-5 h-5" />
          </div>
          <div className="text-2xl font-bold">{metrics.mse.toFixed(6)}</div>
          <p className="text-xs mt-1 opacity-80">Mean Squared Error</p>
        </div>

        {/* RMSE */}
        <div className="p-4 rounded-lg bg-gray-100 text-gray-700">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-semibold">RMSE</span>
            <Activity className="w-5 h-5" />
          </div>
          <div className="text-2xl font-bold">{metrics.rmse.toFixed(6)}</div>
          <p className="text-xs mt-1 opacity-80">Root Mean Squared Error</p>
        </div>

        {/* THD */}
        <div className="p-4 rounded-lg bg-gray-100 text-gray-700">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-semibold">THD</span>
            <Activity className="w-5 h-5" />
          </div>
          <div className="text-2xl font-bold">{metrics.thd_percent?.toFixed(2) || 'N/A'}%</div>
          <p className="text-xs mt-1 opacity-80">Total Harmonic Distortion</p>
        </div>
      </div>

      {/* Overall Quality Assessment */}
      <div className="mt-6 p-4 bg-gradient-to-r from-blue-50 to-purple-50 rounded-lg border border-blue-200">
        <h4 className="font-semibold text-gray-800 mb-2">Overall Assessment</h4>
        <p className="text-sm text-gray-700">
          {metrics.snr_db >= 20 && metrics.ber < 0.001 && metrics.correlation >= 0.95 ? (
            <span className="text-green-700 font-medium">
              ✓ Excellent performance - High quality signal transmission with minimal degradation.
            </span>
          ) : metrics.snr_db >= 10 && metrics.ber < 0.01 && metrics.correlation >= 0.85 ? (
            <span className="text-blue-700 font-medium">
              ✓ Good performance - Acceptable signal quality for most applications.
            </span>
          ) : metrics.snr_db >= 5 && metrics.correlation >= 0.7 ? (
            <span className="text-yellow-700 font-medium">
              ⚠ Fair performance - Signal degradation is noticeable. Consider adjusting parameters.
            </span>
          ) : (
            <span className="text-red-700 font-medium">
              ✗ Poor performance - Significant signal degradation detected. Increase SNR or reduce noise.
            </span>
          )}
        </p>
      </div>
    </div>
  );
}