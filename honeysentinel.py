import socket, threading, datetime, json

LOG_FILE = "attacks.json"

def log_event(event):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")

def handle_client(conn, addr, service="ssh"):
    ip, port = addr
    event = {
        "time": datetime.datetime.utcnow().isoformat(),
        "ip": ip,
        "port": port,
        "service": service,
        "data": []
    }
    try:
        # Kirim banner palsu
        if service == "ssh":
            conn.sendall(b"SSH-2.0-OpenSSH_8.2p1 Ubuntu-4ubuntu0.7\r\n")
        elif service == "http":
            conn.sendall(b"HTTP/1.1 200 OK\r\nServer: Apache\r\n\r\n")

        # Terima data attacker
        while True:
            data = conn.recv(1024)
            if not data: break
            event["data"].append(data.decode(errors="ignore"))
    except Exception as e:
        event["error"] = str(e)
    finally:
        conn.close()
        log_event(event)
        print(f"⚠ Attack captured from {ip}:{port} ({service})")

def honeypot(port=2222, service="ssh"):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("0.0.0.0", port))
    s.listen(5)
    print(f"🐝 Honeypot {service.upper()} running on port {port}...")
    while True:
        conn, addr = s.accept()
        threading.Thread(target=handle_client, args=(conn, addr, service)).start()

if __name__ == "__main__":
    # Jalankan SSH honeypot di port 2222
    threading.Thread(target=honeypot, args=(2222,"ssh")).start()
    # Jalankan HTTP honeypot di port 8080
    threading.Thread(target=honeypot, args=(8080,"http")).start()
