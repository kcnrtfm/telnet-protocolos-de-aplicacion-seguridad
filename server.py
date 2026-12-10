import socket
import platform
import pam
from datetime import datetime

HOST = "0.0.0.0"
PORT = 2323

def process_command(command):
    match command:
        case "help":
            return "Comandos disponibles: help, info, hostname, uptime, date, exit"

        case "info":
            return f"Sistema: {platform.system()} {platform.release()}"

        case "hostname":
            return platform.node()

        case "uptime":
            with open("/proc/uptime") as file:
                seconds = int(float(file.read().split()[0]))
            return f"Tiempo activo: {seconds} segundos"

        case "date":
            return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        case _:
            return "Comando desconocido"


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()

    print(f"[INFO] Servidor escuchando en {HOST}:{PORT}")

    while True:
        conn, addr = server.accept()

        with conn, conn.makefile("rb") as stream:
            print(f"[CONEXION] Cliente conectado: {addr}")

            conn.sendall(b"Login: ")
            username = stream.readline().decode().strip()

            conn.sendall(b"Password: ")
            password = stream.readline().decode().strip()

            authenticator = pam.pam()

            if not authenticator.authenticate(username, password):
                print(f"[AUTH] Autenticacion fallida: {username}")
                conn.sendall(b"Acceso denegado\r\n")
                continue

            print(f"[AUTH] Autenticacion exitosa: {username}")
            conn.sendall(b"Bienvenido al servidor\r\n> ")

            for line in stream:
                command = line.decode(errors="replace").strip()

                print(f"[RECEPCION] {addr}: {line!r}")
                print(f"[COMANDO] {command}")

                if command == "exit":
                    conn.sendall(b"Hasta luego\r\n")
                    break

                response = process_command(command)

                print(f"[RESPUESTA] {response}")
                conn.sendall(f"{response}\r\n> ".encode())

        print(f"[DESCONEXION] Cliente desconectado: {addr}")
