# ph

CLI del teléfono. Usa el emparejamiento de `sms/` (`~/.config/sms/config.json`).

```bash
./install.sh
```

Instala el comando `ph` en `~/.local/bin`, disponible en zsh sin configuración adicional.

| Comando           | Resultado                                                                |
| ----------------- | ------------------------------------------------------------------------ |
| `ph`              | Estado de la conexión y lista de comandos; error si no responde          |
| `ph code`         | Último código de verificación, con monto y RUT si corresponde            |
| `ph code -l`      | Último código de cada tipo                                               |
| `ph code -a`      | Todos los códigos recibidos                                              |
| `ph code SERVICE` | Filtra por servicio, por ejemplo `ph code whatsapp`                      |
| `ph pay`          | Abre Mi Banco por adb (USB o Wi‑Fi), ingresa el PIN y abre el escáner QR |

`ph pay` lee el PIN de `~/.config/ph/config.json` (`bank_pin`); si no existe, lo pide y lo guarda con permisos 600. Sin USB se conecta a
`host:5555` (IP de `sms/`); tras cada reinicio del teléfono, conéctalo por USB y ejecuta `adb tcpip 5555`.

Reconoce Banco de Chile (pago, transferencia, registro en la app, autorización móvil), BancoEstado (pago, cambio de clave), SII, WhatsApp,
Entel, Uber, GoDaddy y Capital.com. Otros códigos se detectan de forma genérica con el remitente como servicio. Las reglas están en
`codes.py`.
