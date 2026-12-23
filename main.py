# -*- coding: utf-8 -*-
"""
MI JEEP - Hurricane F 2200cc
1 3 4 2: aprender como funciona el motor
PUESTA A PUNTO: escuchar en vivo, RPM, nota musical y cilindros
Creador: LionelRicardoMendiaRibera
Pydroid 3 + Kivy. Liviano, solo pa' telefono, vertical.
"""
import math, os, struct, threading, time
from kivy.app import App
from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, Line
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.widget import Widget

AQUI = os.path.dirname(os.path.abspath(__file__))
ORDEN = [1, 3, 4, 2]
NOTAS = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']

def barra(texto, tam=22):
    # subtitulo prolijo: boton apagado, letra blanca, fondo oscuro
    return Button(text=texto, font_size=tam, bold=True, disabled=True,
                  disabled_color=(1,1,1,1), background_normal='',
                  background_disabled_normal='',
                  background_color=(0.08,0.08,0.08,1),
                  size_hint_y=None, height=tam+30)

def boton(texto, rgb, tam=28):
    return Button(text=texto, font_size=tam, bold=True, halign='center',
                  background_normal='', background_color=rgb+(1,),
                  size_hint_y=None, height=105)

def buscar(nombre):
    lugares = [AQUI, os.getcwd(),
               '/storage/emulated/0/Download',
               '/storage/emulated/0/Download/mi_jeep_app',
               '/storage/emulated/0/Download/mi_x5f_jeep_x5f_app',
               '/storage/emulated/0/Documents',
               '/storage/emulated/0/Pydroid3']
    for carpeta in lugares:
        ruta = os.path.join(carpeta, nombre)
        if os.path.exists(ruta):
            return ruta
    return os.path.join(AQUI, nombre)

def foto(nombre, alto=None):
    img = Image(source=buscar(nombre))
    try:
        img.fit_mode = 'contain'      # nunca estirar la foto
    except Exception:
        pass
    if alto:
        img.size_hint_y = None; img.height = alto
    return img

