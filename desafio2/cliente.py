from socket import AF_INET, SOCK_STREAM, socket
import threading

HOST = '192.168.202.67'
PORT = 65432

s = socket(AF_INET, SOCK_STREAM)
s.connect((HOST, PORT))

nombre = input("Ingresa tu nombre de usuario: ")
s.send(nombre.encode())

# Recibir bienvenida
bienvenida = s.recv(1024).decode()
print(bienvenida)

print("Chat iniciado. Escribe 'salir' para terminar.")


def recibir_mensajes():
	while True:
		try:
			data = s.recv(1024)
			if not data:
				break
			print(f"\n{data.decode()}")
			print("Tú: ", end="", flush=True)
		except OSError:
			break


hilo_recepcion = threading.Thread(target=recibir_mensajes, daemon=True)
hilo_recepcion.start()

try:
	while True:
		# Enviar mensajes
		msg = input("Tú: ")
		if msg.lower() == 'salir':
			break
		s.send(msg.encode())
except Exception:
	pass
finally:
	s.close()
	print("Desconectado del servidor.")