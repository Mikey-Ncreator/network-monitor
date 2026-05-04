#!/usr/bin/env python3
from flask import Flask, jsonify, render_template_string, request, Response
import subprocess
import json
import re
from datetime import datetime
import threading
import os

app = Flask(__name__)
devices = {}
last_scan_time = None
device_names = {}
NAMES_FILE = "/home/nihad/enterprise_monitor/device_names.json"

def load_names():
    global device_names
    try:
        with open(NAMES_FILE, 'r') as f:
            device_names = json.load(f)
    except:
        device_names = {}

def save_names():
    with open(NAMES_FILE, 'w') as f:
        json.dump(device_names, f)

load_names()

def get_vendor(mac):
    vendors = {'8CC7C3': 'Router', '001DC2': 'Computer', '909497': 'Huawei', 'B827EB': 'Raspberry Pi', '0022BD': 'Apple'}
    return vendors.get(mac.replace(':', '').upper()[:6], 'Unknown')

def scan_network():
    global last_scan_time
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Scanning...")
    try:
        result = subprocess.run(['sudo', 'arp-scan', '--localnet'], capture_output=True, text=True, timeout=30)
        now = datetime.now()
        last_scan_time = now
        now_str = now.isoformat()
        seen = set()
        
        for line in result.stdout.split('\n'):
            if '\t' in line and ':' in line:
                parts = line.split('\t')
                if len(parts) >= 2:
                    ip = parts[0].strip()
                    mac = parts[1].strip().upper()
                    if re.match(r'^([0-9A-F]{2}[:-]){5}([0-9A-F]{2})$', mac):
                        seen.add(mac)
                        if mac not in devices:
                            name = device_names.get(mac, ip)
                            devices[mac] = {'mac': mac, 'ip': ip, 'name': name, 'vendor': get_vendor(mac), 'first_seen': now_str, 'last_seen': now_str, 'status': 'online'}
                        else:
                            devices[mac]['last_seen'] = now_str
                            devices[mac]['status'] = 'online'
                            if mac in device_names:
                                devices[mac]['name'] = device_names[mac]
        
        for mac in devices:
            if mac not in seen:
                devices[mac]['status'] = 'offline'
        print(f"Found {len(seen)} online, {len(devices)} total")
    except Exception as e:
        print(f"Error: {e}")

TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Network Monitor</title>
    <style>
        body{font-family:Arial;margin:20px;background:linear-gradient(135deg,#667eea 0%,#764ba2 100%)}
        .container{max-width:1200px;margin:0 auto;background:white;border-radius:15px;padding:25px}
        button{background:#667eea;color:white;border:none;padding:10px20px;margin:5px;cursor:pointer;border-radius:5px}
        table{width:100%;border-collapse:collapse;margin-top:20px}
        th,td{padding:10px;text-align:left;border-bottom:1px solid #ddd}
        th{background:#667eea;color:white}
        .online{color:green}
        .offline{color:red}
        .stats{display:grid;grid-template-columns:repeat(2,1fr);gap:15px;margin:20px0}
        .stat-card{background:#f8f9fa;padding:15px;border-radius:8px;text-align:center}
        .stat-number{font-size:2em;font-weight:bold;color:#667eea}
        .device-name{cursor:pointer;color:#667eea;font-weight:bold}
        .rename-btn{background:#28a745;padding:4px12px;font-size:12px}
        .modal{display:none;position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.5);justify-content:center;align-items:center}
        .modal-content{background:white;padding:20px;border-radius:10px;width:350px}
        .modal-content input{width:100%;padding:10px;margin:10px0}
    </style>
</head>
<body>
<div class=container>
<h1>Network Monitor - Rename Devices</h1>
<button onclick="scan()">Scan Network</button>
<button onclick="refresh()">Refresh</button>
<button onclick="exportCSV()">Export CSV</button>
<div class=stats><div class=stat-card><div class=stat-number id=total>0</div><div>Total</div></div><div class=stat-card><div class=stat-number id=online>0</div><div>Online</div></div></div>
<div id=status></div>
<table id=devices><thead><tr><th>Name</th><th>IP</th><th>MAC</th><th>Vendor</th><th>Status</th><th>Last Seen</th><th>Action</th></tr></thead><tbody id=list></tbody></table>
</div>
<div id=modal class=modal><div class=modal-content><h3>Rename Device</h3><p id=modalIp></p><input type=text id=newName placeholder="New name"><input type=hidden id=modalMac><button onclick="save()">Save</button><button onclick="closeModal()">Cancel</button></div></div>
<script>
async function refresh(){const r=await fetch('/api/devices');const d=await r.json();const tbody=document.getElementById('list');tbody.innerHTML='';let online=0;d.forEach(device=>{const isOnline=device.status==='online';if(isOnline)online++;tbody.innerHTML+=`<tr><td class="device-name" onclick="openRename('${device.mac}','${device.ip}','${device.name}')">📝 ${device.name}</td><td>${device.ip}</td><td>${device.mac}</td><td>${device.vendor}</td><td class="${isOnline?'online':'offline'}">${isOnline?'Online':'Offline'}</td><td>${new Date(device.last_seen).toLocaleString()}</td><td><button class="rename-btn" onclick="openRename('${device.mac}','${device.ip}','${device.name}')">Rename</button></td></tr>`});document.getElementById('total').innerText=d.length;document.getElementById('online').innerText=online}
async function scan(){document.getElementById('status').innerHTML='Scanning (30 sec)...';await fetch('/api/scan',{method:'POST'});setTimeout(()=>{refresh();document.getElementById('status').innerHTML='Done!';setTimeout(()=>document.getElementById('status').innerHTML='',3000)},35000)}
function exportCSV(){window.location.href='/api/export/csv'}
function openRename(mac,ip,name){document.getElementById('modalMac').value=mac;document.getElementById('modalIp').innerHTML=ip;document.getElementById('newName').value=name;document.getElementById('modal').style.display='flex'}
async function save(){const mac=document.getElementById('modalMac').value;const name=document.getElementById('newName').value;await fetch('/api/device/rename',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mac,name})});closeModal();refresh()}
function closeModal(){document.getElementById('modal').style.display='none'}
refresh();setInterval(refresh,30000)
</script>
</body></html>
'''

@app.route('/')
def index():
    return render_template_string(TEMPLATE)

@app.route('/api/devices')
def get_devices():
    return jsonify(list(devices.values()))

@app.route('/api/scan', methods=['POST'])
def scan():
    threading.Thread(target=scan_network, daemon=True).start()
    return jsonify({'status': 'ok'})

@app.route('/api/device/rename', methods=['POST'])
def rename_device():
    data = request.get_json()
    mac = data.get('mac')
    name = data.get('name')
    if mac and name:
        device_names[mac] = name
        save_names()
        if mac in devices:
            devices[mac]['name'] = name
        return jsonify({'success': True})
    return jsonify({'success': False}), 400

@app.route('/api/export/csv')
def export_csv():
    import csv, io
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Name', 'IP', 'MAC', 'Vendor', 'Status', 'Last Seen'])
    for d in devices.values():
        writer.writerow([d.get('name', d['ip']), d['ip'], d['mac'], d.get('vendor'), d['status'], d['last_seen']])
    return Response(output.getvalue(), mimetype='text/csv', headers={'Content-Disposition': 'attachment; filename=devices.csv'})

if __name__ == '__main__':
    print("Network Monitor on http://0.0.0.0:5001")
    print("Click any device name to rename it!")
    threading.Thread(target=scan_network, daemon=True).start()
    app.run(host='0.0.0.0', port=5001, debug=False)
