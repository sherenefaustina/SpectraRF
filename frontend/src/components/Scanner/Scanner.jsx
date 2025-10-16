import { useState, useEffect } from 'react';
import ScanControl from './ScanControl';
import DeviceList from './DeviceList';
import DeviceDetail from './DeviceDetail';
import wsService from '../../services/websocket';
import { deviceAPI } from '../../services/api';

export default function Scanner() {
  const [devices, setDevices] = useState([]);
  const [isScanning, setIsScanning] = useState(false);
  const [selectedDevice, setSelectedDevice] = useState(null);
  const [deviceHistory, setDeviceHistory] = useState([]);

  useEffect(() => {
    // Load existing devices on mount
    loadDevices();

    // Setup WebSocket listener
    wsService.onScanMessage(handleScanMessage);

    // Cleanup on unmount
    return () => {
      if (isScanning) {
        wsService.stopScan();
        wsService.disconnectScan();
      }
    };
  }, []);

  const loadDevices = async () => {
    try {
      const data = await deviceAPI.getDevices();
      setDevices(data);
    } catch (error) {
      console.error('Error loading devices:', error);
    }
  };

  const handleScanMessage = (data) => {
    console.log('Scan message received:', data);

    if (data.type === 'scan_update' && data.devices) {
      // Update devices list
      setDevices(prevDevices => {
        const newDevices = [...prevDevices];
        
        data.devices.forEach(newDevice => {
          const existingIndex = newDevices.findIndex(
            d => d.mac_address === newDevice.mac_address
          );
          
          if (existingIndex >= 0) {
            // Update existing device
            newDevices[existingIndex] = {
              ...newDevices[existingIndex],
              ...newDevice
            };
          } else {
            // Add new device
            newDevices.push(newDevice);
          }
        });
        
        return newDevices;
      });
    }
  };

  const handleStartScan = (scanType) => {
    // Connect WebSocket
    wsService.connectScan();
    
    // Wait a bit for connection, then start scan
    setTimeout(() => {
      wsService.startScan(scanType);
      setIsScanning(true);
    }, 500);
  };

  const handleStopScan = () => {
    wsService.stopScan();
    wsService.disconnectScan();
    setIsScanning(false);
  };

  const handleSelectDevice = async (device) => {
    setSelectedDevice(device);
    
    // Load device history
    try {
      const historyData = await deviceAPI.getDeviceHistory(device.mac_address, 1);
      
      // Format for chart
      const formatted = historyData.history.map(item => ({
        time: new Date(item.timestamp).toLocaleTimeString(),
        rssi: item.rssi
      }));
      
      setDeviceHistory(formatted);
    } catch (error) {
      console.error('Error loading device history:', error);
      setDeviceHistory([]);
    }
  };

  const handleDeleteDevice = async (macAddress) => {
    if (window.confirm('Are you sure you want to delete this device?')) {
      try {
        await deviceAPI.deleteDevice(macAddress);
        setDevices(devices.filter(d => d.mac_address !== macAddress));
      } catch (error) {
        console.error('Error deleting device:', error);
        alert('Failed to delete device');
      }
    }
  };

  const handleCloseDetail = () => {
    setSelectedDevice(null);
    setDeviceHistory([]);
  };

  return (
    <div className="space-y-6">
      <ScanControl
        onStartScan={handleStartScan}
        onStopScan={handleStopScan}
        isScanning={isScanning}
      />

      <DeviceList
        devices={devices}
        onSelectDevice={handleSelectDevice}
        onDeleteDevice={handleDeleteDevice}
      />

      {selectedDevice && (
        <DeviceDetail
          device={selectedDevice}
          history={deviceHistory}
          onClose={handleCloseDetail}
        />
      )}
    </div>
  );
}