"""
Genera efectos de sonido cortos (sin necesitar ningun programa de audio).
Uso (desde la carpeta del proyecto):  python herramientas/generar_sonidos.py
Crea en recursos/sonidos:

    llave.wav        al recoger una llave
    corazon.wav      al recoger un corazon extra
    dano.wav         cuando un enemigo (o un peligro) te quita un corazon
    desbloqueo.wav   cuando consigues la ultima llave y la bandera se abre

Si quieres otros sonidos, reemplaza los archivos con el mismo nombre (wav, ogg o mp3).
"""
import math
import os
import random
import struct
import wave

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA = os.path.join(RAIZ, "recursos", "sonidos")
os.makedirs(CARPETA, exist_ok=True)
TASA = 44100


def tono(frecuencia, segundos, volumen=0.5, forma="seno", caida=6.0, vibrato=0.0):
    """Una nota con volumen que se apaga suavemente. forma: seno / cuadrada / ruido."""
    muestras = []
    n = int(TASA * segundos)
    fase = 0.0
    for i in range(n):
        t = i / TASA
        f = frecuencia * (1 + vibrato * math.sin(t * 40))
        fase += 2 * math.pi * f / TASA
        if forma == "cuadrada":
            v = 1.0 if math.sin(fase) >= 0 else -1.0
            v *= 0.6
        elif forma == "ruido":
            v = random.uniform(-1, 1)
        else:
            v = math.sin(fase) + 0.35 * math.sin(2 * fase)     # un poco de brillo metalico
        ataque = min(1.0, i / (TASA * 0.004))                  # evita el "clic" al empezar
        envolvente = ataque * math.exp(-caida * t / segundos)
        muestras.append(v * volumen * envolvente)
    return muestras


def deslizar(f0, f1, segundos, volumen=0.5, forma="cuadrada"):
    """Una nota cuyo tono sube o baja de f0 a f1."""
    muestras = []
    n = int(TASA * segundos)
    fase = 0.0
    for i in range(n):
        t = i / n
        f = f0 + (f1 - f0) * t
        fase += 2 * math.pi * f / TASA
        v = (1.0 if math.sin(fase) >= 0 else -1.0) * 0.6 if forma == "cuadrada" else math.sin(fase)
        muestras.append(v * volumen * min(1.0, i / (TASA * 0.004)) * (1 - t) ** 1.5)
    return muestras


def unir(*partes):
    salida = []
    for p in partes:
        salida.extend(p)
    return salida


def mezclar(*partes):
    n = max(len(p) for p in partes)
    return [sum(p[i] for p in partes if i < len(p)) for i in range(n)]


def silencio(segundos):
    return [0.0] * int(TASA * segundos)


def guardar(nombre, muestras):
    pico = max(1e-6, max(abs(m) for m in muestras))
    escala = min(1.0, 0.85 / pico)
    datos = b"".join(struct.pack("<h", int(max(-1, min(1, m * escala)) * 32767)) for m in muestras)
    with wave.open(os.path.join(CARPETA, nombre), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TASA)
        w.writeframes(datos)
    print("creado:", nombre)



def generar():
    random.seed(3)

    # llave: dos notas brillantes, como metal dorado
    guardar("llave.wav", unir(tono(1175, 0.07, 0.5, caida=3), tono(1760, 0.22, 0.5, caida=5)))

    # corazon: arpegio ascendente alegre
    guardar("corazon.wav", unir(tono(523, 0.07, 0.45, caida=2), tono(659, 0.07, 0.45, caida=2),
                                tono(784, 0.07, 0.45, caida=2), tono(1047, 0.25, 0.5, caida=5)))

    # dano: golpe grave que cae + un soplido de ruido
    guardar("dano.wav", mezclar(deslizar(330, 90, 0.28, 0.6),
                                tono(0, 0.12, 0.35, forma="ruido", caida=9)))

    # desbloqueo: acorde que sube, con "clic" de cerradura al principio
    clic = mezclar(tono(0, 0.03, 0.5, forma="ruido", caida=8), tono(220, 0.05, 0.3, caida=8))
    acorde = mezclar(tono(523, 0.55, 0.35, caida=3.5), tono(659, 0.55, 0.3, caida=3.5),
                     tono(784, 0.55, 0.3, caida=3.5), tono(1047, 0.55, 0.25, caida=3.5))
    guardar("desbloqueo.wav", unir(clic, silencio(0.05), tono(784, 0.09, 0.4, caida=2), acorde))

    print("\nListo.")



if __name__ == "__main__":
    generar()
