from socket import AF_INET, SOCK_STREAM, socket, timeout

HOST = '192.168.202.67'
PORT = 65432

cliente = socket(AF_INET, SOCK_STREAM)
cliente.connect((HOST, PORT))
cliente.settimeout(1)

try:
	mensaje = cliente.recv(1024).decode()
	print(mensaje, end="")
except timeout:
	print("Ingresa tu nombre de usuario: ", end="")
finally:
	cliente.settimeout(None)

usuario = input()
cliente.send(usuario.encode())

mensaje = cliente.recv(1024).decode()
print(mensaje)
print("Escribe /ayuda para ver los comandos disponibles.\n")

try:
	while True:
		cliente.settimeout(0.1)
		try:
			data = cliente.recv(1024)
			if data:
				mensaje = data.decode()
				if mensaje == "/salir":
					print("Desconectado por el servidor.")
					break
				print(f"\n{mensaje}")
		except timeout:
			pass

		texto = input("Tú: ").strip()
		if not texto:
			continue

		cliente.send(texto.encode())

		if texto.lower() == '/salir':
			break
except KeyboardInterrupt:
	pass
finally:
	cliente.close()
	print("Conexión cerrada.")