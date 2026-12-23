# Mi Jeep - Puesta a Punto

Aplicacion para telefono (Pydroid 3 + Kivy) para el motor
**Hurricane F 2200cc** de un Jeep CJ5 1957.

## Botones
- **1 3 4 2**: ensena como funciona el motor, orden de encendido 1-3-4-2.
- **PUESTA A PUNTO**: escucha el motor por el microfono y muestra en vivo
  las revoluciones, la nota musical en un medidor con aguja, y que
  cilindros estan trabajando (el que no cumple el ritmo no alumbra).

## Como correrla
1. Abrir `main.py` en Pydroid 3 (con `jeep.jpg` y `motor.jpg` en la misma carpeta).
2. Dar Run y permitir el microfono.

Creador: **LionelRicardoMendiaRibera**

## Despues: aplicacion descargable (APK)
El archivo `buildozer.spec` ya trae el permiso de microfono
(RECORD_AUDIO). Con Buildozer se compila el APK instalable.
