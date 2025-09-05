# System Monitor

A comprehensive Python-based system monitoring tool that tracks CPU, memory, disk usage, and running processes. It provides real-time monitoring with configurable alerts and automatic report generation.

## Features

- **Real-time Monitoring**: Continuous monitoring of system resources
- **Configurable Thresholds**: Customizable alert thresholds for CPU, memory, and disk usage
- **Email Alerts**: Automatic email notifications when thresholds are exceeded
- **Detailed Reports**: Generates comprehensive system performance reports (WIP)
- **Multi-drive Support**: Monitors all mounted disk drives
- **Logging**: Comprehensive logging of all monitoring activities
- **Anti-spam Protection**: Prevents alert email flooding with hourly rate limiting

## Requirements

- Python 3.6+
- Required Python packages:
  ```
  psutil
  ```

## Installation

1. Clone or download the system monitor files
2. Install required dependencies:
   ```bash
   pip install psutil
   ```
3. Run the system monitor:
   ```bash
   python system_monitor.py
   ```

## Configuration

The system monitor uses a JSON configuration file (`monitor_config.json`) that is automatically created with default values on first run. You can customize the following settings:

### Thresholds
```json
{
  "thresholds": {
    "cpu_percent": 80,        // CPU usage alert threshold (%)
    "memory_percent": 85,     // Memory usage alert threshold (%)
    "disk_percent": 90,       // Disk usage alert threshold (%)
    "network_threshold": 1000000  // Network threshold (bytes/sec)
  }
}
```

### Email Configuration
```json
{
  "email": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "your-email@gmail.com",
    "sender_password": "your-app-password",
    "recipient_email": "alert-recipient@gmail.com"
  }
}
```

**Note**: For Gmail, use an App Password instead of your regular password. Enable 2FA and generate an App Password in your Google Account settings.

### Monitoring Settings
```json
{
  "monitoring": {
    "interval": 60,                    // Monitoring interval in seconds
    "log_file": "system_monitor.log",  // Log file location
    "report_file": "system_report.txt" // Report file location
  }
}
```

## Usage

### Basic Usage
```bash
python system_monitor.py
```

The monitor will start and display:
- Initial system status
- Real-time monitoring updates
- Any alerts that are triggered

### Example Output
```
System Monitor v1.0
--------------------
CPU: 45.2%
Memory: 67.8%
Processes: 156
--------------------
System Monitor started. Press Ctrl+C to stop.
[2024-12-07T10:30:00] CPU: 45.2%, Memory: 67.8%, Alerts: 0
[2024-12-07T10:31:00] CPU: 82.1%, Memory: 89.3%, Alerts: 2
ALERTS: High CPU usage: 82.1%, High memory usage: 89.3%
```

### Stopping the Monitor
Press `Ctrl+C` to stop the monitoring process.

## Output Files

The system monitor generates several output files:

1. **system_monitor.log**: Detailed log of all monitoring activities
2. **system_report.txt**: Latest system performance report including:
   - CPU and memory usage
   - Disk usage for all drives
   - Running process count
   - Top 5 processes by CPU usage
   - Top 5 processes by memory usage
   - System boot time

3. **monitor_config.json**: Configuration file (created automatically)

## Email Alerts

When system thresholds are exceeded, the monitor can send email alerts. To enable this feature:

1. Configure email settings in `monitor_config.json`
2. For Gmail users:
   - Enable 2-Factor Authentication
   - Generate an App Password
   - Use the App Password in the configuration

The system includes anti-spam protection that limits alerts to one per hour for each alert type.

## Monitored Metrics

- **CPU Usage**: Current CPU utilization percentage
- **Memory Usage**: RAM usage percentage and absolute values
- **Disk Usage**: Usage percentage and absolute values for all mounted drives
- **Network Activity**: Network I/O counters
- **Process Count**: Total number of running processes
- **Top Processes**: Highest CPU and memory consuming processes

## Customization

You can customize the monitoring behavior by modifying the configuration file:

- Adjust threshold values to match your system's normal operating ranges
- Change monitoring intervals (shorter for more responsive monitoring)
- Modify email settings for your SMTP provider
- Customize file paths for logs and reports

### Log Files

Check the log file (`system_monitor.log`) for detailed information about:
- Monitoring activities
- Alert triggers
- Email sending status
- Any errors encountered

## Security Considerations

- Store email passwords securely
- Consider using environment variables for sensitive configuration
- Restrict access to configuration files containing credentials
- Review log files regularly for any suspicious activity
