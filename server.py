import socket
import platform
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

    print(f"Servidor escuchando en {HOST}:{PORT}")

    while True:
        conn, addr = server.accept()

        with conn:
            print(f"Cliente conectado: {addr}")
            conn.sendall(b"Bienvenido al servidor\r\n> ")

            with conn.makefile("rb") as stream:
                for line in stream:
                    command = line.decode(errors="replace").strip()

                    if command == "exit":
                        conn.sendall(b"Hasta luego\r\n")
                        break

                    response = process_command(command)
                    conn.sendall(f"{response}\r\n> ".encode())
