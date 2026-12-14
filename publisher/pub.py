import argparse
import json
import socket
import sys
import time
import urllib.error
import urllib.request

API_URL = "https://www.cheapshark.com/api/1.0/deals?pageSize=10"
MAX_PACKET_BYTES = 1024

parser = argparse.ArgumentParser(description="MQTT Publisher")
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
parser.add_argument(
    "--api",
    action="store_true",
    help="Publishes games under 5$,5-15$ range, and more then 15$",
)
parser.add_argument(
    "topic",
    nargs="?",
    help="Topic to publish to",
)

args = parser.parse_args()

if not args.api and not args.topic:
    parser.error("the following arguments are required: topic (unless --api is used)")

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
s.connect((args.address, args.port))

s.send(f"CONNECT {args.username} {args.password}".encode("utf-8"))
response = s.recv(1024).decode()
print("Broker:", response)

if response != "CONACK":
    print("failure to connect")
    s.close()
    sys.exit(1)

try:
    if args.api:
        print("Polling CheapShark API every 60s (Ctrl+C to stop)...")

        while True:
            try:
                req = urllib.request.Request(
                    API_URL,
                    headers={"User-Agent": "MQTT-CheapShark-Publisher/1.0"},
                )
                with urllib.request.urlopen(req, timeout=10) as resp:
                    deals = json.loads(resp.read().decode("utf-8"))
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as err:
                print(f"API fetch failed: {err}. Retrying in 60s...")
                time.sleep(60)
                continue

            for deal in deals:
                title = deal.get("title", "Unknown").replace("\n", " ").strip()
                try:
                    sale_price = float(deal["salePrice"])
                    normal_price = float(deal["normalPrice"])
                except (KeyError, ValueError, TypeError):
                    continue

                if sale_price < 5.0:
                    topic = "deals/under-5"
                elif sale_price <= 15.0:
                    topic = "deals/5-to-15"
                else:
                    topic = "deals/over-15"

                prefix = f"PUBLISH {topic} "
                suffix = f" | ${sale_price:.2f}, was ${normal_price:.2f}"
                overhead = len((prefix + suffix).encode("utf-8"))
                max_title_bytes = MAX_PACKET_BYTES - overhead

                encoded_title = title.encode("utf-8")
                if len(encoded_title) > max_title_bytes:
                    trimmed = encoded_title[: max(0, max_title_bytes - 3)].decode(
                        "utf-8", errors="ignore"
                    )
                    title = f"{trimmed}..."

                cmd_bytes = f"{prefix}{title}{suffix}".encode("utf-8")
                s.sendall(cmd_bytes)
                ack = s.recv(1024).decode("utf-8")
                print(f"[{topic}] {title} -> Broker: {ack}")
                time.sleep(0.05)

            time.sleep(60)
    else:
        print(f"Publishing to {args.topic}")
        while True:
            payload = input("Message to publish ('quit' to exit): ")
            if payload.lower() == "quit":
                break
            if not payload.strip():
                continue

            cmd_bytes = f"PUBLISH {args.topic} {payload}".encode("utf-8")
            if len(cmd_bytes) > MAX_PACKET_BYTES:
                print(
                    f"Message too long ({len(cmd_bytes)} bytes; max is {MAX_PACKET_BYTES})."
                )
                continue

            s.sendall(cmd_bytes)
            ack = s.recv(1024).decode("utf-8")
            print("Broker:", ack)
except KeyboardInterrupt:
    print("\nDisconnecting")
finally:
    s.send(b"DISCONNECT")

s.close()
