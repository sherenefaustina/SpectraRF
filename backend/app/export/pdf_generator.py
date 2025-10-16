from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
import os
import matplotlib.pyplot as plt
import numpy as np
from typing import Dict, List


class PDFReportGenerator:
    """
    Generate PDF reports for simulation results and device scans
    """
    
    def __init__(self, output_dir: str = "exports/pdf"):
        """
        Initialize PDF generator
        
        Args:
            output_dir: Output directory for PDF files
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        self.styles = getSampleStyleSheet()
        self._create_custom_styles()
    
    def _create_custom_styles(self):
        """Create custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#333333'),
            spaceAfter=12,
            fontName='Helvetica-Bold'
        ))
        
        # Info style
        self.styles.add(ParagraphStyle(
            name='InfoText',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#666666'),
            spaceAfter=6
        ))
    
    def generate_simulation_report(self, simulation_data: Dict, filename: str = None) -> str:
        """
        Generate PDF report for transceiver simulation
        
        Args:
            simulation_data: Simulation results dictionary
            filename: Output filename (auto-generated if None)
        
        Returns:
            Path to generated PDF file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"simulation_report_{timestamp}.pdf"
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Create PDF document
        doc = SimpleDocTemplate(filepath, pagesize=letter)
        story = []
        
        # Title
        title = Paragraph("SpectraRF Simulation Report", self.styles['CustomTitle'])
        story.append(title)
        story.append(Spacer(1, 0.3*inch))
        
        # Metadata section
        story.append(Paragraph("Report Information", self.styles['CustomSubtitle']))
        metadata = [
            ['Generated:', datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
            ['Simulation ID:', str(simulation_data.get('id', 'N/A'))],
            ['Modulation Type:', simulation_data.get('config', {}).get('modulation_type', 'N/A')],
            ['Duration:', f"{simulation_data.get('duration', 'N/A')} seconds"]
        ]
        
        metadata_table = Table(metadata, colWidths=[2*inch, 4*inch])
        metadata_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
        ]))
        story.append(metadata_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Configuration section
        story.append(Paragraph("Simulation Configuration", self.styles['CustomSubtitle']))
        config = simulation_data.get('config', {})
        config_data = [
            ['Parameter', 'Value'],
            ['Carrier Frequency', f"{config.get('carrier_freq', 'N/A')} Hz"],
            ['SNR', f"{config.get('snr_db', 'N/A')} dB"],
            ['Bandwidth', f"{config.get('bandwidth', 'N/A')} Hz"],
            ['Sample Rate', f"{config.get('sample_rate', 44100)} Hz"],
            ['Signal Source', config.get('signal_source', 'N/A')]
        ]
        
        config_table = Table(config_data, colWidths=[2.5*inch, 3.5*inch])
        config_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4a90e2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')])
        ]))
        story.append(config_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Performance Metrics section
        story.append(Paragraph("Performance Metrics", self.styles['CustomSubtitle']))
        metrics = simulation_data.get('metrics', {})
        metrics_data = [
            ['Metric', 'Value', 'Status'],
            ['SNR', f"{metrics.get('snr_db', 0):.2f} dB", self._get_snr_status(metrics.get('snr_db', 0))],
            ['BER', f"{metrics.get('ber', 0):.6f}", self._get_ber_status(metrics.get('ber', 0))],
            ['Correlation', f"{metrics.get('correlation', 0):.4f}", self._get_correlation_status(metrics.get('correlation', 0))],
            ['RMSE', f"{metrics.get('rmse', 0):.6f}", 'N/A'],
            ['THD', f"{metrics.get('thd_percent', 0):.2f}%", self._get_thd_status(metrics.get('thd_percent', 0))]
        ]
        
        metrics_table = Table(metrics_data, colWidths=[2*inch, 2*inch, 2*inch])
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#50c878')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')])
        ]))
        story.append(metrics_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Generate and add plots
        if 'original_signal' in simulation_data and 'demodulated_signal' in simulation_data:
            plot_path = self._create_signal_plots(simulation_data)
            if plot_path and os.path.exists(plot_path):
                story.append(Paragraph("Signal Comparison", self.styles['CustomSubtitle']))
                img = Image(plot_path, width=6*inch, height=4*inch)
                story.append(img)
                story.append(Spacer(1, 0.2*inch))
        
        # Summary/Conclusion
        story.append(PageBreak())
        story.append(Paragraph("Analysis Summary", self.styles['CustomSubtitle']))
        
        summary_text = self._generate_summary(metrics)
        summary_para = Paragraph(summary_text, self.styles['Normal'])
        story.append(summary_para)
        
        # Build PDF
        doc.build(story)
        
        print(f"✅ PDF report generated: {filepath}")
        return filepath
    
    def generate_scan_report(self, devices: List[Dict], filename: str = None) -> str:
        """
        Generate PDF report for device scan results
        
        Args:
            devices: List of detected devices
            filename: Output filename
        
        Returns:
            Path to generated PDF file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"scan_report_{timestamp}.pdf"
        
        filepath = os.path.join(self.output_dir, filename)
        
        doc = SimpleDocTemplate(filepath, pagesize=letter)
        story = []
        
        # Title
        title = Paragraph("SpectraRF Device Scan Report", self.styles['CustomTitle'])
        story.append(title)
        story.append(Spacer(1, 0.3*inch))
        
        # Summary
        story.append(Paragraph("Scan Summary", self.styles['CustomSubtitle']))
        wifi_count = sum(1 for d in devices if d.get('device_type') == 'wifi')
        bt_count = sum(1 for d in devices if d.get('device_type') == 'bluetooth')
        
        summary_data = [
            ['Total Devices Found:', str(len(devices))],
            ['WiFi Devices:', str(wifi_count)],
            ['Bluetooth Devices:', str(bt_count)],
            ['Scan Time:', datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
        ]
        
        summary_table = Table(summary_data, colWidths=[2.5*inch, 3.5*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Device list
        story.append(Paragraph("Detected Devices", self.styles['CustomSubtitle']))
        
        device_data = [['Type', 'Name/SSID', 'MAC Address', 'RSSI (dBm)', 'Channel']]
        
        for device in devices:
            device_data.append([
                device.get('device_type', 'N/A').upper(),
                device.get('ssid') or device.get('device_name', 'Unknown'),
                device.get('mac_address', 'N/A'),
                f"{device.get('rssi', 0):.1f}",
                str(device.get('channel', 'N/A'))
            ])
        
        device_table = Table(device_data, colWidths=[0.8*inch, 2*inch, 1.8*inch, 1*inch, 0.8*inch])
        device_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4a90e2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')])
        ]))
        story.append(device_table)
        
        # Build PDF
        doc.build(story)
        
        print(f"✅ Scan report generated: {filepath}")
        return filepath
    
    def _create_signal_plots(self, simulation_data: Dict) -> str:
        """Create signal comparison plots"""
        try:
            fig, axes = plt.subplots(2, 2, figsize=(12, 8))
            fig.suptitle('Signal Analysis', fontsize=16, fontweight='bold')
            
            original = np.array(simulation_data.get('original_signal', []))[:1000]
            modulated = np.array(simulation_data.get('modulated_signal', []))[:1000]
            channel = np.array(simulation_data.get('channel_signal', []))[:1000]
            demodulated = np.array(simulation_data.get('demodulated_signal', []))[:1000]
            time = np.array(simulation_data.get('time_array', []))[:1000]
            
            # Original signal
            axes[0, 0].plot(time, original, 'b-', linewidth=1)
            axes[0, 0].set_title('Original Signal')
            axes[0, 0].set_xlabel('Time (s)')
            axes[0, 0].set_ylabel('Amplitude')
            axes[0, 0].grid(True, alpha=0.3)
            
            # Modulated signal
            axes[0, 1].plot(time, modulated, 'g-', linewidth=0.5)
            axes[0, 1].set_title('Modulated Signal')
            axes[0, 1].set_xlabel('Time (s)')
            axes[0, 1].set_ylabel('Amplitude')
            axes[0, 1].grid(True, alpha=0.3)
            
            # Channel signal (with noise)
            axes[1, 0].plot(time, channel, 'r-', linewidth=0.5, alpha=0.7)
            axes[1, 0].set_title('Channel Signal (with Noise)')
            axes[1, 0].set_xlabel('Time (s)')
            axes[1, 0].set_ylabel('Amplitude')
            axes[1, 0].grid(True, alpha=0.3)
            
            # Demodulated signal
            axes[1, 1].plot(time, demodulated, 'm-', linewidth=1)
            axes[1, 1].set_title('Demodulated Signal')
            axes[1, 1].set_xlabel('Time (s)')
            axes[1, 1].set_ylabel('Amplitude')
            axes[1, 1].grid(True, alpha=0.3)
            
            plt.tight_layout()
            
            # Save plot
            plot_path = os.path.join(self.output_dir, 'temp_plot.png')
            plt.savefig(plot_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return plot_path
        
        except Exception as e:
            print(f"⚠️ Error creating plots: {e}")
            return None
    
    def _get_snr_status(self, snr: float) -> str:
        """Get status label for SNR"""
        if snr >= 20:
            return "Excellent"
        elif snr >= 10:
            return "Good"
        elif snr >= 5:
            return "Fair"
        else:
            return "Poor"
    
    def _get_ber_status(self, ber: float) -> str:
        """Get status label for BER"""
        if ber < 1e-5:
            return "Excellent"
        elif ber < 1e-3:
            return "Good"
        elif ber < 0.01:
            return "Fair"
        else:
            return "Poor"
    
    def _get_correlation_status(self, corr: float) -> str:
        """Get status label for correlation"""
        if corr >= 0.95:
            return "Excellent"
        elif corr >= 0.85:
            return "Good"
        elif corr >= 0.70:
            return "Fair"
        else:
            return "Poor"
    
    def _get_thd_status(self, thd: float) -> str:
        """Get status label for THD"""
        if thd < 1:
            return "Excellent"
        elif thd < 5:
            return "Good"
        elif thd < 10:
            return "Fair"
        else:
            return "Poor"
    
    def _generate_summary(self, metrics: Dict) -> str:
        """Generate analysis summary text"""
        snr = metrics.get('snr_db', 0)
        ber = metrics.get('ber', 0)
        corr = metrics.get('correlation', 0)
        
        summary = f"<b>Overall Performance:</b><br/><br/>"
        
        if snr >= 15 and ber < 1e-3 and corr >= 0.9:
            summary += "The simulation demonstrates <b>excellent</b> performance. "
            summary += "Signal quality is high with minimal distortion and noise. "
        elif snr >= 10 and ber < 0.01 and corr >= 0.8:
            summary += "The simulation shows <b>good</b> performance. "
            summary += "Signal quality is acceptable for most applications. "
        elif snr >= 5:
            summary += "The simulation exhibits <b>fair</b> performance. "
            summary += "Signal degradation is noticeable and may affect reliability. "
        else:
            summary += "The simulation indicates <b>poor</b> performance. "
            summary += "Significant signal degradation detected. "
        
        summary += f"<br/><br/>The measured SNR of {snr:.2f} dB indicates "
        summary += f"{'strong' if snr >= 15 else 'moderate' if snr >= 10 else 'weak'} signal quality. "
        summary += f"The Bit Error Rate of {ber:.6f} is {'within acceptable limits' if ber < 0.01 else 'higher than recommended'}."
        
        return summary