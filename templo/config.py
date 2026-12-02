"""Ajustes del juego (puedes cambiarlos). Todo lo que se ajusta a mano vive aqui."""
import math

# ---------- Pantalla ----------
ANCHO = 800
ALTO = 600
FPS = 60
TITULO_VENTANA = "El Templo Maldito"
TAM_TILE = 32

# ---------- Jugador ----------
VELOCIDAD = 4          # que tan rapido camina el jugador
FUERZA_SALTO = -11.5   # que tan alto salta (negativo = hacia arriba)
GRAVEDAD = 0.55        # que tan rapido cae (tambien la usan los enemigos)

# --- Corazones (vida) ---
# Los corazones son POR NIVEL: cada vez que empiezas o reinicias un nivel vuelves a tener
# CORAZONES_POR_NIVEL. Un enemigo te quita 1; solo cuando llegas a 0 se reinicia el nivel.
CORAZONES_POR_NIVEL = 3
MAX_CORAZONES = 5            # tope de corazones (los corazones extra 'C' suben hasta aqui)
SEGUNDOS_INVULNERABLE = 1.5  # tiempo que no te pueden hacer dano despues de un golpe (parpadeas)
EMPUJE_ENEMIGO = 6           # que tan fuerte te lanza hacia atras un enemigo (pixeles por cuadro)
REBOTE_DANO = -8             # impulso hacia arriba al recibir un golpe de enemigo
REBOTE_PELIGRO = -10         # impulso hacia arriba al caer en pinchos (para sacarte de ahi)
# True  = los pinchos solo te quitan 1 corazon (y te rebotan hacia arriba).
# False = los pinchos reinician el nivel de una vez. (La lava siempre reinicia el nivel.)
PELIGROS_QUITAN_UN_CORAZON = True
# True = al quedarte sin corazones sale la pantalla GAME OVER (y vuelves al nivel 1).
# False = solo se reinicia el nivel actual con todos los corazones.
USAR_GAME_OVER = False

# --- Llaves ---
# Cada nivel tiene llaves ('K' en el mapa). La bandera esta bloqueada hasta tener todas.
RADIO_LLAVE = 30             # a que distancia (pixeles) recoges una llave o un corazon extra

# ---------- Escenario ----------
GROSOR_PLATAFORMA = 12 # alto de las plataformas delgadas ('=', 'h', 'v', 'f', 'a')

# --- Plataformas moviles ('h' y 'v') ---
VELOCIDAD_MOVIL = 1.5  # pixeles por cuadro
RECORRIDO_H = 128      # cuanto avanza una 'h' hacia la derecha (pixeles)
RECORRIDO_V = 96       # cuanto sube una 'v' (pixeles)

# --- Plataformas que desaparecen ('f' y 'a') ---
SEGUNDOS_FRAGIL = 1.3        # 'f': cuanto aguanta con el jugador encima
SEGUNDOS_AVISO_AZAR = 0.8    # 'a': tiempo que parpadea antes de desaparecer
SEGUNDOS_OCULTA = 2.5        # tiempo que estan desaparecidas antes de volver
ESPERA_AZAR = (2, 6)         # 'a': desaparece cada tanto (segundos al azar entre estos dos)
TINTE_FRAGIL = (70, 25, 10)  # color que se suma a la losa 'f' para distinguirla (rojizo)
TINTE_AZAR = (45, 20, 80)    # color que se suma a la losa 'a' (morado)

# --- Pinchos del suelo ---
ALTURA_PUAS = 16       # alto de los pinchos cuando ya salieron
SUBIDA_PUAS = 2        # pixeles por cuadro que tardan en salir
UMBRAL_PUAS = 24       # cuantos pixeles debes elevarte del piso para que salgan

# ---------- Enemigos ----------
VEL_GUARDIAN = 1.2          # guardian: pixeles por cuadro
PISAR_GUARDIAN = True       # True = puedes matar al guardian saltando sobre el
REBOTE_PISADA = -8          # impulso hacia arriba al pisar a un guardian

AMPLITUD_X = 96             # murcielago: cuanto se mueve de lado (pixeles)
AMPLITUD_Y = 20             # murcielago: cuanto sube y baja (pixeles)

RADIO_DESPERTAR = 200       # sombra: a esta distancia se despierta
RADIO_OLVIDAR = 340         # sombra: si te alejas mas que esto, se rinde y vuelve a su sitio
VEL_SOMBRA = 1.1            # sombra: velocidad persiguiendote
VEL_SOMBRA_VOLVER = 0.8     # sombra: velocidad al volver a su lugar

# ---------- Jefes de las ventanas del fondo (ojos naranjas, rojos y azules) ----------
# Solo UNO esta activo a la vez: espera -> aviso (ojos tenues parpadean) -> activo -> espera ...
ESPERA_INICIAL_JEFES = 4.0         # segundos tranquilos al empezar el nivel
ESPERA_ENTRE_JEFES = (4.0, 7.0)    # pausa al azar entre un jefe y el siguiente (segundos)
SEGUNDOS_AVISO_JEFE = 1.5          # ojos tenues antes de activarse
SEGUNDOS_ACTIVO_JEFE = 8.0         # cuanto dura el efecto
CUADROS_POR_PULSO = 8              # velocidad del brillo de los ojos

# Posicion (esquina superior izquierda) de cada ventana en el fondo de 800x600
POSICION_JEFES = {
    "naranja": (159, 248),    # vision: gira la pantalla
    "rojo":    (378, 248),    # invierte los controles
    "azul":    (598, 249),    # personaje lento
}
VELOCIDAD_LENTA = max(1, VELOCIDAD // 2)   # velocidad del jugador con el jefe azul activo

# --- Giro de pantalla (jefe naranja) ---
VELOCIDAD_GIRO = 4.0   # grados por cuadro mientras la pantalla esta girando
GIRO_MINIMO = 60       # el giro aleatorio sera de al menos estos grados...
GIRO_MAXIMO = 300      # ...y como maximo estos
VER_TODO_AL_GIRAR = True   # True = ventana cuadrada para que al girar no se corte nada

# ---------- Valores calculados (no hace falta tocarlos) ----------
FRAMES_FRAGIL = int(SEGUNDOS_FRAGIL * FPS)
FRAMES_AVISO_AZAR = int(SEGUNDOS_AVISO_AZAR * FPS)
FRAMES_OCULTA = int(SEGUNDOS_OCULTA * FPS)
FRAMES_INVULNERABLE = int(SEGUNDOS_INVULNERABLE * FPS)

# El nivel mide 800x600. Al girar puede ocupar hasta su diagonal (1000 px),
# asi que se dibuja en un lienzo cuadrado de ese tamano para que no se corte.
DIAGONAL = math.ceil(math.hypot(ANCHO, ALTO))
if VER_TODO_AL_GIRAR:
    LIENZO_ANCHO = LIENZO_ALTO = DIAGONAL
    RESOLUCION_VENTANA = (900, 900)
else:
    LIENZO_ANCHO, LIENZO_ALTO = ANCHO, ALTO
    RESOLUCION_VENTANA = (1280, 720)
