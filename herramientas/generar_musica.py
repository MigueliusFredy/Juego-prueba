"""
Genera musica GENERICA de relleno (sin necesitar ningun programa de audio).
Uso (desde la carpeta del proyecto):  python herramientas/generar_musica.py
Crea en recursos/sonidos (tarda unos segundos):

    musica_menu.wav     menu e introduccion (misteriosa)
    musica_juego.wav    durante los niveles (ritmo de aventura)
    musica_final.wav    final del juego (esperanzadora)

Son bucles: al terminar vuelven a empezar sin cortes.
Para poner TU musica, copia tu archivo (.mp3, .ogg o .wav) a recursos/sonidos con el
mismo nombre (por ejemplo musica_juego.mp3). El .mp3 tiene prioridad sobre el .wav.
"""
import math
import os
import random
import wave
from array import array

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA = os.path.join(RAIZ, "recursos", "sonidos")
os.makedirs(CARPETA, exist_ok=True)
TASA = 22050


def midi(n):
    """Numero de nota MIDI -> frecuencia en Hz (69 = La4 = 440 Hz)."""
    return 440.0 * 2 ** ((n - 69) / 12)


def onda(forma, fase):
    if forma == "suave":
        return math.sin(fase) + 0.15 * math.sin(3 * fase)
    if forma == "triangulo":
        return math.sin(fase) - math.sin(3 * fase) / 9 + math.sin(5 * fase) / 25
    if forma == "cuadrada":
        return 0.8 * (math.sin(fase) + math.sin(3 * fase) / 3 + math.sin(5 * fase) / 5)
    if forma == "campana":
        return math.sin(fase) + 0.5 * math.sin(2.76 * fase) + 0.25 * math.sin(5.4 * fase)
    return math.sin(fase) + 0.3 * math.sin(2 * fase)      # seno con un poco de brillo


class Pista:
    """Una pista de audio en memoria. Todo lo que se pasa del final vuelve a entrar por el
    principio, asi el bucle suena continuo."""

    def __init__(self, segundos):
        self.n = int(TASA * segundos)
        self.datos = [0.0] * self.n

    def nota(self, inicio, dur, frecuencia, volumen, forma="seno",
             ataque=0.01, caida=3.0, relajo=0.0):
        """inicio y dur en segundos. caida = que tan rapido se apaga (0 = se sostiene).
        relajo = segundos de apagado suave al final (para notas largas tipo pad)."""
        n_notas = int((dur + relajo) * TASA)
        i0 = int(inicio * TASA)
        paso = 2 * math.pi * frecuencia / TASA
        datos, total = self.datos, self.n
        for k in range(n_notas):
            t = k / TASA
            env = min(1.0, t / ataque) * math.exp(-caida * t)
            if relajo and t > dur:
                env *= max(0.0, 1 - (t - dur) / relajo)
            datos[(i0 + k) % total] += onda(forma, paso * k) * volumen * env

    def bombo(self, inicio, volumen=0.5):
        i0 = int(inicio * TASA)
        fase = 0.0
        for k in range(int(0.22 * TASA)):
            t = k / TASA
            fase += 2 * math.pi * (45 + 90 * math.exp(-t * 28)) / TASA
            self.datos[(i0 + k) % self.n] += math.sin(fase) * volumen * math.exp(-t * 16)

    def caja(self, inicio, volumen=0.25):
        i0 = int(inicio * TASA)
        for k in range(int(0.16 * TASA)):
            t = k / TASA
            v = random.uniform(-1, 1) * 0.7 + math.sin(2 * math.pi * 190 * t) * 0.5
            self.datos[(i0 + k) % self.n] += v * volumen * math.exp(-t * 28)

    def platillo(self, inicio, volumen=0.06):
        i0 = int(inicio * TASA)
        anterior = 0.0
        for k in range(int(0.05 * TASA)):
            t = k / TASA
            r = random.uniform(-1, 1)
            self.datos[(i0 + k) % self.n] += (r - anterior) * volumen * math.exp(-t * 70)
            anterior = r

    def guardar(self, nombre):
        pico = max(max(self.datos), -min(self.datos)) or 1.0
        escala = 0.85 / pico
        muestras = array("h", (int(max(-1.0, min(1.0, v * escala)) * 32767) for v in self.datos))
        ruta = os.path.join(CARPETA, nombre + ".wav")
        with wave.open(ruta, "wb") as archivo:
            archivo.setnchannels(1)
            archivo.setsampwidth(2)
            archivo.setframerate(TASA)
            archivo.writeframes(muestras.tobytes())
        print(f"  {ruta}  ({self.n / TASA:.0f} segundos)")


