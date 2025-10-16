import csv
import os
from datetime import datetime
from typing import List, Dict, Any
import numpy as np


class CSVExporter:
    """
    Export data to CSV format
    """
    
    def __init__(self, output_dir: str = "exports/csv"):
        """
        Initialize CSV exporter
        
        Args:
            output_dir: Output directory for CSV files
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def export_devices(self, devices: List[Dict], filename: str = None) -> str:
        """
        Export device scan results to CSV
        
        Args:
            devices: List of device dictionaries
            filename: Output filename (auto-generated if None)
        
        Returns:
            Path to generated CSV file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"devices_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Define CSV columns
        fieldnames = [
            'device_type',
            'mac_address',
            'ssid',
            'device_name',
            'rssi',
            'channel',
            'frequency',
            'vendor',
            'first_seen',
            'last_seen'
        ]
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            # Write header
            writer.writeheader()
            
            # Write device data
            for device in devices:
                row = {}
                for field in fieldnames:
                    value = device.get(field, '')
                    
                    # Format datetime objects
                    if field in ['first_seen', 'last_seen'] and value:
                        if hasattr(value, 'strftime'):
                            value = value.strftime('%Y-%m-%d %H:%M:%S')
                        elif hasattr(value, 'isoformat'):
                            value = value.isoformat()
                    
                    row[field] = value
                
                writer.writerow(row)
        
        print(f"✅ Devices exported to CSV: {filepath}")
        return filepath
    
    def export_rssi_history(
        self,
        mac_address: str,
        history: List[Dict],
        filename: str = None
    ) -> str:
        """
        Export RSSI history for a device to CSV
        
        Args:
            mac_address: Device MAC address
            history: List of RSSI measurements with timestamps
            filename: Output filename
        
        Returns:
            Path to generated CSV file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_mac = mac_address.replace(':', '_')
            filename = f"rssi_history_{safe_mac}_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        fieldnames = ['timestamp', 'rssi', 'channel']
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for record in history:
                row = {
                    'timestamp': record.get('timestamp', ''),
                    'rssi': record.get('rssi', ''),
                    'channel': record.get('channel', '')
                }
                writer.writerow(row)
        
        print(f"✅ RSSI history exported to CSV: {filepath}")
        return filepath
    
    def export_simulation_results(
        self,
        simulation_data: Dict,
        filename: str = None
    ) -> str:
        """
        Export simulation results to CSV
        
        Args:
            simulation_data: Simulation results dictionary
            filename: Output filename
        
        Returns:
            Path to generated CSV file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"simulation_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Export metadata and metrics
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Header
            writer.writerow(['SpectraRF Simulation Results'])
            writer.writerow(['Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
            writer.writerow([])
            
            # Configuration
            writer.writerow(['Configuration'])
            config = simulation_data.get('config', {})
            for key, value in config.items():
                writer.writerow([key, value])
            writer.writerow([])
            
            # Metrics
            writer.writerow(['Performance Metrics'])
            metrics = simulation_data.get('metrics', {})
            for key, value in metrics.items():
                if isinstance(value, float):
                    value = f"{value:.6f}"
                writer.writerow([key, value])
            writer.writerow([])
        
        print(f"✅ Simulation results exported to CSV: {filepath}")
        return filepath
    
    def export_signal_data(
        self,
        signal_data: Dict[str, np.ndarray],
        filename: str = None
    ) -> str:
        """
        Export signal waveforms to CSV
        
        Args:
            signal_data: Dictionary with signal arrays (e.g., {'original': array, 'modulated': array})
            filename: Output filename
        
        Returns:
            Path to generated CSV file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"signals_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Get signal names and ensure all arrays have same length
        signal_names = list(signal_data.keys())
        max_len = max(len(signal_data[name]) for name in signal_names)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Header
            header = ['sample_index'] + signal_names
            writer.writerow(header)
            
            # Write data row by row
            for i in range(max_len):
                row = [i]
                for name in signal_names:
                    signal = signal_data[name]
                    if i < len(signal):
                        row.append(f"{signal[i]:.6f}")
                    else:
                        row.append('')
                writer.writerow(row)
        
        print(f"✅ Signal data exported to CSV: {filepath}")
        return filepath
    
    def export_spectrum_data(
        self,
        frequencies: np.ndarray,
        magnitudes: np.ndarray,
        filename: str = None
    ) -> str:
        """
        Export frequency spectrum data to CSV
        
        Args:
            frequencies: Frequency array
            magnitudes: Magnitude array
            filename: Output filename
        
        Returns:
            Path to generated CSV file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"spectrum_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Header
            writer.writerow(['frequency_hz', 'magnitude_db'])
            
            # Write data
            min_len = min(len(frequencies), len(magnitudes))
            for i in range(min_len):
                writer.writerow([f"{frequencies[i]:.2f}", f"{magnitudes[i]:.4f}"])
        
        print(f"✅ Spectrum data exported to CSV: {filepath}")
        return filepath
    
    def export_statistics(
        self,
        stats_data: Dict,
        filename: str = None
    ) -> str:
        """
        Export statistics summary to CSV
        
        Args:
            stats_data: Statistics dictionary
            filename: Output filename
        
        Returns:
            Path to generated CSV file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"statistics_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Header
            writer.writerow(['SpectraRF Statistics Summary'])
            writer.writerow(['Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
            writer.writerow([])
            
            # Write all statistics
            writer.writerow(['Metric', 'Value'])
            for key, value in stats_data.items():
                writer.writerow([key, value])
        
        print(f"✅ Statistics exported to CSV: {filepath}")
        return filepath
    
    def export_comparison(
        self,
        data_dict: Dict[str, List[Any]],
        filename: str = None
    ) -> str:
        """
        Export comparison data (multiple columns)
        
        Args:
            data_dict: Dictionary where keys are column names and values are lists
            filename: Output filename
        
        Returns:
            Path to generated CSV file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"comparison_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Get all column names
        columns = list(data_dict.keys())
        
        # Get maximum length
        max_len = max(len(data_dict[col]) for col in columns)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Header
            writer.writerow(columns)
            
            # Write rows
            for i in range(max_len):
                row = []
                for col in columns:
                    data = data_dict[col]
                    if i < len(data):
                        value = data[i]
                        # Format floats
                        if isinstance(value, float):
                            value = f"{value:.6f}"
                        row.append(value)
                    else:
                        row.append('')
                writer.writerow(row)
        
        print(f"✅ Comparison data exported to CSV: {filepath}")
        return filepath
    
    def export_batch(
        self,
        data_list: List[Dict],
        filename: str = None,
        fieldnames: List[str] = None
    ) -> str:
        """
        Export batch data to CSV
        
        Args:
            data_list: List of dictionaries to export
            filename: Output filename
            fieldnames: List of field names (auto-detected if None)
        
        Returns:
            Path to generated CSV file
        """
        if not data_list:
            print("⚠️ No data to export")
            return None
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"batch_export_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Auto-detect fieldnames if not provided
        if fieldnames is None:
            fieldnames = list(data_list[0].keys())
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            
            for item in data_list:
                # Filter item to only include specified fields
                row = {k: item.get(k, '') for k in fieldnames}
                writer.writerow(row)
        
        print(f"✅ Batch data exported to CSV: {filepath}")
        return filepath
    
    def append_to_csv(
        self,
        filepath: str,
        data: Dict,
        create_if_missing: bool = True
    ) -> bool:
        """
        Append a row to existing CSV file
        
        Args:
            filepath: Path to CSV file
            data: Dictionary with data to append
            create_if_missing: Create file if it doesn't exist
        
        Returns:
            True if successful
        """
        file_exists = os.path.exists(filepath)
        
        if not file_exists and not create_if_missing:
            print(f"⚠️ File not found: {filepath}")
            return False
        
        try:
            mode = 'a' if file_exists else 'w'
            
            with open(filepath, mode, newline='', encoding='utf-8') as csvfile:
                fieldnames = list(data.keys())
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                # Write header if new file
                if not file_exists:
                    writer.writeheader()
                
                writer.writerow(data)
            
            return True
        
        except Exception as e:
            print(f"❌ Error appending to CSV: {e}")
            return False
    
    def merge_csv_files(
        self,
        input_files: List[str],
        output_filename: str = None
    ) -> str:
        """
        Merge multiple CSV files into one
        
        Args:
            input_files: List of CSV file paths to merge
            output_filename: Output filename
        
        Returns:
            Path to merged CSV file
        """
        if not input_files:
            print("⚠️ No files to merge")
            return None
        
        if output_filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"merged_{timestamp}.csv"
        
        output_filepath = os.path.join(self.output_dir, output_filename)
        
        all_data = []
        fieldnames = set()
        
        # Read all files
        for filepath in input_files:
            if not os.path.exists(filepath):
                print(f"⚠️ File not found: {filepath}")
                continue
            
            try:
                with open(filepath, 'r', encoding='utf-8') as csvfile:
                    reader = csv.DictReader(csvfile)
                    for row in reader:
                        all_data.append(row)
                        fieldnames.update(row.keys())
            except Exception as e:
                print(f"⚠️ Error reading {filepath}: {e}")
        
        if not all_data:
            print("⚠️ No data found in input files")
            return None
        
        # Write merged file
        fieldnames = list(fieldnames)
        
        with open(output_filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for row in all_data:
                writer.writerow(row)
        
        print(f"✅ Merged {len(input_files)} files into: {output_filepath}")
        return output_filepath
    
    def export_channel_analysis(
        self,
        channel_data: Dict,
        filename: str = None
    ) -> str:
        """
        Export channel analysis data to CSV
        
        Args:
            channel_data: Channel analysis results
            filename: Output filename
        
        Returns:
            Path to generated CSV file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"channel_analysis_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Header
            writer.writerow(['SpectraRF Channel Analysis'])
            writer.writerow(['Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
            writer.writerow([])
            
            # Quality metrics
            writer.writerow(['Quality Assessment'])
            writer.writerow(['Quality Level', channel_data.get('quality', 'N/A')])
            writer.writerow(['Quality Score', channel_data.get('score', 0)])
            writer.writerow([])
            
            # Profile data
            writer.writerow(['Channel Profile'])
            profile = channel_data.get('profile', {})
            for key, value in profile.items():
                writer.writerow([key, value])
        
        print(f"✅ Channel analysis exported to CSV: {filepath}")
        return filepath
    
    def export_performance_metrics(
        self,
        metrics_list: List[Dict],
        filename: str = None
    ) -> str:
        """
        Export performance metrics over time
        
        Args:
            metrics_list: List of metrics dictionaries with timestamps
            filename: Output filename
        
        Returns:
            Path to generated CSV file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"performance_metrics_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        if not metrics_list:
            print("⚠️ No metrics to export")
            return None
        
        # Get all unique keys
        all_keys = set()
        for metrics in metrics_list:
            all_keys.update(metrics.keys())
        
        fieldnames = ['timestamp'] + sorted([k for k in all_keys if k != 'timestamp'])
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for metrics in metrics_list:
                row = {}
                for field in fieldnames:
                    value = metrics.get(field, '')
                    
                    # Format values
                    if isinstance(value, float):
                        value = f"{value:.6f}"
                    elif hasattr(value, 'isoformat'):
                        value = value.isoformat()
                    
                    row[field] = value
                
                writer.writerow(row)
        
        print(f"✅ Performance metrics exported to CSV: {filepath}")
        return filepath


def quick_export_devices(devices: List[Dict], filename: str = None) -> str:
    """
    Quick convenience function to export devices
    
    Args:
        devices: List of device dictionaries
        filename: Output filename
    
    Returns:
        Path to generated CSV file
    """
    exporter = CSVExporter()
    return exporter.export_devices(devices, filename)


def quick_export_simulation(simulation_data: Dict, filename: str = None) -> str:
    """
    Quick convenience function to export simulation results
    
    Args:
        simulation_data: Simulation results dictionary
        filename: Output filename
    
    Returns:
        Path to generated CSV file
    """
    exporter = CSVExporter()
    return exporter.export_simulation_results(simulation_data, filename)