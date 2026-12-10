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