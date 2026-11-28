import socket
import threading

subs = {}
lock = threading.Lock()


def handle_sub(sock, args):
    with lock:
        subs.setdefault(args[0], set()).add(sock)
    sock.send(b"SUBACK")
    print(subs)
    return


def handle_pub(sock, args):
    pass


def handle_con(sock):
    msgServ = sock.recv(1024)
    msgServ = msgServ.decode()
    command = msgServ.split()
    match command[0]:
        case "PUBLISH":
            handle_pub(sock, command[1:])
        case "SUBSCRIBE":
            handle_sub(sock, command[1:])
        case _:
            sock.send(b"ERROR")
    return


Sock_serv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
Sock_serv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
Sock_serv.bind(("127.0.0.1", 1883))


Sock_serv.listen()
print("Broker started")
while True:
    Sock_client, add_client = Sock_serv.accept()
    t = threading.Thread(target=handle_con, args=(Sock_client,), daemon=True)
    t.start()


Sock_serv.close()
