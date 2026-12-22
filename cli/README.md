# ph

CLI del teléfono. Usa el emparejamiento de `sms/` (`~/.config/sms/config.json`).

```bash
./install.sh
```

Instala el comando `ph` en `~/.local/bin`, disponible en zsh sin configuración adicional.

| Comando           | Resultado                                                                       |
| ----------------- | ------------------------------------------------------------------------------- |
| `ph`              | Estado de la conexión y lista de comandos; error si no responde                 |
| `ph code`         | Último código de verificación, con monto y RUT si corresponde                   |
| `ph code -l`      | Último código de cada tipo                                                      |
| `ph code -a`      | Todos los códigos recibidos                                                     |
| `ph code SERVICE` | Filtra por servicio, por ejemplo `ph code whatsapp`                             |
| `ph pay`          | Abre Mi Banco por adb (USB o Wi‑Fi), ingresa el PIN y abre el escáner QR        |
| `ph transfer A N` | Transfiere `N` pesos al destinatario `A` con Mi Banco y la autoriza con Mi Pass |
| `ph connect`      | Conecta adb por Wi‑Fi                                                           |

`ph pay` lee el PIN de `~/.config/ph/config.json` (`bank_pin`); si no existe, lo pide y lo guarda con permisos 600.

`ph transfer` usa los destinatarios de `recipients` en el mismo archivo: alias con el nombre registrado en Mi Banco (`name`) y los últimos 4
dígitos de la cuenta (`account`). Antes de autorizar comprueba en el resumen nombre, cuenta y monto, y luego autoriza en la app Mi Pass con
su clave (`mipass_pin`).

Sin USB, `ph pay` y `ph connect` se conectan a `host:5555` (IP de `sms/`). Si esa IP no responde, todos los comandos buscan el teléfono en
la red `/24` local y guardan la nueva IP. Si el `5555` no responde (tras reiniciar el teléfono), piden a SMS Sync que active la depuración
inalámbrica (`POST /adb`), buscan su puerto y vuelven a abrir el `5555`.

Reconoce Banco de Chile (pago, transferencia, registro en la app, autorización móvil), BancoEstado (pago, cambio de clave), SII, WhatsApp,
Entel, Uber, GoDaddy y Capital.com. Otros códigos se detectan de forma genérica con el remitente como servicio. Las reglas están en
`codes.py`.
