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

### **Conexiones TCP**

Antes de intercambiar datos mediante Telnet, es necesario establecer una conexión TCP entre el cliente y el servidor. Este proceso se realiza mediante un mecanismo denominado *Three-Way Handshake* (saludo de tres vías).

```
Cliente                             Servidor
   |                                    |
   |-------------- SYN ---------------->|
   |<----------- SYN-ACK ---------------|
   |-------------- ACK ---------------->|
   |                                    |
   |       Conexión establecida         |
   |                                    |
   |<======= Intercambio de datos =====>|
```

El establecimiento de la conexión consta de tres etapas:

- **SYN:** el cliente solicita iniciar una conexión y comunica su número de secuencia inicial.
- **SYN-ACK:** el servidor acepta la solicitud, confirma el número de secuencia recibido y comunica el suyo.
- **ACK:** el cliente confirma la respuesta del servidor y completa el establecimiento de la conexión.

Una vez establecida la conexión, ambos extremos pueden transmitir datos de manera bidireccional. TCP se encarga de proporcionar una entrega confiable y ordenada de los datos, gestionar las confirmaciones y retransmitir los segmentos perdidos.

#### **Establecimiento de conexiones mediante Telnet**

El cliente Telnet permite establecer conexiones TCP con diferentes servicios, independientemente del protocolo de aplicación que utilicen.

Una vez establecida la conexión, es posible transmitir cadenas de caracteres al servidor. Si estas cadenas respetan las reglas sintácticas y semánticas del protocolo de aplicación utilizado por el servicio, el servidor puede interpretarlas y generar una respuesta.

**Conexión con un servidor HTTP**

```
telnet google.com 80
```

Una vez establecida la conexión, se introduce la siguiente solicitud:

```
GET / HTTP/1.1
Host: google.com
Connection: close
```

Se debe presionar Enter dos veces después de la última cabecera. El servidor devolverá una respuesta HTTP que puede contener una página HTML o una redirección.

**Conexión con un servidor HTTPS**

```
telnet google.com 443
```

Aunque la conexión TCP puede establecerse correctamente, el servidor espera una negociación TLS antes de intercambiar mensajes HTTP.

Si se envía una solicitud HTTP en texto plano:

```
GET / HTTP/1.1
Host: google.com
```

El servidor puede cerrar la conexión o devolver un error. No se establece una sesión HTTPS válida.

**Conexión con un servidor FTP**

```
telnet ftp.debian.org 21
```

El servidor debería devolver automáticamente un mensaje de bienvenida. A continuación, se pueden introducir los siguientes comandos:

```
HELP
SYST
QUIT
```

El comando `HELP` solicita información sobre los comandos disponibles, `SYST` consulta el tipo de sistema y `QUIT` finaliza la sesión.

**Conexión HTTP mediante una dirección IP**

```
telnet 1.1.1.1 80
```

Una vez establecida la conexión, se introduce la siguiente solicitud:

```
GET / HTTP/1.1
Host: 1.1.1.1
Connection: close
```

El servidor puede devolver una respuesta HTTP de redirección hacia HTTPS.

#### **Verificación de la conectividad**

Cuando una conexión TCP se establece correctamente, Telnet muestra un mensaje similar al siguiente:

```
Trying 1.1.1.1...
Connected to 1.1.1.1.
Escape character is '^]'.
```

El mensaje `Connected` indica que el saludo de tres vías se completó correctamente.

Esta característica permite utilizar Telnet como herramienta de diagnóstico para verificar la accesibilidad de puertos TCP y comprobar el comportamiento de diferentes servicios de red.

Sin embargo, establecer correctamente una conexión TCP no garantiza que el protocolo de aplicación esté funcionando correctamente. El establecimiento de la conexión y la interpretación de los datos son operaciones que corresponden a diferentes capas del modelo de comunicación.

Los ejemplos utilizan servicios públicos cuya disponibilidad y respuestas pueden variar.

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

## Protocolos de capa de aplicación

Los protocolos de capa de aplicación establecen un conjunto de reglas sintácticas y semánticas que permiten el intercambio de información entre aplicaciones que se comunican a través de una red.