# ====================================================================== juego
def musica_juego():
    """Ritmo de aventura en La menor, 112 bpm, 16 compases."""
    bpm = 112
    tiempo = 60 / bpm
    compas = 4 * tiempo
    p = Pista(16 * compas)

    # (nota grave, acorde)          Am            F             C             E
    acordes = [(45, [57, 60, 64]), (41, [53, 57, 60]), (48, [55, 60, 64]), (40, [56, 59, 64])]
    melodia = [   # (nota, duracion en tiempos) para cada acorde de la frase
        [(69, 1), (72, 1), (76, 2)],
        [(74, 1.5), (72, 0.5), (69, 2)],
        [(72, 1), (76, 1), (79, 2)],
        [(76, 1), (74, 1), (71, 1), (68, 1)],
    ]
    patron_arpegio = [0, 1, 2, 3, 2, 1, 2, 1]

    for c in range(16):
        ciclo, i = divmod(c, 4)
        bajo, triada = acordes[i]
        t0 = c * compas

        for nota_pad in triada:                                   # colchon suave
            p.nota(t0, compas, midi(nota_pad), 0.045, "suave", ataque=0.3, caida=0, relajo=0.4)

        notas_arp = [midi(n + 12) for n in triada] + [midi(triada[0] + 24)]
        for j, idx in enumerate(patron_arpegio):                  # arpegio
            p.nota(t0 + j * tiempo / 2, tiempo, notas_arp[idx], 0.09, "triangulo", 0.005, 5.0)

        for j in (0, 3, 4, 7):                                    # bajo
            p.nota(t0 + j * tiempo / 2, tiempo * 0.9, midi(bajo), 0.26, "seno", 0.01, 2.2)

        p.bombo(t0, 0.5)                                          # bateria
        p.bombo(t0 + 2 * tiempo, 0.45)
        if ciclo >= 1:
            p.caja(t0 + tiempo, 0.22)
            p.caja(t0 + 3 * tiempo, 0.22)
        for j in range(8):
            if j % 2 == 1:
                p.platillo(t0 + j * tiempo / 2)

        if ciclo in (1, 3):                                       # melodia
            pos = 0.0
            for nota, dur in melodia[i]:
                p.nota(t0 + pos * tiempo, dur * tiempo, midi(nota), 0.13, "triangulo", 0.02, 1.4)
                pos += dur
    p.guardar("musica_juego")


# ======================================================================= menu
def musica_menu():
    """Misteriosa, lenta, con campanas sueltas, 60 bpm, 8 compases."""
    tiempo = 1.0
    compas = 4 * tiempo
    p = Pista(8 * compas)

    p.nota(0, 8 * compas, midi(45), 0.12, "seno", ataque=2.0, caida=0)     # zumbido grave
    acordes = [[57, 60, 64], [57, 60, 64], [53, 57, 60], [53, 57, 60],
               [57, 62, 65], [57, 62, 65], [56, 59, 64], [56, 59, 64]]
    for c, triada in enumerate(acordes):
        if c % 2 == 0:
            for n in triada:
                p.nota(c * compas, 2 * compas, midi(n), 0.05, "suave", 1.2, 0, 1.2)
        p.bombo(c * compas, 0.22)                                          # latido lejano
        p.bombo(c * compas + 0.35 * tiempo, 0.12)

    campanas = [(0, 0, 76), (0, 2.5, 72), (1, 1, 69), (2, 0, 77), (2, 3, 72),
                (3, 1.5, 69), (4, 0, 74), (4, 2, 77), (5, 1, 81), (6, 0, 76),
                (6, 2, 71), (7, 1, 68), (7, 3, 76)]
    for compas_n, pos, nota in campanas:
        p.nota(compas_n * compas + pos * tiempo, 2.0, midi(nota), 0.10, "campana", 0.003, 1.6)
    p.guardar("musica_menu")


# ====================================================================== final
def musica_final():
    """Calida y esperanzadora en Do mayor, 76 bpm, 8 compases."""
    tiempo = 60 / 76
    compas = 4 * tiempo
    p = Pista(8 * compas)

    acordes = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [57, 60, 64]), (41, [57, 60, 65])]
    melodia = [
        [(79, 2), (76, 1), (72, 1)],
        [(74, 2), (71, 2)],
        [(72, 1), (76, 1), (81, 2)],
        [(77, 2), (72, 2)],
    ]
    for c in range(8):
        i = c % 4
        bajo, triada = acordes[i]
        t0 = c * compas
        for n in triada:
            p.nota(t0, compas, midi(n), 0.06, "suave", 0.5, 0, 0.6)
        p.nota(t0, compas, midi(bajo), 0.22, "seno", 0.05, 0.6)
        for j in range(8):
            n = triada[[0, 1, 2, 1, 2, 1, 2, 1][j]] + 12
            p.nota(t0 + j * tiempo / 2, tiempo, midi(n), 0.08, "campana", 0.005, 3.0)
        if c >= 2:
            pos = 0.0
            for nota, dur in melodia[i]:
                p.nota(t0 + pos * tiempo, dur * tiempo, midi(nota), 0.12, "triangulo", 0.03, 1.0)
                pos += dur
    p.guardar("musica_final")


if __name__ == "__main__":
    random.seed(7)
    print("Generando musica en", CARPETA)
    musica_menu()
    musica_juego()
    musica_final()
    print("Listo. Reemplaza cualquiera con tu musica usando el mismo nombre.")
