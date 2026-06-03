from socket import AF_INET, SOCK_STREAM, socket
import select

HOST = '127.0.0.1'
PORT = 65432

servidor = socket(AF_INET, SOCK_STREAM)
servidor.bind((HOST, PORT))
servidor.listen(5)
servidor.setblocking(False)

print(f"Servidor de chat iniciado en {HOST}:{PORT}")

entradas = [servidor]
clientes = {}
usuarios = {}

# desconexión de cliente
def sacar_cliente(cliente):
	nombre = clientes.get(cliente, "desconocido")
	print(f"Cliente {nombre or 'desconocido'} desconectado")
	if cliente in entradas:
		entradas.remove(cliente)
	if cliente in clientes:
		del clientes[cliente]
	if nombre and nombre in usuarios:
		del usuarios[nombre]
	cliente.close()

# comandos
def revisar(texto, cliente, nombre):
	partes = texto.split(" ", 2)
	comando = partes[0].lower()

	if comando == '/ayuda':
		mensaje = (
			"Comandos disponibles:\n"
			"/usuarios              -> lista usuarios conectados\n"
			"/privado <usuario> <mensaje>  -> mensaje privado\n"
			"/salir                 -> desconectarse\n"
		)
		cliente.send(mensaje.encode())
		return

	if comando == '/usuarios':
		lista = [n for n in clientes.values() if n is not None]
		cliente.send(("Usuarios conectados: " + ", ".join(lista)).encode())
		return

	if comando == '/privado':
		if len(partes) < 3:
			cliente.send("Uso: /privado <usuario> <mensaje>".encode())
			return

		destinatario = partes[1]
		mensaje = partes[2]

		if destinatario not in usuarios:
			cliente.send(f"Usuario '{destinatario}' no encontrado.".encode())
		elif destinatario == nombre:
			cliente.send("No puedes enviarte un mensaje privado a ti mismo.".encode())
		else:
			destino = usuarios[destinatario]
			destino.send(f"[Privado de {nombre}]: {mensaje}".encode())
			cliente.send(f"[Privado a {destinatario}]: {mensaje}".encode())
			print(f"[Privado] {nombre} -> {destinatario}: {mensaje}")
		return

	if comando == '/salir':
		sacar_cliente(cliente)
		return

	cliente.send(f"Comando desconocido: '{comando}'. Escribe /ayuda.".encode())


while True:
	try:
		lectura, _, _ = select.select(entradas, [], [])

		for sock in lectura:
			if sock == servidor:
				cliente, direccion = servidor.accept()
				cliente.setblocking(False)
				entradas.append(cliente)
				clientes[cliente] = None
				cliente.send("Ingresa tu nombre de usuario: ".encode())
				print(f"Nuevo cliente conectado: {direccion}")
			else:
				try:
					data = sock.recv(1024)
					if not data:
						sacar_cliente(sock)
						continue

					mensaje = data.decode().strip()

					if not mensaje:
						continue

					if clientes[sock] is None:
						if mensaje in usuarios:
							sock.send("Nombre ya en uso. Intenta con otro.".encode())
						else:
							clientes[sock] = mensaje
							usuarios[mensaje] = sock
							sock.send(f"Bienvenido {mensaje}".encode())
							print(f"Usuario {mensaje} registrado")
						continue

					nombre = clientes[sock]

					if mensaje.lower() == 'salir':
						sacar_cliente(sock)
						continue

					if mensaje.startswith('/'):
						revisar(mensaje, sock, nombre)
						continue

					print(f"{nombre}: {mensaje}")

					for cliente, usuario in clientes.items():
						if cliente != sock and usuario is not None:
							try:
								cliente.send(f"{nombre}: {mensaje}".encode())
							except Exception:
								pass
				except Exception:
					sacar_cliente(sock)
	except KeyboardInterrupt:
		print("\nServidor detenido")
		break

for sock in entradas:
	sock.close()