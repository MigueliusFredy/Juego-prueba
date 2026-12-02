"""El juego: junta el escenario, el jugador, los jefes y la interfaz, y corre el bucle principal.

    Juego().correr()
"""
import random
import pygame
from .config import (
    ANCHO, ALTO, FPS, VELOCIDAD, VELOCIDAD_LENTA, VELOCIDAD_GIRO, GIRO_MINIMO, GIRO_MAXIMO,
    MAX_CORAZONES, REBOTE_DANO, REBOTE_PELIGRO, REBOTE_PISADA, PELIGROS_QUITAN_UN_CORAZON,
    USAR_GAME_OVER,
)
from .niveles import NIVELES, validar_niveles
from .recursos import cargar_sonidos
from .jugador import Jugador
from .jefes import Jefes
from .enemigos import revisar_contacto
from .escenario import Escenario
from .interfaz import Interfaz
from .musica import Musica
from .pantallas import Pantallas, SalirDelJuego

DORADO = (255, 214, 90)
ROJO = (255, 90, 70)


class Juego:
    def __init__(self):
        pygame.init()
        validar_niveles()   # avisa por consola si algun mapa tiene un error

        self.interfaz = Interfaz()
        self.reloj = pygame.time.Clock()
        self.sonidos = cargar_sonidos()
        self.escenario = Escenario()
        self.jugador = Jugador()
        self.jefes = Jefes(FPS)
        self.musica = Musica()                                   # musica de fondo
        self.pantallas = Pantallas(self.interfaz, self.reloj, self.musica)   # menu, intro y final

        self.nivel_actual = 0
        self.volver_menu = False           # True cuando aprietas ESC durante un nivel
        self.partida_terminada = False     # True cuando terminas el ultimo nivel
        self.esperando_continuar = False   # True mientras se ve el cartel "Nivel completo"
        self.jugando = True

        # Efectos de los jefes
        self.controles_invertidos = False  # True = izquierda/derecha y salto invertidos
        self.angulo = 0                    # angulo actual de la pantalla
        self.angulo_objetivo = 0           # angulo al que va a llegar el giro
        self.girando = False               # True mientras la pantalla esta girando

    # ============================================================ niveles
    def cargar_nivel(self, numero):
        self.escenario.cargar(numero)
        self.jugador.reiniciar(self.escenario.posicion_inicio)   # tambien llena los corazones

        self.jefes.reiniciar()
        self.controles_invertidos = False
        self.angulo = 0
        self.angulo_objetivo = 0
        self.girando = False

    def ganar(self):
        self.esperando_continuar = True
        self.musica.bajar()                # la musica baja un poco mientras suena "ganaste"
        self.sonidos["ganaste"].reproducir()

    def continuar_al_siguiente_nivel(self):
        self.esperando_continuar = False
        self.interfaz.ocultar_aviso()
        self.musica.subir()
        if self.nivel_actual == len(NIVELES) - 1:
            self.partida_terminada = True      # era el ultimo nivel: toca el final de la historia
            return
        self.nivel_actual += 1
        self.cargar_nivel(self.nivel_actual)

    # ============================================================== jefes
    def efecto_jefe_empieza(self, nombre):
        self.sonidos[nombre + "_efecto"].reproducir()
        if nombre == "rojo":
            self.controles_invertidos = True
        elif nombre == "azul":
            self.jugador.velocidad = VELOCIDAD_LENTA
        elif nombre == "naranja":
            self.angulo_objetivo = (self.angulo + random.randint(GIRO_MINIMO, GIRO_MAXIMO)) % 360
            self.girando = True

    def efecto_jefe_termina(self, nombre):
        if nombre == "rojo":
            self.controles_invertidos = False
        elif nombre == "azul":
            self.jugador.velocidad = VELOCIDAD
        elif nombre == "naranja":
            self.angulo_objetivo = 0      # la pantalla vuelve a su posicion normal
            self.girando = True

    def girar_pantalla(self):
        """Gira la pantalla poco a poco hasta el angulo elegido por el jefe naranja."""
        if not self.girando:
            return
        falta = (self.angulo_objetivo - self.angulo) % 360
        if falta <= VELOCIDAD_GIRO:
            self.angulo = self.angulo_objetivo
            self.girando = False
        else:
            self.angulo = (self.angulo + VELOCIDAD_GIRO) % 360

    # ========================================================= vida y dano
    def sin_corazones(self):
        """Te quedaste sin corazones: se reinicia el nivel (o sale GAME OVER si lo activaste)."""
        self.sonidos["muerte"].reproducir()
        if USAR_GAME_OVER:
            if self.interfaz.pantalla_game_over(self.sonidos, self.reloj):
                self.nivel_actual = 0
                self.cargar_nivel(self.nivel_actual)
            else:
                self.jugando = False
        else:
            self.cargar_nivel(self.nivel_actual)      # vuelves a empezar con todos los corazones
            self.interfaz.mostrar_aviso("¡Sin corazones! Reinicias el nivel", ROJO, 100)

    def recibir_dano(self, motivo, desde_x=None, rebote=REBOTE_DANO):
        """Pierdes UN corazon. Quedas invulnerable un rato y sales rebotado.
        desde_x = posicion x de lo que te golpeo (para empujarte al lado contrario)."""
        if self.jugador.recibir_golpe(desde_x, rebote):
            self.sin_corazones()
            return
        self.sonidos["dano"].reproducir()
        self.interfaz.mostrar_aviso(f"{motivo}   Corazones: {self.jugador.corazones}", ROJO, 70)

    def peligro(self, motivo):
        """Pinchos: segun config.py quitan un corazon o reinician el nivel."""
        if self.jugador.esta_invulnerable():
            return
        if PELIGROS_QUITAN_UN_CORAZON:
            self.recibir_dano(motivo, None, REBOTE_PELIGRO)
        else:
            self.sin_corazones()

    # =========================================================== revisiones
    def revisar_enemigos(self):
        jugador = self.jugador
        resultado, enemigo = revisar_contacto(
            self.escenario.enemigos, jugador.rect, jugador.velocidad_y, jugador.esta_invulnerable())
        if resultado == "dano":
            self.recibir_dano("¡Te atraparon!", enemigo.rect.centerx)
        elif resultado == "pisa":
            jugador.velocidad_y = REBOTE_PISADA

    def revisar_objetos(self):
        """Recoger llaves y corazones extra."""
        escenario, jugador = self.escenario, self.jugador

        if escenario.recoger_llaves(jugador.rect):
            if escenario.llaves_recogidas == escenario.llaves_necesarias:
                self.sonidos["desbloqueo"].reproducir()
                self.interfaz.mostrar_aviso("¡Bandera desbloqueada!", DORADO, 120)
            else:
                self.sonidos["llave"].reproducir()
                self.interfaz.mostrar_aviso(
                    f"¡Llave! {escenario.llaves_recogidas}/{escenario.llaves_necesarias}", DORADO, 80)

        if escenario.recoger_corazon(jugador.rect, jugador.corazones < MAX_CORAZONES):
            jugador.ganar_corazon()
            self.sonidos["corazon"].reproducir()
            self.interfaz.mostrar_aviso("¡Corazón extra!", (255, 120, 140), 80)

    def revisar_meta(self):
        """La bandera solo termina el nivel si ya tienes todas las llaves."""
        escenario = self.escenario
        if not escenario.toca_meta(self.jugador.rect):
            return
        if escenario.bandera_abierta():
            self.ganar()
        else:
            faltan = escenario.llaves_necesarias - escenario.llaves_recogidas
            if faltan == 1:
                texto = "Bandera bloqueada: te falta 1 llave"
            else:
                texto = f"Bandera bloqueada: te faltan {faltan} llaves"
            self.interfaz.mostrar_aviso(texto, DORADO, 10)

    # ============================================================== bucle
    def actualizar(self):
        """Todo lo que pasa en un cuadro del juego (si no estas en el cartel de nivel completo)."""
        escenario, jugador = self.escenario, self.jugador

        if jugador.invulnerable > 0:
            jugador.invulnerable -= 1
        escenario.actualizar(jugador)          # plataformas moviles y que desaparecen
        jugador.mover(pygame.key.get_pressed(), escenario.solidos(),
                      escenario.ancho_mapa, self.controles_invertidos)
        self.revisar_objetos()
        if escenario.toca_pinchos(jugador.rect):
            self.peligro("¡Pinchos!")
        if escenario.toca_lava(jugador.rect):
            self.sin_corazones()               # la lava reinicia el nivel de una vez
        self.girar_pantalla()
        evento, jefe = self.jefes.actualizar()     # a veces avisa que un jefe empezo o termino
        if evento == "empieza":
            self.efecto_jefe_empieza(jefe)
        elif evento == "termina":
            self.efecto_jefe_termina(jefe)
        escenario.actualizar_enemigos(jugador)
        self.revisar_enemigos()
        self.revisar_meta()
        jugador.actualizar_estado()

    def dibujar(self):
        escenario, jugador, mundo = self.escenario, self.jugador, self.interfaz.mundo
        # La camara sigue al jugador sin salirse del mapa
        cam_x = max(0, min(jugador.rect.centerx - ANCHO // 2, escenario.ancho_mapa - ANCHO))
        cam_y = max(0, min(jugador.rect.centery - ALTO // 2, escenario.alto_mapa - ALTO))

        escenario.dibujar_fondo(mundo)
        self.jefes.dibujar(mundo)
        escenario.dibujar(mundo, cam_x, cam_y)
        jugador.dibujar(mundo, cam_x, cam_y, self.controles_invertidos)
        self.interfaz.dibujar(self)

    def manejar_evento(self, evento):
        if evento.type == pygame.QUIT:
            self.jugando = False
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_F4:
                self.interfaz.alternar_pantalla_completa()
            if evento.key == pygame.K_m:
                self.musica.alternar_silencio()
            if evento.key == pygame.K_ESCAPE:
                self.volver_menu = True            # vuelve al menu principal
            if self.esperando_continuar:
                if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.continuar_al_siguiente_nivel()
            elif evento.key == pygame.K_r:
                self.cargar_nivel(self.nivel_actual)      # reiniciar nivel

    def jugar_partida(self):
        """Una partida completa: desde el nivel 1 hasta terminar, o hasta que aprietes ESC."""
        self.nivel_actual = 0
        self.esperando_continuar = False
        self.volver_menu = False
        self.partida_terminada = False
        self.interfaz.ocultar_aviso()
        self.musica.poner("juego")
        self.cargar_nivel(self.nivel_actual)

        while self.jugando and not self.volver_menu and not self.partida_terminada:
            self.reloj.tick(FPS)
            for evento in pygame.event.get():
                self.manejar_evento(evento)

            self.interfaz.actualizar()
            if not self.esperando_continuar:
                self.actualizar()
            self.dibujar()

    def correr(self):
        """Menu -> introduccion -> niveles -> final -> menu ..."""
        try:
            while self.jugando:
                if self.pantallas.menu() == "salir":
                    break
                self.pantallas.intro()
                self.jugar_partida()
                if self.jugando and self.partida_terminada:
                    self.pantallas.final()
        except SalirDelJuego:
            pass
        pygame.quit()
