from socket import *
import threading

server_addr = ("192.168.202.67", 65432)
s = socket(AF_INET, SOCK_DGRAM)
s.connect(server_addr)
s.settimeout(0.2)

ack_event = threading.Event()
activo = True


def recibir():
    global activo
    while activo:
        try:
            data = s.recv(1024)
            if not data:
                continue
            if data == b"ACK":
                ack_event.set()
            else:
                print(f"\n{data.decode()}")
                s.send(b"ACK")
        except timeout:
            continue
        except OSError:
            break

def enviar(msg):
    for intento in range(3):
        ack_event.clear()
        s.send(msg.encode())
        if ack_event.wait(2.0):
            return True
        else:
            print(f"Intento {intento+1} falló, retransmitiendo...")
    print("No se pudo enviar el mensaje.")
    return False

nombre = input("Ingresa tu nombre de usuario: ")
hilo = threading.Thread(target=recibir, daemon=True)
hilo.start()
enviar(nombre)
print("Chat iniciado. Escribe 'salir' para terminar.")

while True:
    msg = input("Tú: ")
    if msg.lower() == "salir":
        break
    enviar(msg)

activo = False
s.close()