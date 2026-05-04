# Network Monitor

A lightweight network monitoring tool that discovers all devices on your local network and tracks their online/offline status.

## Hardware Specifications

- CPU: Intel Atom
- RAM: 2GB
- Storage: 300GB HDD
- OS: Debian Linux

## Features

- 🔍 Auto-discovery of network devices using ARP scanning
- 🟢 Real-time online/offline status tracking
- ✏️ Rename devices (names saved permanently)
- 📥 CSV export of device list
- 🎨 Clean web dashboard
- 🚀 Auto-start on boot (systemd)

## Project Structure
network-monitor/
├── network_monitor_flask.py # Main application
├── requirements.txt # Python dependencies
├── network-monitor.service # Systemd auto-start file
├── .gitignore # Git ignore rules
├── device_names.json # Saved device names (auto-created)
└── README.md # Documentation

text

## Installation

```bash
# Clone the repository
git clone https://github.com/Mikey-Ncreator/network-monitor.git
cd network-monitor

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install arp-scan
sudo apt install arp-scan -y

# Run the application
python network_monitor_flask.py
Access
Open your browser to: http://YOUR_SERVER_IP:5001

Auto-start on Boot
bash
sudo cp network-monitor.service /etc/systemd/system/
sudo systemctl enable network-monitor
sudo systemctl start network-monitor
sudo systemctl status network-monitor
API Endpoints
Endpoint	Method	Description
/	GET	Web dashboard
/api/devices	GET	List all devices (JSON)
/api/scan	POST	Trigger network scan
/api/device/rename	POST	Rename a device
/api/export/csv	GET	Export devices as CSV
Technologies Used
Python - Backend logic

Flask - Web framework

JavaScript/HTML/CSS - Frontend dashboard

arp-scan - Network device discovery

systemd - Auto-start on boot

License
MIT

Author
Mikey-Ncreator
