# Phone Mirror

Muestra la pantalla del teléfono en una ventana y permite manejarlo por Wi‑Fi. Usa el emparejamiento de `sms/`.

```bash
./install.sh
```

Se abre desde el menú como «Phone» o con `phone-mirror`.

| Acción       | Resultado   |
| ------------ | ----------- |
| Clic         | Tocar       |
| Arrastrar    | Deslizar    |
| Clic derecho | Atrás       |
| Clic central | Inicio      |
| Rueda        | Desplazarse |
| Teclado      | Escribir    |

Siempre usa Wi‑Fi, aunque haya USB, y se reconecta si se corta. Prueba el puerto `5555` y, si no responde, pide a SMS Sync que active la
depuración inalámbrica (`POST /adb`) y busca su puerto.

`install.sh` descarga scrcpy 3.2 en `~/.local/share/scrcpy`: es la última versión compatible con la glibc de Rocky 9.