Mientras que TCP proporciona un mecanismo de transporte confiable, los protocolos de aplicación determinan cómo deben estructurarse los mensajes, qué significado tienen y cómo debe actuar la aplicación receptora ante cada solicitud.

HTTP, SMTP, FTP y POP3 son ejemplos de protocolos que utilizan mensajes o comandos basados en texto. Esta característica permite interactuar directamente con los servicios mediante un cliente Telnet, sin necesidad de utilizar una aplicación específica para cada protocolo.

### **Interacción con un servidor HTTP mediante Telnet**

Para esta práctica se utiliza un servidor NGINX desplegado mediante Docker, accesible a través del puerto TCP 9050 y configurado con el nombre `laboratorio.local`.

```
+----------------+                  +------------------+
| Cliente Telnet |                  | Servidor NGINX   |
|                |                  |                  |
|                |-- Solicitud HTTP>| laboratorio.local|
|                |<-- Respuesta HTTP|                  |
+----------------+                  +------------------+
                  TCP / Puerto 9050
```

Se establece una conexión TCP con el servidor:

```
telnet localhost 9050
```

Una vez establecida la conexión, se introduce manualmente una solicitud HTTP/1.1:

```
GET / HTTP/1.1
Host: laboratorio.local
Connection: close
```

Es necesario presionar Enter dos veces después de la última cabecera para indicar el final de la solicitud.

Cada línea cumple una función dentro del protocolo HTTP:

- `GET / HTTP/1.1` solicita el recurso ubicado en la raíz del sitio utilizando HTTP/1.1.
- `Host: laboratorio.local` identifica el servidor virtual al que está dirigida la solicitud.
- `Connection: close` indica que la conexión debe cerrarse después de entregar la respuesta.

### **Interpretación de la respuesta HTTP**

El servidor interpreta la solicitud recibida y devuelve una respuesta compuesta por una línea de estado, un conjunto de cabeceras y el contenido del recurso solicitado.

```
HTTP/1.1 200 OK
Server: nginx
Content-Type: text/html
Connection: close

<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Laboratorio HTTP</title>
</head>
<body>
    <h1>Laboratorio de protocolos de red</h1>
    <p>Servidor web NGINX.</p>
    <p>Esta página fue obtenida mediante una solicitud HTTP.</p>
    <p>HTTP permite intercambiar información entre clientes y servidores.</p>
</body>
</html>
```

La respuesta anterior es ilustrativa y omite algunas cabeceras generadas por NGINX.

En este ejemplo, Telnet actúa únicamente como una herramienta de comunicación sobre TCP. Es el servidor NGINX el que interpreta las cadenas de caracteres recibidas conforme a las reglas del protocolo HTTP y ejecuta las operaciones correspondientes.

Esto permite distinguir el mecanismo de transporte de la información de las reglas sintácticas y semánticas que definen un protocolo de aplicación.



### **Monitoreo y análisis de conexiones HTTP**

#### **Monitoreo con netstat**

Para identificar las conexiones TCP asociadas al puerto 9050 y observar sus cambios de estado, se utiliza:

```
sudo netstat -antp | grep ':9050'
```

Para monitorear las conexiones continuamente:

```
sudo watch -n 1 "netstat -antp | grep ':9050'"
```

#### **Captura de tráfico con Wireshark**

Una vez iniciada la captura sobre la interfaz correspondiente, se pueden aplicar los siguientes filtros de visualización:

| Filtro                             | Descripción                              |
| ---------------------------------- | ---------------------------------------- |
| `tcp.port == 9050`                 | Tráfico asociado al servidor.            |
| `tcp.dstport == 9050`              | Solicitudes dirigidas al servidor.       |
| `tcp.srcport == 9050`              | Tráfico enviado por el servidor.         |
| `tcp.port == 9050 && tcp.len > 0`  | Segmentos que transportan datos.         |
| `http.request`                     | Solicitudes HTTP.                        |
| `http.response`                    | Respuestas HTTP.                         |
| `http.host == "laboratorio.local"` | Solicitudes dirigidas al host declarado. |

Si Wireshark no reconoce automáticamente el protocolo HTTP en el puerto 9050, se puede seleccionar un paquete y utilizar **Decode As → HTTP**.

#### **Inspección de paquetes**

