import socket
import sys

if len(sys.argv) < 4:
    print("To use: python sub.py username password topic1 topic2...")
    sys.exit(1)

username = sys.argv[1]
password = sys.argv[2]
topics = sys.argv[3:]

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect(("127.0.0.1", 1883))

s.send(f"CONNECT {username} {password}".encode("utf-8"))
response = s.recv(1024).decode()
print("Broker:", response)

if response == "CONACK":
    for topic in topics:
        s.send(f"SUBSCRIBE {topic}".encode("utf-8"))
        print(f"Broker ({topic}):", s.recv(1024).decode())

    print(f"Listening on {', '.join(topics)}")

    try:
        while True:
            msg = s.recv(1024).decode("utf-8")
            if not msg:
                print("Disconnected from broker.")
                break
            print("Received:", msg)
    except KeyboardInterrupt:
        print("\nUnsubscribing and disconnecting...")
        for topic in topics:
            s.send(f"UNSUBSCRIBE {topic}".encode("utf-8"))
            print(f"Broker ({topic}):", s.recv(1024).decode())
    finally:
        s.send(b"DISCONNECT")

s.close()
