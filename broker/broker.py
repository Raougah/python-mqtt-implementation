import socket
import threading


def handle_con(sock):
    sock.send("Hello server".encode())
    sock.close()


Sock_serv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
Sock_serv.bind(("127.0.0.1", 1883))


Sock_serv.listen()
while True:
    Sock_client, add_client = Sock_serv.accept()
    t = threading.Thread(target=handle_con, args=(Sock_client,), daemon=True)
    t.start()


Sock_serv.close()