Al seleccionar un paquete HTTP, es posible inspeccionar las cabeceras TCP/IP, el método HTTP, el recurso solicitado, el nombre del host, el código de estado y las cabeceras de respuesta.

#### **Reconstrucción del flujo TCP**

Desde el menú contextual de un paquete se selecciona:

```
Follow → TCP Stream
```

Esta función permite reconstruir la solicitud HTTP y su correspondiente respuesta, incluyendo el contenido HTML entregado por NGINX.

Mediante **Show data as** se puede visualizar la comunicación en formato ASCII o hexadecimal, copiar su contenido al portapapeles o exportarlo mediante **Save As**.

Al tratarse de una conexión HTTP sin cifrado, toda la información intercambiada resulta directamente legible.

## **Cifrado de las comunicaciones**

La transmisión de información en texto plano permite que los datos intercambiados entre dos sistemas puedan ser interpretados por terceros con acceso al tráfico de red.

El cifrado permite transformar esa información en una representación que no puede ser interpretada sin disponer de las claves criptográficas correspondientes.

### **Cifrado asimétrico**

El cifrado asimétrico, también denominado criptografía de clave pública, se basa en la utilización de dos claves matemáticamente relacionadas:

- **Clave pública:** puede distribuirse libremente entre diferentes sistemas.
- **Clave privada:** debe permanecer exclusivamente bajo el control de su propietario.

Cuando un sistema desea enviar información confidencial a otro, puede utilizar la clave pública del destinatario para cifrar el mensaje. Solamente quien dispone de la clave privada correspondiente puede descifrarlo, siempre que se utilice un esquema criptográfico seguro.

```
       EMISOR                         RECEPTOR
          |                               |
          |<------- Clave pública --------|
          |                               |
    Mensaje original                      |
          |                               |
    Cifrado con la                        |
    clave pública                         |
          |                               |
          |------ Mensaje cifrado ------->|
          |                               |
          |                        Descifrado con
          |                        la clave privada
          |                               |
          |                        Mensaje original
```

Este mecanismo permite transmitir información confidencial sin necesidad de compartir previamente una clave secreta entre ambos sistemas.

La criptografía asimétrica también permite implementar mecanismos de autenticación y firma digital, mediante los cuales se puede verificar la identidad de un interlocutor y la integridad de la información recibida.

Entre los algoritmos de criptografía asimétrica se encuentra RSA, desarrollado en 1977 por Ron Rivest, Adi Shamir y Leonard Adleman, cuya seguridad se relaciona con la dificultad computacional de factorizar números enteros de gran tamaño.

### **Cifrado en los protocolos de aplicación**

Actualmente, gran parte de los protocolos de capa de aplicación incorporan mecanismos de cifrado para proteger la información transmitida a través de la red. Protocolos originalmente diseñados para operar en texto plano fueron adaptados o reemplazados por versiones que permiten establecer comunicaciones seguras.

SSL (Secure Sockets Layer) fue desarrollado para proporcionar seguridad a las comunicaciones de red. Posteriormente fue reemplazado por TLS (Transport Layer Security), que constituye el estándar utilizado actualmente.

TLS proporciona confidencialidad, integridad y autenticación, permitiendo proteger diferentes protocolos de aplicación sin modificar necesariamente sus reglas de comunicación.

| Protocolo | Puerto convencional | Variante segura          | Puerto convencional |
| --------- | ------------------- | ------------------------ | ------------------- |
| HTTP      | 80                  | HTTPS                    | 443                 |
| FTP       | 21                  | FTPS implícito           | 990                 |
| SMTP      | 25                  | SMTP sobre TLS implícito | 465                 |
| POP3      | 110                 | POP3S                    | 995                 |
| IMAP      | 143                 | IMAPS                    | 993                 |
| Telnet    | 23                  | SSH                      | 22                  |

SSH constituye un caso particular, ya que no utiliza TLS, sino sus propios mecanismos criptográficos.

Algunos protocolos también permiten iniciar una conexión en texto plano y posteriormente negociar el cifrado mediante mecanismos como STARTTLS.

#### **Identificación de servicios cifrados mediante Telnet**

Retomando los ejemplos anteriores, es posible observar las diferencias de comportamiento entre servicios cifrados y no cifrados utilizando el cliente Telnet.

**HTTP**

