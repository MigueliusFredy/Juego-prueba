"""Los tres jefes: los pares de ojos de las ventanas del fondo (naranja, rojo y azul).

Solo UNO esta activo a la vez. Cada turno pasa por estas fases:

    espera  ->  aviso (los ojos parpadean tenues)  ->  activo (los ojos brillan)  ->  espera ...

Esta clase solo lleva la cuenta del tiempo y dibuja los ojos. El EFECTO de cada jefe
(girar la pantalla, invertir controles, ir lento) lo aplica juego.py cuando
'actualizar()' le avisa que un jefe empezo o termino.
"""
import random
from .config import (
    ESPERA_INICIAL_JEFES, ESPERA_ENTRE_JEFES, SEGUNDOS_AVISO_JEFE, SEGUNDOS_ACTIVO_JEFE,
    CUADROS_POR_PULSO, POSICION_JEFES,
)
from .recursos import cargar_imagen


class Jefes:
    TEXTOS = {
        "naranja": "Ojos naranjas: la pantalla gira",
        "rojo": "Ojos rojos: controles invertidos",
        "azul": "Ojos azules: te mueves lento",
    }

    def __init__(self, fps):
        self.fps = fps

        # Cada jefe tiene 5 dibujos: 0 = ojos apagados, 1 a 4 = ojos encendidos
        self.cuadros = {}
        for nombre in POSICION_JEFES:
            dibujos = []
            for i in range(5):
                dibujos.append(cargar_imagen(f"jefe_{nombre}_{i}.png", None, (8, 10, 8), (44, 70)))
            self.cuadros[nombre] = dibujos

        self.reiniciar()

    def reiniciar(self):
        """Apaga a todos y empieza la cuenta de nuevo (se usa al cargar un nivel)."""
        self.actual = None          # nombre del jefe que esta en turno (o None)
        self.fase = "espera"        # espera / aviso / activo
        self.timer = int(ESPERA_INICIAL_JEFES * self.fps)   # cuadros que faltan para la siguiente fase
        self.ultimo = None          # el jefe del turno anterior
        self.reloj = 0              # cuenta de cuadros, para el parpadeo

    def elegir_jefe(self):
        """Elige uno al azar, pero nunca el mismo dos veces seguidas."""
        opciones = []
        for nombre in POSICION_JEFES:
            if nombre != self.ultimo:
                opciones.append(nombre)
        return random.choice(opciones)

    def actualizar(self):
        """Se llama una vez por cuadro. Devuelve una pareja (evento, jefe):
            ("empieza", "rojo")   el jefe acaba de activarse: hay que aplicar su efecto
            ("termina", "rojo")   el jefe acaba de irse: hay que quitar su efecto
            (None, None)          no paso nada especial"""
        self.reloj += 1
        self.timer -= 1
        if self.timer > 0:
            return None, None

        if self.fase == "espera":
            self.actual = self.elegir_jefe()
            self.fase = "aviso"
            self.timer = int(SEGUNDOS_AVISO_JEFE * self.fps)

        elif self.fase == "aviso":
            self.fase = "activo"
            self.timer = int(SEGUNDOS_ACTIVO_JEFE * self.fps)
            return "empieza", self.actual

        elif self.fase == "activo":
            jefe = self.actual
            self.ultimo = jefe
            self.actual = None
            self.fase = "espera"
            minimo = int(ESPERA_ENTRE_JEFES[0] * self.fps)
            maximo = int(ESPERA_ENTRE_JEFES[1] * self.fps)
            self.timer = random.randint(minimo, maximo)
            return "termina", jefe

        return None, None

    def dibujar(self, superficie):
        """Dibujalo justo despues del fondo, antes de las plataformas."""
        for nombre, posicion in POSICION_JEFES.items():
            dibujos = self.cuadros[nombre]
            if nombre != self.actual:
                imagen = dibujos[0]                                  # apagado
            elif self.fase == "aviso":
                if (self.reloj // 6) % 2 == 0:
                    imagen = dibujos[1]                              # parpadea: tenue...
                else:
                    imagen = dibujos[0]                              # ...y apagado
            else:
                ciclo = (2, 3, 4, 3)                                 # pulso de brillo
                imagen = dibujos[ciclo[(self.reloj // CUADROS_POR_PULSO) % 4]]
            superficie.blit(imagen, posicion)

    def texto_aviso(self):
        """Texto para mostrar en pantalla segun el jefe en turno (o None si no hay)."""
        if self.actual is None:
            return None
        return self.TEXTOS[self.actual]
