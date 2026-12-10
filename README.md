# Telnet y protocolos de apliación

A partir de la decisión de Windows de dejar de incluir Telnet, en este encuentro se repasará la historia y el rol de este protocolo en la administración de sistemas y redes. Se demostrará el funcionamiento de los protocolos de capa de aplicación interactuando directamente a través de Telnet, mediante la implementación de un servidor HTTP en Python y un cliente simple, junto con su uso práctico para tareas de debugging y prueba de puertos. Además, se analizará el tráfico en texto plano con Wireshark y tcpdump para evidenciar sus riesgos, se abordará la implementación de cifrado en las conexiones mediante SSH y TLS, y se comentará la noticia reciente sobre la inteligencia artificial y RSA.

Video completo: https://www.youtube.com/watch?v=X4C8bn1krPw



## Telnet

Telnet es un protocolo de comunicación de capa de aplicación desarrollado en 1969, en el contexto de ARPANET, con el propósito de permitir el acceso interactivo a sistemas informáticos remotos a través de una red.

Utiliza TCP como protocolo de transporte y, convencionalmente, el puerto 23. Su funcionamiento se basa en una arquitectura cliente-servidor que permite establecer sesiones interactivas entre dos sistemas.

Durante décadas fue una herramienta fundamental para la administración remota de sistemas y dispositivos de red. Sin embargo, debido a que transmite la información sin cifrar, incluyendo credenciales de acceso, fue progresivamente reemplazado por SSH.

Actualmente, el cliente Telnet continúa siendo utilizado como herramienta de diagnóstico, prueba de conectividad e interacción directa con servicios que utilizan protocolos de aplicación basados en texto.

### **Funcionamiento de Telnet**

Telnet funciona bajo una arquitectura cliente-servidor. El cliente establece una conexión TCP con el servidor remoto, convencionalmente a través del puerto 23, y mantiene abierto un canal de comunicación bidireccional durante toda la sesión.

```
+----------------+                  +----------------+
| Cliente Telnet |                  | Servidor Telnet|
|                |                  |                |
| Terminal local |<--- TCP/IP ----->| Terminal remota|
+----------------+                  +----------------+
```

Para establecer una conexión se utiliza el comando `telnet`, indicando la dirección del servidor y, opcionalmente, el puerto.

```
telnet 192.168.1.100 23
```

Una vez establecida la conexión, ambos extremos pueden negociar determinadas características de la sesión, como el tipo de terminal, el eco de caracteres y el modo de transmisión.

Para garantizar la compatibilidad entre diferentes sistemas, Telnet define una representación estándar denominada NVT (Network Virtual Terminal). Cada extremo adapta los caracteres y las señales de control de su terminal a esta representación común.

Durante la sesión, el cliente transmite secuencias de caracteres al servidor. Estas secuencias adquieren un significado semántico según las reglas de la aplicación receptora, que las interpreta como instrucciones y realiza las operaciones correspondientes.

Por ejemplo, cuando el usuario introduce la cadena de caracteres `hostname`, el intérprete de comandos del sistema remoto reconoce esa cadena como una instrucción para obtener el nombre del equipo. El resultado de dicha operación se transmite nuevamente al cliente como una secuencia de caracteres.

```
Cliente                          Servidor
   |                                 |
   |---------- Conexión TCP -------->|
   |<----- Negociación Telnet ------>|
   |<---------- login: --------------|
   |----------- usuario ------------>|
   |<---------- Password: -----------|
   |----------- contraseña --------->|
   |<---------- $ -------------------|
   |----------- hostname ----------->| Interpreta y ejecuta
   |                                 | la instrucción
   |<---------- server01 ------------|
```

Telnet no conoce el significado de los datos que transporta. La interpretación semántica de las cadenas de caracteres y la ejecución de las operaciones correspondientes son responsabilidad de la aplicación receptora.

Una característica fundamental del protocolo es que toda esta comunicación se realiza sin cifrado, incluyendo las credenciales, los comandos y sus respectivas respuestas.



### **Implementación de un servidor de comandos en Python**

Para comprender cómo una aplicación recibe e interpreta cadenas de caracteres a través de una conexión de red, se puede implementar un servidor sencillo en Python utilizando la biblioteca estándar `socket`.

El servidor escucha conexiones TCP en el puerto 2323, recibe cadenas de caracteres y las compara con un conjunto de comandos previamente definidos. Cada comando tiene asociado un significado y una operación específica.

```
+----------------+                    +-------------------+
| Cliente Telnet |                    | Servidor Python   |
|                |                    |                   |
|                |---- hostname ----->| Recibe la cadena  |
|                |                    | Interpreta        |
|                |                    | Ejecuta operación |
|                |<----- server01 ----| Devuelve resultado|
+----------------+                    +-------------------+
```

El servidor implementa los siguientes comandos:

| Comando    | Descripción                                  |
| ---------- | -------------------------------------------- |
| `help`     | Muestra los comandos disponibles.            |
| `info`     | Devuelve información del sistema operativo.  |
| `hostname` | Devuelve el nombre del equipo.               |
| `uptime`   | Devuelve el tiempo de actividad del sistema. |
| `date`     | Devuelve la fecha y hora del servidor.       |
| `exit`     | Finaliza la conexión.                        |

#### **Código del servidor**

Archivo `server.py`:

```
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

    print(f"[INFO] Servidor escuchando en {HOST}:{PORT}")

    while True:
        conn, addr = server.accept()

        with conn:
            print(f"[CONEXION] Cliente conectado: {addr}")
            conn.sendall(b"Bienvenido al servidor\r\n> ")

            with conn.makefile("rb") as stream:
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
```

#### **Ejecución del servidor**

```
python3 server.py
```

#### **Conexión mediante Telnet**

Desde otra terminal se establece una conexión con el servidor utilizando el cliente Telnet.

```
telnet localhost 2323
```

Ejemplo de una sesión interactiva:

```
Trying 127.0.0.1...
Connected to localhost.
Escape character is '^]'.
Bienvenido al servidor
> help
Comandos disponibles: help, info, hostname, uptime, date, exit
> hostname
server01
> info
Sistema: Linux 6.8.0
> uptime
Tiempo activo: 3600 segundos
> exit
Hasta luego
Connection closed by foreign host.
```

#### **Interpretación de los comandos**

La función `process_command()` establece las reglas semánticas de la comunicación. Cuando el servidor recibe la cadena `hostname`, reconoce su significado, ejecuta la operación asociada y devuelve el resultado al cliente. Si recibe una cadena que no está contemplada dentro de estas reglas, devuelve un mensaje de error.

Este ejemplo permite introducir el concepto de protocolo de aplicación como un conjunto de reglas que determinan cómo se intercambian e interpretan los datos entre dos sistemas.

El servidor implementado no reproduce completamente el protocolo Telnet, sino que utiliza una conexión TCP y un protocolo de aplicación textual propio con el que es posible interactuar mediante el cliente Telnet.