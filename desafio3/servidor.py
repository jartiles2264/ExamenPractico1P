from socket import *
import random

HOST = '192.168.202.67'
PORT = 65432

servidor = socket(AF_INET, SOCK_DGRAM)
servidor.bind((HOST, PORT))
print(f"Servidor UDP en {HOST}:{PORT}")

clientes = {} 
last_msg = {}  
while True:
    try:
        data, addr = servidor.recvfrom(1024)
        msg = data.decode()

        if random.random() < 0.2:
            print(f"[PÉRDIDA SIMULADA] Paquete de {addr} descartado")
            continue

        servidor.sendto(b"ACK", addr)

        if msg == "ACK":
            continue

        if addr not in clientes:
            clientes[addr] = msg
            print(f"Usuario '{msg}' registrado")
            continue

        if last_msg.get(addr) == msg:
            continue
        last_msg[addr] = msg

        nombre = clientes[addr]
        print(f"{nombre}: {msg}")

        for dest in list(clientes.keys()):
            if dest != addr:
                servidor.sendto(f"{nombre}: {msg}".encode(), dest)

    except KeyboardInterrupt:
        print("\nServidor detenido.")
        break

servidor.close()
