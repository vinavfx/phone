---
name: phone
description:
  Manejar el teléfono Android desde po: transferir dinero a familiares con Mi Banco, leer códigos de verificación SMS y abrir el pago con
  QR.
---

El usuario no toca el teléfono: los comandos lo controlan por adb vía Wi‑Fi.

## Transferencias

Destinatarios (alias) en `~/.config/ph/config.json` → `recipients`: `mama`, `papa`, `pola`, `tono`. Monto en pesos, sin puntos.

`run phone-transfer ALIAS MONTO`: transfiere y autoriza con Mi Pass (clave `mipass_pin`), sin pedir nada al usuario; termina con
«Transferencia exitosa». Si el resultado es dudoso, no lo repitas: revisa los movimientos en Mi Banco para no transferir dos veces.

## Otros comandos

- `run phone-code [SERVICIO]`: último código de verificación recibido por SMS (`-a` todos).
- `run phone-pay`: abre Mi Banco en el escáner QR.
- `run phone-connect`: reconecta adb por Wi‑Fi.
