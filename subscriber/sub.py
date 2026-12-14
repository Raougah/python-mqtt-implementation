import argparse
import socket
import sys

parser = argparse.ArgumentParser(description="MQTT Subscriber")
parser.add_argument("-u", "--username", required=True, help="Broker username")
parser.add_argument("-P", "--password", required=True, help="Broker password")
parser.add_argument(
    "-a",
    "--address",
    default="127.0.0.1",
    help="Broker IP address or hostname (default: 127.0.0.1)",
)
parser.add_argument(
    "-p",
    "--port",
    type=int,
    default=1883,
    help="Broker port (default: 1883)",
)
parser.add_argument("topics", nargs="+", help="One or more topics to subscribe to")

args = parser.parse_args()

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((args.address, args.port))

s.send(f"CONNECT {args.username} {args.password}".encode("utf-8"))
response = s.recv(1024).decode()
print("Broker:", response)

if response != "CONACK":
    print("Wrong Username or Password")
    sys.exit(1)
for topic in args.topics:
    s.send(f"SUBSCRIBE {topic}".encode("utf-8"))
    print(f"Broker ({topic}):", s.recv(1024).decode())

print(f"Listening on {', '.join(args.topics)}")

try:
    while True:
        msg = s.recv(1024).decode("utf-8")
        if not msg:
            print("Disconnected from broker.")
            break
        print("Received:", msg)
except KeyboardInterrupt:
    print("\ndisconnecting")
    for topic in args.topics:
        s.send(f"UNSUBSCRIBE {topic}".encode("utf-8"))
        print(f"Broker ({topic}):", s.recv(1024).decode())
finally:
    s.send(b"DISCONNECT")

s.close()
