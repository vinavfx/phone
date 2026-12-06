---
name: phone
description:
  Manejar el teléfono Android desde po: transferir dinero a familiares con Mi Banco, leer códigos de verificación SMS y abrir el pago con
  QR.
---

El usuario no toca el teléfono: los comandos lo controlan por adb vía Wi‑Fi.

## Transferencias

Destinatarios (alias) en `~/.config/ph/config.json` → `recipients`: `mama`, `papa`, `pola`, `tono`. Monto en pesos, sin puntos.

1. `run phone-transfer ALIAS MONTO`: deja la transferencia en la confirmación y muestra el resumen; no envía nada.
2. Muestra el resumen al usuario y pídele el código de 6 dígitos del Digipass (el aparato físico). Vence en pocos segundos: pídelo después
   de preparar.
3. `run phone-authorize CODIGO`: autoriza y confirma con «Transferencia exitosa». Nunca lo repitas si el resultado es dudoso; revisa antes
   la pantalla (sin volver a autorizar) para no transferir dos veces.

## Otros comandos

- `run phone-code [SERVICIO]`: último código de verificación recibido por SMS (`-a` todos).
- `run phone-pay`: abre Mi Banco en el escáner QR.
- `run phone-connect`: reconecta adb por Wi‑Fi.
