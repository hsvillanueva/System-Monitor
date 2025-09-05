import psutil
import time
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import json
import os

class SystemMonitor:
    def __init__(self, config_file="monitor_config.json"):
        # Get the directory where this script is located
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.config_path = os.path.join(script_dir, config_file)
        
        self.config = self.load_config(self.config_path)
        self.setup_logging()
        self.alerts_sent = {}
        
    def load_config(self, config_file):
        """Load configuration from JSON file"""
        default_config = {
            "thresholds": {
                "cpu_percent": 80,
                "memory_percent": 85,
                "disk_percent": 90,
                "network_threshold": 1000000  #bytes per second
            },
            "email": {
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender_email": "",
                "sender_password": "",
                "recipient_email": ""
            },
            "monitoring": {
                "interval": 60,  #seconds
                "log_file": "system_monitor.log",
                "report_file": "system_report.txt"
            }
        }
        
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config = json.load(f)
                #merge with defaults
                for key in default_config:
                    if key not in config:
                        config[key] = default_config[key]
                return config
        else:
            #create default config file
            with open(config_file, 'w') as f:
                json.dump(default_config, f, indent=4)
            return default_config
    
    def setup_logging(self):
        """Setup logging configuration"""
        # Get the directory where this script is located
        script_dir = os.path.dirname(os.path.abspath(__file__))
        log_file = os.path.join(script_dir, self.config["monitoring"]["log_file"])
        
        logging.basicConfig(
            filename=log_file,
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
    
    def get_system_stats(self):
        """Collect current system statistics"""
        stats = {
            "timestamp": datetime.now().isoformat(),
            "cpu_percent": psutil.cpu_percent(interval=1),
            "memory": psutil.virtual_memory()._asdict(),
            "disk": psutil.disk_usage('/')._asdict(),
            "network": psutil.net_io_counters()._asdict(),
            "processes": len(psutil.pids()),
            "boot_time": datetime.fromtimestamp(psutil.boot_time()).isoformat()
        }
        
        #add disk usage for all mounted drives
        stats["disk_usage"] = {}
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                stats["disk_usage"][partition.device] = {
                    "total": usage.total,
                    "used": usage.used,
                    "free": usage.free,
                    "percent": (usage.used / usage.total) * 100
                }
            except PermissionError:
                continue
        
        return stats
    
    def check_thresholds(self, stats):
        """Check if any thresholds are exceeded"""
        alerts = []
        thresholds = self.config["thresholds"]
        
        #CPU threshold
        if stats["cpu_percent"] > thresholds["cpu_percent"]:
            alerts.append(f"High CPU usage: {stats['cpu_percent']:.1f}%")
        
        #memory threshold
        if stats["memory"]["percent"] > thresholds["memory_percent"]:
            alerts.append(f"High memory usage: {stats['memory']['percent']:.1f}%")
        
        #disk threshold
        for device, usage in stats["disk_usage"].items():
            if usage["percent"] > thresholds["disk_percent"]:
                alerts.append(f"High disk usage on {device}: {usage['percent']:.1f}%")
        
        return alerts
    
    def send_alert(self, alerts):
        """Send email alert if configured"""
        email_config = self.config["email"]
        
        if not all([email_config["sender_email"], email_config["sender_password"], 
                   email_config["recipient_email"]]):
            self.logger.warning("Email configuration incomplete, cannot send alerts")
            return
        
        try:
            msg = MIMEMultipart()
            msg['From'] = email_config["sender_email"]
            msg['To'] = email_config["recipient_email"]
            msg['Subject'] = "System Monitor Alert"
            
            body = "System Alert:\n\n" + "\n".join(alerts)
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(email_config["smtp_server"], email_config["smtp_port"])
            server.starttls()
            server.login(email_config["sender_email"], email_config["sender_password"])
            server.send_message(msg)
            server.quit()
            
            self.logger.info("Alert email sent successfully")
        except Exception as e:
            self.logger.error(f"Failed to send alert email: {e}")
    
    def generate_report(self, stats):
        """Generate system performance report"""
        # Get the directory where this script is located
        script_dir = os.path.dirname(os.path.abspath(__file__))
        report_file = os.path.join(script_dir, self.config["monitoring"]["report_file"])
        
        with open(report_file, 'w') as f:
            f.write("System Performance Report\n")
            f.write("=" * 30 + "\n\n")
            f.write(f"Generated: {stats['timestamp']}\n\n")
            
            f.write(f"CPU Usage: {stats['cpu_percent']:.1f}%\n")
            f.write(f"Memory Usage: {stats['memory']['percent']:.1f}% "
                   f"({stats['memory']['used'] / (1024**3):.1f}GB / "
                   f"{stats['memory']['total'] / (1024**3):.1f}GB)\n")
            
            f.write("\nDisk Usage:\n")
            for device, usage in stats["disk_usage"].items():
                f.write(f"  {device}: {usage['percent']:.1f}% "
                       f"({usage['used'] / (1024**3):.1f}GB / "
                       f"{usage['total'] / (1024**3):.1f}GB)\n")
            
            f.write(f"\nRunning Processes: {stats['processes']}\n")
            f.write(f"System Boot Time: {stats['boot_time']}\n")
            
            #top processes by CPU and memory
            f.write("\nTop Processes by CPU:\n")
            processes = sorted(psutil.process_iter(['pid', 'name', 'cpu_percent']), 
                             key=lambda x: x.info['cpu_percent'] or 0, reverse=True)[:5]
            for proc in processes:
                f.write(f"  PID {proc.info['pid']}: {proc.info['name']} - "
                       f"{proc.info['cpu_percent'] or 0:.1f}%\n")
            
            f.write("\nTop Processes by Memory:\n")
            processes = sorted(psutil.process_iter(['pid', 'name', 'memory_percent']), 
                             key=lambda x: x.info['memory_percent'] or 0, reverse=True)[:5]
            for proc in processes:
                f.write(f"  PID {proc.info['pid']}: {proc.info['name']} - "
                       f"{proc.info['memory_percent'] or 0:.1f}%\n")
        
        self.logger.info(f"Report generated: {report_file}")
    
    def monitor(self):
        """Main monitoring loop"""
        self.logger.info("System monitoring started")
        print("System Monitor started. Press Ctrl+C to stop.")
        
        try:
            while True:
                #collect system stats
                stats = self.get_system_stats()
                
                #log current stats
                self.logger.info(f"CPU: {stats['cpu_percent']:.1f}%, "
                               f"Memory: {stats['memory']['percent']:.1f}%")
                
                #check thresholds and send alerts
                alerts = self.check_thresholds(stats)
                if alerts:
                    self.logger.warning(f"Alerts triggered: {alerts}")
                    #prevent spam by only sending one alert per hour for each type
                    current_hour = datetime.now().hour
                    if current_hour not in self.alerts_sent:
                        self.send_alert(alerts)
                        self.alerts_sent = {current_hour: True}
                    print(f"ALERTS: {', '.join(alerts)}")
                
                #generate report
                self.generate_report(stats)
                
                #display current status
                print(f"[{stats['timestamp']}] CPU: {stats['cpu_percent']:.1f}%, "
                      f"Memory: {stats['memory']['percent']:.1f}%, "
                      f"Alerts: {len(alerts)}")
                
                #wait for next monitoring cycle
                time.sleep(self.config["monitoring"]["interval"])
                
        except KeyboardInterrupt:
            self.logger.info("System monitoring stopped by user")
            print("\nSystem monitoring stopped.")
        except Exception as e:
            self.logger.error(f"Monitoring error: {e}")
            print(f"Error: {e}")

def main():
    """Main function to run the system monitor"""
    monitor = SystemMonitor()
    
    #print initial system info
    print("System Monitor")
    print("-" * 20)
    
    #show current system status
    stats = monitor.get_system_stats()
    print(f"CPU: {stats['cpu_percent']:.1f}%")
    print(f"Memory: {stats['memory']['percent']:.1f}%")
    print(f"Processes: {stats['processes']}")
    print("-" * 20)
    
    #start monitoring
    monitor.monitor()

if __name__ == "__main__":
    main()
