import socket

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect(("127.0.0.1", 1883))
s.send(b"SUBSCRIBE /bilal/ds/yacine")
msgServ = s.recv(1024)
print(msgServ.decode())
s.close()