```
telnet google.com 80
GET / HTTP/1.1
Host: google.com
Connection: close
```

El servidor puede interpretar directamente la solicitud y devolver una respuesta HTTP.

**HTTPS**

```
telnet google.com 443
GET / HTTP/1.1
Host: google.com
Connection: close
```

Aunque la conexión TCP se establece correctamente, el servidor espera una negociación TLS antes de recibir solicitudes HTTP. Por lo tanto, la solicitud en texto plano no puede procesarse normalmente.

```
HTTP                         HTTPS
+-------------+              +-------------+
|    HTTP     |              |    HTTP     |
+-------------+              +-------------+
|     TCP     |              |     TLS     |
+-------------+              +-------------+
|      IP     |              |     TCP     |
+-------------+              +-------------+
                             |      IP     |
                             +-------------+
```

En ambos casos, el establecimiento de la conexión TCP se realiza mediante el saludo de tres vías. La diferencia radica en que HTTPS requiere una negociación criptográfica adicional antes de intercambiar los mensajes HTTP.

Telnet permite comprobar la accesibilidad de estos servicios y observar sus diferencias de comportamiento, aunque por sí solo no permite confirmar qué mecanismos criptográficos utiliza el servidor.



### **Establecimiento y análisis de una conexión TLS**

Para observar cómo se establece una comunicación cifrada, se utiliza `curl` para realizar una solicitud HTTPS a Google.

```
curl -4 -v --http1.1 https://www.google.com/
```

El parámetro `-v` permite visualizar información detallada sobre el establecimiento de la conexión, incluyendo la negociación TLS, la versión del protocolo, los algoritmos criptográficos utilizados y la validación del certificado digital.

Se fuerza el uso de IPv4 y HTTP/1.1 para simplificar el análisis de la comunicación sobre TCP.

```
Cliente curl                         Servidor Google
     |                                      |
     |-------------- SYN ----------------->|
     |<----------- SYN-ACK -----------------|
     |-------------- ACK ----------------->|
     |                                      |
     |---------- TLS Client Hello --------->|
     |<--------- TLS Server Hello ----------|
     |<==== Negociación criptográfica =====>|
     |                                      |
     |====== Solicitud HTTP cifrada =======>|
     |<===== Respuesta HTTP cifrada ========|
```

#### **Captura y filtrado con Wireshark**

Antes de ejecutar `curl`, se inicia la captura sobre la interfaz de red correspondiente. Los siguientes filtros permiten identificar las diferentes etapas de la comunicación:

| Filtro                                                     | Descripción                                                  |
| ---------------------------------------------------------- | ------------------------------------------------------------ |
| `tcp.port == 443`                                          | Conexiones TCP asociadas al puerto HTTPS.                    |
| `tcp.port == 443 && tcp.flags.syn == 1`                    | Inicio del establecimiento de conexiones TCP.                |
| `tls`                                                      | Tráfico correspondiente al protocolo TLS.                    |
| `tls.handshake`                                            | Mensajes de negociación TLS visibles.                        |
| `tls.handshake.type == 1`                                  | Client Hello.                                                |
| `tls.handshake.type == 2`                                  | Server Hello.                                                |
| `tls.handshake.extensions_server_name == "www.google.com"` | Identificación del servidor mediante SNI, cuando es visible. |
| `tls.app_data`                                             | Datos cifrados.                                              |
| `tcp.stream == 0`                                          | Segmentos pertenecientes a una conexión TCP determinada.     |

