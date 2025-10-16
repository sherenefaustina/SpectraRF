import axios from 'axios';

// Base API configuration
const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Device API endpoints
export const deviceAPI = {
  // Get all devices
  getDevices: async (deviceType = null) => {
    const params = deviceType ? { device_type: deviceType } : {};
    const response = await api.get('/devices', { params });
    return response.data;
  },

  // Get specific device
  getDevice: async (macAddress) => {
    const response = await api.get(`/devices/${macAddress}`);
    return response.data;
  },

  // Get device RSSI history
  getDeviceHistory: async (macAddress, hours = 24) => {
    const response = await api.get(`/devices/${macAddress}/history`, {
      params: { hours }
    });
    return response.data;
  },

  // Delete device
  deleteDevice: async (macAddress) => {
    const response = await api.delete(`/devices/${macAddress}`);
    return response.data;
  },
};

// Simulation API endpoints
export const simulationAPI = {
  // Create new simulation
  createSimulation: async (params) => {
    const response = await api.post('/simulate', params);
    return response.data;
  },

  // Get all simulations
  getSimulations: async (limit = 50) => {
    const response = await api.get('/simulations', { params: { limit } });
    return response.data;
  },

  // Get specific simulation
  getSimulation: async (simulationId) => {
    const response = await api.get(`/simulations/${simulationId}`);
    return response.data;
  },

  // Delete simulation
  deleteSimulation: async (simulationId) => {
    const response = await api.delete(`/simulations/${simulationId}`);
    return response.data;
  },
};

// Statistics API endpoint
export const statsAPI = {
  getStats: async () => {
    const response = await api.get('/stats');
    return response.data;
  },
};

// Audio upload API
export const audioAPI = {
  uploadAudio: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await api.post('/upload-audio', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },
};

export default api;