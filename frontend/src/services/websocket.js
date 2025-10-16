// WebSocket Service for real-time updates

const WS_BASE_URL = 'ws://localhost:8000';

class WebSocketService {
  constructor() {
    this.scanSocket = null;
    this.simulationSocket = null;
    this.scanCallbacks = [];
    this.simulationCallbacks = [];
  }

  // Connect to scan WebSocket
  connectScan(onMessage) {
    if (this.scanSocket && this.scanSocket.readyState === WebSocket.OPEN) {
      console.log('Scan WebSocket already connected');
      return;
    }

    this.scanSocket = new WebSocket(`${WS_BASE_URL}/ws/scan`);

    this.scanSocket.onopen = () => {
      console.log('✅ Scan WebSocket connected');
    };

    this.scanSocket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        console.log('📡 Received scan data:', data);
        
        // Call all registered callbacks
        this.scanCallbacks.forEach(callback => callback(data));
        
        if (onMessage) {
          onMessage(data);
        }
      } catch (error) {
        console.error('Error parsing scan message:', error);
      }
    };

    this.scanSocket.onerror = (error) => {
      console.error('❌ Scan WebSocket error:', error);
    };

    this.scanSocket.onclose = () => {
      console.log('👋 Scan WebSocket disconnected');
      this.scanSocket = null;
    };
  }

  // Connect to simulation WebSocket
  connectSimulation(onMessage) {
    if (this.simulationSocket && this.simulationSocket.readyState === WebSocket.OPEN) {
      console.log('Simulation WebSocket already connected');
      return;
    }

    this.simulationSocket = new WebSocket(`${WS_BASE_URL}/ws/simulation`);

    this.simulationSocket.onopen = () => {
      console.log('✅ Simulation WebSocket connected');
    };

    this.simulationSocket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        console.log('🔊 Received simulation data:', data);
        
        // Call all registered callbacks
        this.simulationCallbacks.forEach(callback => callback(data));
        
        if (onMessage) {
          onMessage(data);
        }
      } catch (error) {
        console.error('Error parsing simulation message:', error);
      }
    };

    this.simulationSocket.onerror = (error) => {
      console.error('❌ Simulation WebSocket error:', error);
    };

    this.simulationSocket.onclose = () => {
      console.log('👋 Simulation WebSocket disconnected');
      this.simulationSocket = null;
    };
  }

  // Register callback for scan messages
  onScanMessage(callback) {
    this.scanCallbacks.push(callback);
  }

  // Register callback for simulation messages
  onSimulationMessage(callback) {
    this.simulationCallbacks.push(callback);
  }

  // Send scan command
  sendScanCommand(command, scanType = 'both') {
    if (!this.scanSocket || this.scanSocket.readyState !== WebSocket.OPEN) {
      console.error('Scan WebSocket not connected');
      return;
    }

    const message = {
      command: command,
      scan_type: scanType,
      timestamp: new Date().toISOString()
    };

    this.scanSocket.send(JSON.stringify(message));
    console.log('📤 Sent scan command:', message);
  }

  // Start scanning
  startScan(scanType = 'both') {
    this.sendScanCommand('start_scan', scanType);
  }

  // Stop scanning
  stopScan() {
    this.sendScanCommand('stop_scan');
  }

  // Send simulation command
  sendSimulationCommand(command, params = {}) {
    if (!this.simulationSocket || this.simulationSocket.readyState !== WebSocket.OPEN) {
      console.error('Simulation WebSocket not connected');
      return;
    }

    const message = {
      command: command,
      params: params,
      timestamp: new Date().toISOString()
    };

    this.simulationSocket.send(JSON.stringify(message));
    console.log('📤 Sent simulation command:', message);
  }

  // Run simulation
  runSimulation(params) {
    this.sendSimulationCommand('run_simulation', params);
  }

  // Stop simulation
  stopSimulation() {
    this.sendSimulationCommand('stop_simulation');
  }

  // Disconnect scan WebSocket
  disconnectScan() {
    if (this.scanSocket) {
      this.scanSocket.close();
      this.scanSocket = null;
      this.scanCallbacks = [];
    }
  }

  // Disconnect simulation WebSocket
  disconnectSimulation() {
    if (this.simulationSocket) {
      this.simulationSocket.close();
      this.simulationSocket = null;
      this.simulationCallbacks = [];
    }
  }

  // Disconnect all WebSockets
  disconnectAll() {
    this.disconnectScan();
    this.disconnectSimulation();
  }

  // Check if scan WebSocket is connected
  isScanConnected() {
    return this.scanSocket && this.scanSocket.readyState === WebSocket.OPEN;
  }

  // Check if simulation WebSocket is connected
  isSimulationConnected() {
    return this.simulationSocket && this.simulationSocket.readyState === WebSocket.OPEN;
  }
}

// Create singleton instance
const wsService = new WebSocketService();

export default wsService;