Referencia: [Filtros TLS de Wireshark](https://www.wireshark.org/docs/dfref/t/tls.html?utm_source=chatgpt.com). 

Wireshark



#### **Inspección de la negociación TLS**

Al seleccionar los paquetes correspondientes a **Client Hello** y **Server Hello**, se puede desplegar la sección **Transport Layer Security** para inspeccionar:

- Versiones de TLS soportadas y versión negociada.
- Conjuntos de algoritmos criptográficos (Cipher Suites).
- Algoritmos de firma digital soportados.
- Grupos criptográficos utilizados para el intercambio de claves.
- Valores públicos del intercambio de claves (Key Share).

En TLS 1.3, parte de la negociación, incluyendo el certificado del servidor, también se transmite cifrada.

#### **Inspección de los datos cifrados**

Se aplica el filtro:

```
tls.app_data
```

Al seleccionar uno de los paquetes resultantes, se despliega la sección:

```
Transport Layer Security
    TLS Record Layer: Application Data Protocol
        Opaque Type: Application Data (23)
        Length: ...
        Encrypted Application Data: ...
```

En TLS 1.3, estos registros cifrados también pueden contener mensajes internos de negociación y control, además de los datos de aplicación.

#### **Reconstrucción del flujo TCP**

Al igual que en las prácticas anteriores, se selecciona un paquete de la conexión y se accede a:

```
Follow → TCP Stream
```

Mediante **Show data as → ASCII** o **Hex Dump** se puede visualizar el contenido transmitido.

A diferencia de las conexiones realizadas anteriormente mediante Telnet y HTTP, no es posible interpretar directamente las solicitudes HTTP ni el contenido HTML de las respuestas sin disponer de las claves de sesión.

Esta práctica permite comprobar que el establecimiento de la conexión TCP sigue siendo observable, mientras que TLS protege el contenido de las comunicaciones de capa de aplicación.

### **Establecimiento y análisis de una conexión SSH**

SSH utiliza sus propios mecanismos de negociación criptográfica para establecer un canal de comunicación seguro sobre TCP.

Para observar este proceso, se establece una conexión SSH utilizando el modo detallado del cliente:

```
ssh -v usuario@192.168.1.100
```

El parámetro `-v` permite visualizar el intercambio de versiones, la negociación de algoritmos criptográficos, el intercambio de claves y el proceso de autenticación.

```
Cliente SSH                         Servidor SSH
     |                                    |
     |------------- SYN ---------------->|
     |<---------- SYN-ACK ----------------|
     |------------- ACK ---------------->|
     |                                    |
     |<====== Intercambio de versiones ==>|
     |<====== Negociación de algoritmos =>|
     |<====== Intercambio de claves =====>|
     |                                    |
     |<====== Comunicación cifrada ======>|
```

#### **Captura y filtrado con Wireshark**

| Filtro                                 | Descripción                                         |
| -------------------------------------- | --------------------------------------------------- |
| `tcp.port == 22`                       | Tráfico asociado al servicio SSH.                   |
| `tcp.port == 22 && tcp.flags.syn == 1` | Inicio del establecimiento de conexiones TCP.       |
| `ssh`                                  | Tráfico correspondiente al protocolo SSH.           |
| `ssh.protocol`                         | Intercambio de versiones del protocolo.             |
| `ssh.message_code == 20`               | Negociación de algoritmos criptográficos (KEXINIT). |
| `ssh.message_code == 21`               | Activación de las nuevas claves (NEWKEYS).          |
| `ssh.encrypted_packet`                 | Paquetes SSH cifrados.                              |

#### **Inspección de la negociación criptográfica**

Al seleccionar los paquetes correspondientes al establecimiento de la sesión SSH, es posible inspeccionar:

- Versiones del protocolo y del software utilizado.
- Algoritmos de intercambio de claves.
- Algoritmos de autenticación del servidor.
- Algoritmos de cifrado simétrico.
- Algoritmos de integridad.

Una vez completado el intercambio de claves, la autenticación del usuario y los datos de la sesión se transmiten de forma cifrada.

#### **Reconstrucción del flujo TCP**

Desde el menú contextual de un paquete se selecciona:

```
Follow → TCP Stream
```

Al visualizar el flujo en formato ASCII, se puede identificar el intercambio inicial de versiones:

```
SSH-2.0-OpenSSH_9.6p1
SSH-2.0-OpenSSH_9.2p1
```

Las versiones anteriores son ilustrativas.

Posteriormente, se pueden observar los datos binarios correspondientes a la negociación criptográfica y los paquetes cifrados.

A diferencia de Telnet, las credenciales, los comandos ejecutados y las respuestas del servidor no pueden interpretarse directamente a partir del tráfico capturado.

### **RSA y su importancia en la seguridad de las comunicaciones**

RSA es un algoritmo de criptografía asimétrica desarrollado en 1977 por Ron Rivest, Adi Shamir y Leonard Adleman. Su nombre proviene de las iniciales de sus apellidos.

Su funcionamiento se basa en una propiedad matemática: resulta relativamente sencillo multiplicar dos números primos de gran tamaño, pero es computacionalmente difícil obtener esos dos números a partir del resultado de su multiplicación.

```
P × Q = N

P y Q: números primos
N: producto de ambos números
```

RSA utiliza esta propiedad matemática, junto con operaciones de aritmética modular, para generar un par de claves criptográficas.

La seguridad del algoritmo depende, en gran medida, de la dificultad computacional de factorizar el número N. En implementaciones actuales se utilizan habitualmente claves RSA de 2048, 3072 o 4096 bits.

#### **RSA en las comunicaciones de red**

RSA ha desempeñado un papel fundamental en la seguridad de Internet, principalmente en tres operaciones:

- Autenticación de servidores y usuarios.
- Generación y verificación de firmas digitales.
- Transporte seguro de claves criptográficas en protocolos antiguos.

En HTTPS, RSA puede utilizarse para verificar la identidad del servidor mediante certificados digitales. En SSH, puede utilizarse para autenticar tanto al servidor como al usuario.

Sin embargo, en protocolos modernos como TLS 1.3, RSA ya no se utiliza para transportar las claves de sesión. Su función se limita a la autenticación mediante firmas digitales cuando se selecciona este algoritmo.

El cifrado efectivo de los datos durante la comunicación se realiza mediante algoritmos simétricos, como AES o ChaCha20.

#### **¿Qué sucede si se compromete RSA?**

Si se descubre un algoritmo capaz de factorizar eficientemente números enteros de gran tamaño, sería posible reconstruir las claves privadas de RSA a partir de las claves públicas.

Esto podría comprometer diferentes mecanismos de seguridad:

- Suplantación de identidad de servidores.
- Falsificación de firmas digitales.
- Autenticación fraudulenta en servicios SSH.
- Descifrado de comunicaciones que hayan utilizado RSA para transportar claves de sesión.
- Falsificación de firmas de software y actualizaciones de sistemas operativos.

Esto no implica necesariamente que todas las comunicaciones cifradas anteriormente puedan ser descifradas. Los protocolos modernos que utilizan mecanismos de intercambio de claves efímeras ofrecen protección frente al compromiso posterior de las claves privadas de autenticación, una propiedad denominada *Forward Secrecy*.

#### **Inteligencia artificial y seguridad criptográfica**

A finales de noviembre de 2026 comenzaron a circular versiones acerca de un posible descubrimiento matemático realizado mediante inteligencia artificial que permitiría comprometer RSA-2048.

El 5 de diciembre de 2026, OpenAI y Anthropic anunciaron conjuntamente que modelos de inteligencia artificial todavía no publicados habían identificado debilidades en algunos de los fundamentos matemáticos utilizados por los sistemas criptográficos actuales. 

AP News+1



Sin embargo, al 10 de diciembre de 2026, **no existe evidencia pública que demuestre que RSA-2048 haya sido quebrado**. Los detalles técnicos de algunos de estos descubrimientos permanecen restringidos. 

hackernoon.com+1



La importancia de estos acontecimientos radica en que la seguridad criptográfica no depende exclusivamente de la capacidad de procesamiento de las computadoras, sino también del conocimiento matemático disponible y de los algoritmos utilizados para resolver determinados problemas.

La inteligencia artificial introduce una nueva variable en este escenario: la posibilidad de acelerar el descubrimiento de métodos matemáticos capaces de reducir la complejidad computacional de problemas considerados difíciles de resolver.

#### **Fuentes**

- [Nature — Has AI just cracked Internet encryption?](https://www.nature.com/articles/d41586-026-03875-6?utm_source=chatgpt.com)
- [IEEE Spectrum — Secret AI Discoveries Prompt Cryptographers to Sound the Alarm](https://spectrum.ieee.org/rsa-cryptography-ai-nsa?utm_source=chatgpt.com)
- [MIT Technology Review — AI’s potential threat to encryption](https://www.technologyreview.com/2026/11/30/1150115/explain-ai-potential-threat-encryption/1266?utm_source=chatgpt.com)
- [Brown University — Has AI broken internet security?](https://www.brown.edu/news/2026-12-10/hoffstein-cryptography-cybersecurity-ai?utm_source=chatgpt.com)