import socket
import select

HOST = '127.0.0.1'
PORT = 65432

servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor.bind((HOST, PORT))

servidor.listen(5)
servidor.setblocking(False)

print(f"Servidor de chat iniciado en {HOST}:{PORT}")

entradas = [servidor]
clientes = {}  # {socket: nombre_usuario}

while True:
	try:
		lectura, _, _ = select.select(entradas, [], [])

		for sock in lectura:
			if sock == servidor:
				conn, addr = servidor.accept()
				conn.setblocking(False)
				entradas.append(conn)
				clientes[conn] = None
				print(f"Nuevo cliente conectado: {addr}")
			else:
				try:
					data = sock.recv(1024)
					if not data:
						nombre = clientes[sock]
						print(f"Cliente {nombre or 'desconocido'} desconectado")
						entradas.remove(sock)
						del clientes[sock]
						sock.close()
						continue

					mensaje = data.decode()
					si_salir = mensaje.lower() == 'salir'
					if si_salir:
						nombre = clientes[sock]
						print(f"Cliente {nombre or 'desconocido'} desconectado")
						entradas.remove(sock)
						del clientes[sock]
						sock.close()
						continue

					if clientes[sock] is None:
						clientes[sock] = mensaje
						sock.send(f"Bienvenido {mensaje}".encode())
						print(f"Usuario {mensaje} registrado")
						nombre = mensaje
					else:
						nombre = clientes[sock]
						print(f"{nombre}: {mensaje}")

					for cliente in clientes:
						if cliente != sock:
							try:
								cliente.send(f"{nombre}: {mensaje}".encode())
							except Exception:
								pass
				except Exception:
					if sock in entradas:
						entradas.remove(sock)
					if sock in clientes:
						del clientes[sock]
					sock.close()
	except KeyboardInterrupt:
		print("\nServidor detenido")
		break

for sock in entradas:
	sock.close()