def nota_de_rpm(rpm):
    f = rpm/30.0*4.0
    midi = 69 + 12*math.log2(max(f,1)/440.0)
    m = int(round(midi))
    return NOTAS[m % 12] + str(m//12-1), int(round((midi-m)*100)), midi

class Luces(BoxLayout):
    def __init__(self):
        super().__init__(orientation='horizontal', spacing=8,
                         size_hint_y=None, height=92)
        self.btns = {}
        for n in ORDEN:
            b = Button(text=str(n), font_size=46, bold=True,
                       background_normal='',
                       background_color=(0.15,0.15,0.15,1),
                       color=(0.45,0.45,0.45,1))
            self.add_widget(b); self.btns[n] = b
    def alumbrar(self, n, bien=True):
        b = self.btns[n]
        b.background_color = (0.15,0.75,0.3,1) if bien else (0.12,0.12,0.12,1)
        b.color = (1,1,1,1) if bien else (0.9,0.25,0.25,1)
    def apagar(self):
        for b in self.btns.values():
            b.background_color = (0.15,0.15,0.15,1)
            b.color = (0.45,0.45,0.45,1)

class Medidor(Widget):
    def __init__(self):
        super().__init__(size_hint_y=None, height=330)
        self.rpm = 0
        self.bind(pos=self.dibujar, size=self.dibujar)
    def dibujar(self, *a):
        self.canvas.clear()
        cx, cy = self.center_x, self.y+145
        R = min(self.width, 600)/2 - 8
        with self.canvas:
            Color(1,0.99,0.94,1); Ellipse(pos=(cx-R,cy-R), size=(2*R,2*R))
            Color(0.25,0.25,0.25,1); Line(circle=(cx,cy,R), width=3)
            for i in range(6):
                ang = math.radians(210-i*48)
                Color(0.3,0.3,0.3,1)
                Line(points=[cx+math.cos(ang)*(R-24), cy+math.sin(ang)*(R-24),
                             cx+math.cos(ang)*(R-5),  cy+math.sin(ang)*(R-5)], width=2)
            if self.rpm > 0:
                midi = nota_de_rpm(self.rpm)[2]
                frac = max(0.0, min(1.0, (midi-36)/9.0))
                ang = math.radians(210-frac*240)
                Color(0.9,0.15,0.15,1)
                Line(points=[cx,cy,cx+math.cos(ang)*(R-36),
                             cy+math.sin(ang)*(R-36)], width=4)
            Color(0.2,0.2,0.2,1); Ellipse(pos=(cx-11,cy-11), size=(22,22))
        if not hasattr(self, '_lbl'):
            self._lbl = []
            for nombre in ['C2','D2','E2','F2','G2','A2']:
                l = Label(text=nombre, font_size=23, bold=True,
                          color=(0.15,0.3,0.65,1), size=(66,34))
                self.add_widget(l); self._lbl.append(l)
        for i, l in enumerate(self._lbl):
            ang = math.radians(210-i*48)
            l.pos = (cx+math.cos(ang)*(R-68)-33, cy+math.sin(ang)*(R-68)-17)

class Escucha:
    """Microfono Android. Si no hay permiso, modo DEMO."""
    def __init__(self, al_pulso):
        self.al_pulso = al_pulso; self.corriendo = False; self.demo = False
    def empezar(self):
        self.corriendo = True
        threading.Thread(target=self._hilo, daemon=True).start()
    def detener(self):
        self.corriendo = False
    def _hilo(self):
        try:
            self._android()
        except Exception:
            self.demo = True; self._demo()
    def _demo(self):
        paso = 0
        while self.corriendo:
            paso += 1
            if paso % 9 != 0:
                Clock.schedule_once(lambda dt: self.al_pulso(time.time()))
            time.sleep(30.0/640.0)
    def _android(self):
        from jnius import autoclass
        AudioRecord = autoclass('android.media.AudioRecord')
        MediaRecorder = autoclass('android.media.MediaRecorder')
        AudioFormat = autoclass('android.media.AudioFormat')
        sr = 22050
        minimo = AudioRecord.getMinBufferSize(
            sr, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT)
        rec = AudioRecord(MediaRecorder.AudioSource.MIC, sr,
                          AudioFormat.CHANNEL_IN_MONO,
                          AudioFormat.ENCODING_PCM_16BIT, max(minimo, 8192))
        if rec.getState() != 1:
            raise RuntimeError('sin permiso de microfono')
        rec.startRecording()
        buf = bytearray(4096)
        nivel = 0.0; ultimo = 0.0; armado = True
        while self.corriendo:
            n = rec.read(buf, 0, len(buf))
            if n <= 0:
                continue
            datos = bytes(buf[:n])
            muestras = struct.unpack('<%dh' % (len(datos)//2),
                                     datos[:len(datos)//2*2])
            pico = max(abs(m) for m in muestras)/32768.0
            nivel = nivel*0.92 + pico*0.08
            umbral = max(0.12, nivel*1.8); ahora = time.time()
            if pico > umbral and armado and ahora-ultimo > 0.018:
                ultimo = ahora; armado = False
                Clock.schedule_once(lambda dt, t=ahora: self.al_pulso(t))
            elif pico < umbral*0.5:
                armado = True
        rec.stop(); rec.release()

class Inicio(Screen):
    def __init__(self):
        super().__init__(name='inicio')
        lay = BoxLayout(orientation='vertical', padding=[14,14,14,14], spacing=12)
        lay.add_widget(barra('MI JEEP', 34))
        lay.add_widget(barra('Hurricane F - 2200cc', 22))
        lay.add_widget(foto('jeep.jpg'))
        b1 = boton('1 3 4 2\naprende como funciona el motor', (0.88,0.42,0.12), 29)
        b1.bind(on_release=lambda *_: setattr(self.manager,'current','aprender'))
        b2 = boton('PUESTA A PUNTO\nescuchar - RPM - nota - cilindros',
                   (0.18,0.55,0.3), 27)
        b2.bind(on_release=lambda *_: setattr(self.manager,'current','puesta'))
        lay.add_widget(b1); lay.add_widget(b2)
        lay.add_widget(barra('creador: LionelRicardoMendiaRibera', 19))
        self.add_widget(lay)

class Aprender(Screen):
    PASOS = [
        'Este es tu Hurricane F 2200cc, lado izquierdo.\nVentilador al frente, cabina atras.',
        'Los 4 cilindros van en fila: 1-2-3-4\npero NO explotan en ese orden.',
        'Explota el 1  PUM!',
        'Despues el 3  PUM!  (el 1 queda en humo)',
        'Despues el 4  PUM!  (el 3 queda en humo)',
        'Despues el 2  PUM!  (el 4 queda en humo)',
        'Y vuelve al 1. Ese es el orden: 1-3-4-2.',
        'Lo especial de la F: admision arriba en la\nculata, escape abajo en el bloque.',
    ]
    def __init__(self):
        super().__init__(name='aprender'); self.paso = 0
        lay = BoxLayout(orientation='vertical', padding=[14,14,14,14], spacing=10)
        lay.add_widget(barra('1 3 4 2 - COMO FUNCIONA', 27))
        lay.add_widget(foto('motor.jpg'))
        self.luces = Luces(); lay.add_widget(self.luces)
        self.txt = barra(self.PASOS[0], 21); self.txt.height = 92
        lay.add_widget(self.txt)
        sig = boton('SIGUIENTE  >', (0.88,0.42,0.12), 29)
        sig.bind(on_release=self.siguiente); lay.add_widget(sig)
        vol = boton('VOLVER A MI JEEP', (0.35,0.35,0.35), 23); vol.height = 78
        vol.bind(on_release=lambda *_: setattr(self.manager,'current','inicio'))
        lay.add_widget(vol)
        lay.add_widget(barra('creador: LionelRicardoMendiaRibera', 18))
        self.add_widget(lay)
    def siguiente(self, *_):
        self.paso = (self.paso+1) % len(self.PASOS)
        self.txt.text = self.PASOS[self.paso]
        self.luces.apagar()
        mapa = {2:1, 3:3, 4:4, 5:2}
        if self.paso in mapa:
            self.luces.alumbrar(mapa[self.paso], True)

class Puesta(Screen):
    def __init__(self):
        super().__init__(name='puesta')
        self.escucha = Escucha(self.al_pulso)
        self.posicion = 0; self.ultimo = None; self.intervalo = None
        self.rpm = 0; self.pico_rpm = 0; self.total = 0
        self.fallos = {n:0 for n in ORDEN}
        self.mic_activo = False
        lay = BoxLayout(orientation='vertical', padding=[14,14,14,14], spacing=8)
        lay.add_widget(barra('PUESTA A PUNTO', 29))
        lay.add_widget(foto('motor.jpg', alto=290))
        self.luces = Luces(); lay.add_widget(self.luces)
        self.estado = barra('toca ESCUCHAR MOTOR', 22); lay.add_widget(self.estado)
        self.medidor = Medidor(); lay.add_widget(self.medidor)
        self.lectura = barra('-- RPM    nota en vivo: --', 27); lay.add_widget(self.lectura)
        self.pico = barra('nota elegida (pico rapido): --', 21); lay.add_widget(self.pico)
        fila = BoxLayout(orientation='horizontal', spacing=8,
                         size_hint_y=None, height=94)
        self.btn_esc = boton('ESCUCHAR\nMOTOR', (0.88,0.42,0.12), 25)
        self.btn_esc.height = 94
        self.btn_esc.bind(on_release=self.empezar)
        det = boton('DETENER', (0.8,0.14,0.14), 27); det.height = 94
        det.bind(on_release=self.detener)
        fila.add_widget(self.btn_esc); fila.add_widget(det); lay.add_widget(fila)
        self.btn_mic = boton('MICROFONO: DESACTIVADO\ntoca pa activar y dar permiso',
                             (0.45,0.3,0.6), 22); self.btn_mic.height = 88
        self.btn_mic.bind(on_release=self.alternar_mic); lay.add_widget(self.btn_mic)
        sinc = boton('SINCRONIZAR CILINDRO 1', (0.25,0.4,0.7), 21); sinc.height = 70
        sinc.bind(on_release=self.sincronizar); lay.add_widget(sinc)
        lay.add_widget(barra('creador: LionelRicardoMendiaRibera', 18))
        self.add_widget(lay)
    def alternar_mic(self, *_):
        if self.mic_activo:
            self.mic_activo = False
            self.escucha.detener()
            self.btn_mic.text = 'MICROFONO: DESACTIVADO\ntoca pa activar y dar permiso'
            self.btn_mic.background_color = (0.45,0.3,0.6,1)
            self.btn_esc.text = 'ESCUCHAR\nMOTOR'
            self.estado.text = 'microfono desactivado'
            return
        self.estado.text = 'pidiendo permiso de microfono...'
        try:
            from android.permissions import request_permissions, Permission
            def respuesta(permisos, resultados):
                if resultados and all(resultados):
                    self.mic_listo()
                else:
                    self.estado.text = 'permiso DENEGADO: activalo en Ajustes > Pydroid 3 > Permisos'
            request_permissions([Permission.RECORD_AUDIO], respuesta)
        except Exception:
            # Pydroid sin el plugin de permisos no puede pedir microfono.
            # Se revisa si el permiso ya esta dado (plugin instalado).
            try:
                from jnius import autoclass
                PythonActivity = autoclass('org.kivy.android.PythonActivity')
                actividad = PythonActivity.mActivity
                ok = actividad.checkSelfPermission(
                    'android.permission.RECORD_AUDIO') == 0
            except Exception:
                ok = False
            if ok:
                self.mic_listo()
            else:
                self.estado.text = ('Pydroid no tiene permiso de microfono: '
                    'instala "Pydroid permissions plugin" de Play Store '
                    'y dale el microfono')
    def mic_listo(self):
        self.mic_activo = True
        self.btn_mic.text = 'MICROFONO: ACTIVADO\ntoca pa desactivar'
        self.btn_mic.background_color = (0.15,0.6,0.35,1)
        self.estado.text = 'microfono listo, toca ESCUCHAR MOTOR'
    def empezar(self, *_):
        if not self.mic_activo:
            self.estado.text = 'primero toca MICROFONO: ACTIVAR'
            return
        self.posicion = 0; self.ultimo = None; self.intervalo = None
        self.pico_rpm = 0; self.total = 0
        self.fallos = {n:0 for n in ORDEN}; self.luces.apagar()
        self.btn_esc.text = 'ESCUCHANDO\nMOTOR'
        self.estado.text = 'ESCUCHANDO MOTOR...'
        self.escucha.empezar()
    def detener(self, *_):
        self.escucha.detener()
        self.btn_esc.text = 'ESCUCHAR\nMOTOR'
        self.manager.current = 'inicio'
    def sincronizar(self, *_):
        self.posicion = 0; self.total = 0; self.fallos = {n:0 for n in ORDEN}
        self.estado.text = 'sincronizado: el proximo pulso es el 1'
    def al_pulso(self, t):
        if self.ultimo is not None:
            dt = t-self.ultimo
            if self.intervalo is None:
                self.intervalo = dt
            pasos = max(1, int(round(dt/self.intervalo)))
            if pasos > 4:
                pasos = 1
            for k in range(pasos):
                n = ORDEN[self.posicion % 4]; self.total += 1
                if k < pasos-1:
                    self.fallos[n] += 1; self.luces.alumbrar(n, False)
                else:
                    self.luces.alumbrar(n, True)
                self.posicion += 1
            dt_real = dt/pasos
            self.intervalo = self.intervalo*0.7 + dt_real*0.3
            self.rpm = 30.0/dt_real
        else:
            self.luces.alumbrar(ORDEN[self.posicion % 4], True); self.posicion += 1
        self.ultimo = t
        if self.rpm:
            nota, cents, _ = nota_de_rpm(self.rpm)
            self.medidor.rpm = self.rpm; self.medidor.dibujar()
            self.lectura.text = '%d RPM    nota en vivo: %s %+d' % (
                round(self.rpm), nota, cents)
            if self.rpm > self.pico_rpm:
                self.pico_rpm = self.rpm
                self.pico.text = 'nota elegida (pico rapido): %s  a %d RPM' % (
                    nota, round(self.rpm))
            malos = [n for n in ORDEN if self.total > 12 and self.fallos[n] >= 3]
            if malos:
                self.estado.text = 'ERROR EN %d CILINDRO(S): %s no alumbra(n)' % (
                    len(malos), ' y '.join(str(m) for m in malos))
            elif self.total > 12:
                self.estado.text = 'LOS 4 TRABAJANDO  1-3-4-2'
            if self.escucha.demo:
                self.estado.text += '  (DEMO: sin microfono)'

class MiJeep(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(Inicio()); sm.add_widget(Aprender()); sm.add_widget(Puesta())
        return sm

if __name__ == '__main__':
    MiJeep().run()
