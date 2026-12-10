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

Para comprender cómo una aplicación recibe e interpreta cadenas de caracteres a través de una conexión de red, se implementa un servidor sencillo en Python utilizando la biblioteca estándar `socket` y el módulo `PAM` para la autenticación de usuarios del sistema operativo.

El servidor escucha conexiones TCP en el puerto 2323. Al establecerse una conexión, solicita un nombre de usuario y una contraseña, valida las credenciales mediante PAM y, si la autenticación es exitosa, habilita una sesión interactiva.

```
Cliente Telnet                    Servidor Python
      |                                  |
      |------- Conexión TCP ------------>|
      |<------ Login: -------------------|
      |------- usuario ----------------->|
      |<------ Password: ----------------|
      |------- contraseña -------------->|
      |                                  | Validación PAM
      |<------ Bienvenido ---------------|
      |------- hostname ---------------->|
      |                                  | Interpreta el comando
      |                                  | Ejecuta la operación
      |<------ server01 -----------------|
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

#### **Instalación de dependencias**

Para utilizar PAM desde Python en sistemas basados en Debian y Ubuntu, es necesario instalar el siguiente paquete:

```
sudo apt install python3-pam
```

Se puede verificar la disponibilidad del módulo mediante:

```
/usr/bin/python3 -c "import PAM"
```

#### **Ejecución del servidor**

El código fuente del servidor se encuentra en el archivo `server.py`.

```
sudo /usr/bin/python3 server.py
```

Durante su ejecución, el servidor muestra en la terminal información sobre las conexiones entrantes, los resultados de autenticación, los comandos recibidos, las respuestas generadas y las desconexiones.

#### **Conexión mediante Telnet**

Desde otra terminal se establece una conexión utilizando el cliente Telnet.

```
telnet localhost 2323
```

Ejemplo de una sesión interactiva:

```
Trying 127.0.0.1...
Connected to localhost.
Escape character is '^]'.
Login: usuario
Password: contraseña
Bienvenido al servidor
> help
Comandos disponibles: help, info, hostname, uptime, date, exit
> hostname
server01
> uptime
Tiempo activo: 3600 segundos
> exit
Hasta luego
Connection closed by foreign host.
```

#### **Interpretación de los comandos**

La función `process_command()` establece las reglas semánticas de la comunicación. Cuando el servidor recibe una cadena de caracteres, identifica si corresponde a un comando reconocido, ejecuta la operación asociada y devuelve el resultado al cliente.

Este ejemplo permite introducir el concepto de protocolo de aplicación como un conjunto de reglas que determinan cómo se intercambian e interpretan los datos entre dos sistemas.

El servidor implementa un protocolo de aplicación textual propio sobre TCP, sin reproducir los mecanismos de negociación del protocolo Telnet.

La autenticación mediante PAM valida las credenciales del usuario, pero no modifica los privilegios del proceso. Tanto las credenciales como los comandos y las respuestas se transmiten en texto plano. Por este motivo, el laboratorio debe realizarse en un entorno aislado y utilizando usuarios de prueba.



#### **Monitoreo de conexiones con netstat**

La herramienta `netstat` permite observar el estado de las conexiones TCP, identificar los puertos utilizados y conocer qué procesos están asociados a cada conexión.

En el servidor:

```
sudo netstat -antp | grep ':2323'
```

Antes de establecer una conexión, se puede observar el servidor en estado `LISTEN`:

```
tcp  0  0  0.0.0.0:2323  0.0.0.0:*  LISTEN  4521/python3
```

Una vez conectado el cliente, aparece una conexión en estado `ESTABLISHED`:

```
tcp  0  0  192.168.1.100:2323  192.168.1.101:45862  ESTABLISHED  4521/python3
```

En el cliente se ejecuta el mismo comando:

```
sudo netstat -antp | grep ':2323'
tcp  0  0  192.168.1.101:45862  192.168.1.100:2323  ESTABLISHED  5210/telnet
```

Para observar los cambios de estado de las conexiones en tiempo real:

```
sudo watch -n 1 "netstat -antp | grep ':2323'"
```

A diferencia de `tcpdump` y Wireshark, `netstat` permite observar el estado de las conexiones y los procesos involucrados, pero no el contenido de los datos transmitidos.



#### **Monitoreo de conexiones con Wireshark**

Wireshark permite capturar e inspeccionar los paquetes intercambiados entre el cliente y el servidor, analizar las cabeceras de los protocolos y visualizar el contenido de los datos transmitidos.

Una vez seleccionada la interfaz de red e iniciada la captura, se pueden utilizar diferentes filtros de visualización para aislar el tráfico de interés.

| Filtro                            | Descripción                                          |
| --------------------------------- | ---------------------------------------------------- |
| `tcp.port == 2323`                | Tráfico asociado al puerto 2323.                     |
| `tcp.dstport == 2323`             | Tráfico dirigido al servidor.                        |
| `tcp.srcport == 2323`             | Tráfico originado en el servidor.                    |
| `ip.addr == 192.168.1.100`        | Tráfico asociado a una dirección IP.                 |
| `tcp.flags.syn == 1`              | Segmentos con el indicador SYN activo.               |
| `tcp.flags.fin == 1`              | Segmentos con el indicador FIN activo.               |
| `tcp.port == 2323 && tcp.len > 0` | Segmentos de la conexión que transportan datos.      |
| `tcp contains "hostname"`         | Segmentos que contienen la cadena `hostname`.        |
| `tcp.stream == 0`                 | Segmentos pertenecientes a un flujo TCP determinado. |

#### **Inspección de paquetes**

Al seleccionar un paquete capturado, Wireshark permite inspeccionar la información correspondiente a las diferentes capas de comunicación:

- Ethernet: direcciones MAC de origen y destino, cuando corresponda.
- IP: direcciones IP de origen y destino.
- TCP: puertos, indicadores, números de secuencia y confirmación.
- Datos de aplicación: contenido transmitido entre el cliente y el servidor.

#### **Reconstrucción del flujo TCP**

Wireshark permite reconstruir la conversación completa entre ambos extremos de una conexión mediante la función **Follow TCP Stream**.

Para acceder a esta función, se selecciona un paquete de la conexión y, mediante el menú contextual:

```
Follow → TCP Stream
```

Esta herramienta reconstruye los datos transportados por los segmentos TCP y diferencia mediante colores la información enviada por cada extremo.

#### **Visualización y exportación del flujo TCP**

Desde la ventana **Follow TCP Stream**, Wireshark permite visualizar los datos intercambiados entre el cliente y el servidor en diferentes formatos mediante la opción **Show data as**:

- **ASCII:** muestra los datos como caracteres de texto.
- **Hex Dump:** muestra los datos en hexadecimal junto con su representación ASCII.
- **Raw:** muestra los datos en hexadecimal sin separadores.

Mediante la opción **Entire conversation** se puede visualizar la comunicación completa o seleccionar únicamente los datos enviados por el cliente o por el servidor.

