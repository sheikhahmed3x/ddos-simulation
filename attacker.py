import requests
import threading
import time

TARGET = "http://127.0.0.1:5000/"

def send_burst(count, delay):
    """Sends a specific number of requests."""
    print(f"--> Sending {count} requests...", end="")
    success = 0
    
    def worker():
        nonlocal success
        try:
            r = requests.get(TARGET, timeout=0.5)
            if r.status_code == 200: success += 1
        except:
            pass

    threads = []
    for _ in range(count):
        t = threading.Thread(target=worker)
        threads.append(t)
        t.start()
        time.sleep(delay) 
    
    for t in threads:
        t.join()
    
    print(f" Done. (Sent: {success})")

def main():
    print("=== DDoS TRAFFIC PATTERN SIMULATOR ===")
    print("1. Simulate Normal Traffic (Low Volume)")
    print("2. Simulate Heavy Load (Medium Volume)")
    print("3. LAUNCH FLOOD PATTERN (High Volume)")
    print("4. Exit")
    
    while True:
        choice = input("\nSelect Pattern (1-4): ")
        
        if choice == '1':
            send_burst(5, 0.2) 
        elif choice == '2':
            send_burst(50, 0.05) 
        elif choice == '3':
            print("!!! FLOODING NETWORK !!!")
            # Continuous flood until stopped
            for _ in range(5): 
                send_burst(100, 0.001)
        elif choice == '4':
            break

if __name__ == "__main__":
    main()
