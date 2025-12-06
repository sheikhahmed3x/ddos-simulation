import time
import threading
from collections import defaultdict, deque
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# --- CONFIGURATION ---
RATE_LIMIT = 50       # Threshold to trigger alert
TIME_WINDOW = 5       # Window in seconds
BLOCK_DURATION = 10   # Duration to keep the alert active

# --- STORAGE ---
ip_request_history = defaultdict(list)
blocked_ips = {}      
traffic_stats = deque(maxlen=30) 

# Global counters
current_rps = 0
lock = threading.Lock()

def background_monitor():
    """ Recording RPS for the graph """
    global current_rps
    while True:
        time.sleep(1)
        with lock:
            traffic_stats.append({
                "time": time.strftime("%H:%M:%S"),
                "rps": current_rps
            })
            current_rps = 0

monitor_thread = threading.Thread(target=background_monitor, daemon=True)
monitor_thread.start()

@app.before_request
def security_check():
    global current_rps
    
    # Ignore dashboard polling
    if request.path.startswith('/static') or request.path.startswith('/api') or request.path == '/dashboard':
        return

    client_ip = request.remote_addr
    current_time = time.time()
    
    # Count the request
    with lock:
        current_rps += 1

    # 1. Check if already flagged
    if client_ip in blocked_ips:
        if current_time < blocked_ips[client_ip]:
            # DETECT BUT DO NOT BLOCK (IDS Mode)
            pass 
        else:
            del blocked_ips[client_ip] # Alert expired

    # 2. Rate Limiting Logic
    ip_request_history[client_ip] = [t for t in ip_request_history[client_ip] if current_time - t < TIME_WINDOW]
    ip_request_history[client_ip].append(current_time)

    # Check Threshold
    if len(ip_request_history[client_ip]) > RATE_LIMIT:
        blocked_ips[client_ip] = current_time + BLOCK_DURATION
        print(f"!!! ALERT: Heavy Traffic Pattern from {client_ip} !!!")

@app.route('/')
def home():
    return "<h1>Server Status: ONLINE</h1><p>Traffic is being monitored.</p>"

@app.route('/dashboard')
def dashboard_view():
    return render_template('dashboard.html')

@app.route('/api/stats')
def get_stats():
    return jsonify({
        "history": list(traffic_stats),
        "blocked_count": len(blocked_ips),
        "total_blocked_ips": list(blocked_ips.keys()),
        "status": "UNDER ATTACK" if len(blocked_ips) > 0 else "NORMAL"
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, threaded=True)
