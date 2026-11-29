import socket
import threading

subs = {}
subsLock = threading.Lock()

users = {}
with open("users.txt", "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        key, value = line.split(":", 1)
        users[key] = value


def handle_sub(sock, args):
    with subsLock:
        subs.setdefault(args[0], set()).add(sock)
    sock.send(b"SUBACK")
    print(subs)


def handle_unsub(sock, args):
    with subsLock:
        if args[0] in subs:
            subs[args[0]].discard(sock)
    sock.send(b"UNSUBACK")
    print(subs)


def handle_con(sock, args):
    if len(args) != 2:
        sock.send(b"ERROR CONNECT")
        return False
    if users[args[0]] != args[1]:
        sock.send(b"ERROR WRONG PASSWORD")
        return False
    sock.send(b"CONACK")
    return True


def handle_pub(sock, args):
    pass


def handle_sock(sock):
    msgServ = sock.recv(1024)
    msgServ = msgServ.decode()
    command = msgServ.split()
    if command[0] != "CONNECT":
        sock.send(b"You need to connect first before publishing or subscribing")
        sock.close()
        return
    else:
        isConnected = handle_con(sock, command[1:])
        if not isConnected:
            sock.close()
            return
    while True:
        msgServ = sock.recv(1024)
        msgServ = msgServ.decode()
        command = msgServ.split()
        if len(command) == 0:
            continue
        match command[0]:
            case "PUBLISH":
                handle_pub(sock, command[1:])
            case "SUBSCRIBE":
                handle_sub(sock, command[1:])
            case "UNSUBSCRIBE":
                handle_unsub(sock, command[1:])
            case "DISCONNECT":
                break
            case _:
                sock.send(b"ERROR")
    sock.close()
    return


Sock_serv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
Sock_serv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
Sock_serv.bind(("127.0.0.1", 1883))


Sock_serv.listen()
print("Broker started")
while True:
    Sock_client, add_client = Sock_serv.accept()
    t = threading.Thread(target=handle_sock, args=(Sock_client,), daemon=True)
    t.start()


Sock_serv.close()
