import socket
import sys

if len(sys.argv) != 4:
    print("To use: python pub.py username password topic")
    sys.exit(1)

username = sys.argv[1]
password = sys.argv[2]
topic = sys.argv[3]

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect(("127.0.0.1", 1883))

s.send(f"CONNECT {username} {password}".encode("utf-8"))
response = s.recv(1024).decode()
print("Broker:", response)

if response == "CONACK":
    print(f"Publishing to {topic}...")
    try:
        while True:
            payload = input("Message to publish (or 'quit' to exit): ")
            if payload.lower() == "quit":
                break
            if not payload.strip():
                continue

            cmd = f"PUBLISH {topic} {payload}"
            s.send(cmd.encode("utf-8"))
            ack = s.recv(1024).decode()
            print("Broker:", ack)
    except KeyboardInterrupt:
        print("\nDisconnecting...")
    finally:
        s.send(b"DISCONNECT")

s.close()
