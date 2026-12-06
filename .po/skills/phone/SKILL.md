---
name: phone
description:
  Manejar el teléfono Android desde po con `ph`: transferir dinero a familiares con Mi Banco, leer códigos de verificación SMS y abrir el
  pago con QR.
---

El usuario no toca el teléfono: `ph` lo controla por adb vía Wi‑Fi. Si el código cambia, reinstala con `cli/install.sh`.

## Transferencias

Destinatarios (alias) en `~/.config/ph/config.json` → `recipients`: `mama`, `papa`, `pola`, `tono`. Monto en pesos, sin puntos.

1. `ph transfer ALIAS MONTO --prepare`: deja la transferencia en la confirmación y muestra el resumen; no envía nada.
2. Muestra el resumen al usuario y pídele el código de 6 dígitos del Digipass (el aparato físico). Vence en pocos segundos: pídelo después
   de preparar.
3. `ph authorize CODIGO`: autoriza y confirma con «Transferencia exitosa». Nunca lo repitas si el resultado es dudoso; revisa antes la
   pantalla (sin volver a autorizar) para no transferir dos veces.

No ejecutes `ph transfer` sin `--prepare`: espera el código por stdin.

## Otros comandos

- `ph code [SERVICIO]`: último código de verificación recibido por SMS.
- `ph pay`: abre Mi Banco en el escáner QR.
- `ph connect`: reconecta adb por Wi‑Fi.
