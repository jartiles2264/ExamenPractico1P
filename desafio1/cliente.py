from socket import AF_INET, SOCK_STREAM, socket
import threading

s = socket(AF_INET, SOCK_STREAM)
s.connect(("192.168.202.67", 65432))


def recibir():
    while True:
        try:
            data = s.recv(1024)
            if not data:
                break
            print(f"{data.decode()}")
        except OSError:
            break


hilo = threading.Thread(target=recibir, daemon=True)
hilo.start()

try:
    while True:
        msg = input("Mensaje: ")
        if msg == "salir":
            break
        s.send(msg.encode())
finally:
    s.close()