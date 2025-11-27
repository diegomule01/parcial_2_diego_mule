import pygame
import sys, csv
from palas import Pala
from pelotas import Pelota
from funciones import * 

# Inicializar Pygame
pygame.init()

# Definir Colores 
NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)

# configuracion de pantalla
ANCHO = 800
ALTO = 600
PANTALLA = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Ping Pong")

#carga de sonido
SONIDO_GOLPE = pygame.mixer.Sound('sonidos/golpe_pala.wav')

# Estados de Juego
ESTADO_MENU = 0
ESTADO_JUGANDO = 1
ESTADO_RANKING = 2

ACCION_SALIR = -1
ACCION_SONIDO = -2

# Estado inicial del juego
estado_juego = ESTADO_MENU

# Fuente para el menú
FUENTE_MENU = pygame.font.Font(None, 60)

# Límite de Goles
PUNTUACION_MAXIMA = 10 

# Variables de Puntuación
puntuacion_a = 0
puntuacion_b = 0

sonido_activo = True

# Configurar Fuente para texto
FUENTE = pygame.font.Font(None, 74) 

NOMBRE_ARCHIVO_RANKING = 'ranking.csv' 
MAX_RANKING = 5
RANKING = []

# Control de Velocidad/FPS
RELOJ = pygame.time.Clock()
FPS = 60

# Velocidad Inicial de Referencia
VELOCIDAD_INICIAL_X = 3 
VELOCIDAD_INICIAL_Y = 3

def cargar_ranking():
    """Lee los datos del ranking desde el archivo CSV."""
    ranking = [] 
    try:
        with open("ranking.csv", "r", newline='') as file:
            reader = csv.reader(file)
            for row in reader:
                if len(row) == 2:
                    ranking.append([row[0], int(row[1])]) 
        # Ordenar al cargar 
        ranking.sort(key = lambda x: x[1], reverse = True)
        
    except FileNotFoundError: 
        pass 
    return ranking

def guardar_ranking(ranking_actual):
    """Guarda los datos del ranking en el archivo CSV."""

    with open(NOMBRE_ARCHIVO_RANKING, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerows(ranking_actual)


def actualizar_ranking(ganador, puntos_ganador):
    """Carga, actualiza, ordena, limita y guarda el ranking."""
    
    ranking_actual = cargar_ranking()
    
    #Preguntar por el nombre del ganador 
    nombre = input(f"¡{ganador} ganó con {puntos_ganador} puntos! Ingresa tu nombre: ")
    if not nombre:
        nombre = ganador

    #Añadir la nueva entrada
    ranking_actual.append((nombre, puntos_ganador))
    
    # Ordenar por puntuación (descendente)
    ranking_actual.sort(key=lambda x: x[1], reverse=True)
    
    #Limitar el ranking al Top 5
    ranking_actual[:] = ranking_actual[:MAX_RANKING]
    
    # Guardar la nueva lista
    guardar_ranking(ranking_actual)
    
    return ranking_actual # Devuelve la lista actualizada para dibujarla

# Crear las palas y la pelota
ANCHO_PALA = 10
ALTO_PALA = 100
RADIO_PELOTA = 10


pala_a = Pala(BLANCO, ANCHO_PALA, ALTO_PALA, 50, ALTO // 2 - ALTO_PALA // 2, ALTO)
pala_b = Pala(BLANCO, ANCHO_PALA, ALTO_PALA, ANCHO - 60, ALTO // 2 - ALTO_PALA // 2, ALTO)
pelota = Pelota(BLANCO, RADIO_PELOTA, ANCHO, ALTO)

# Función de Reinicio de Partido 
def reiniciar_partido(pelota, pala_a, pala_b):
    
    puntuacion_a = 0
    puntuacion_b = 0
    
    pelota.x = ANCHO // 2
    pelota.y = ALTO // 2
    pelota.vel_x = VELOCIDAD_INICIAL_X * -1 
    pelota.vel_y = VELOCIDAD_INICIAL_Y
    
    pala_a.y = ALTO // 2 - ALTO_PALA // 2
    pala_b.y = ALTO // 2 - ALTO_PALA // 2

    return puntuacion_a, puntuacion_b

puntuacion_a, puntuacion_b = reiniciar_partido(pelota, pala_a, pala_b)

opciones_menu = [
    ("COMENZAR JUEGO", ESTADO_JUGANDO),
    ("RANKING TOP 5", ESTADO_RANKING),
    ("SALIR", -1) 
]

def dibujar_menu(superficie, opciones_menu):
    """Dibuja el menú y devuelve los rectángulos de los botones."""
    titulo = FUENTE.render("PING PONG", 1, BLANCO)
    superficie.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 80))
    Y_INICIO = 250
    ESPACIO_ENTRE_BOTONES = 100 

    rectangulos = []

    for indice, (texto, estado_destino) in enumerate(opciones_menu):
        
        y_pos = Y_INICIO + (indice * ESPACIO_ENTRE_BOTONES)
        
        # Renderizar, obtener Rect y dibujar
        render = FUENTE_MENU.render(texto, 1, BLANCO)
        rect = render.get_rect(center=(ANCHO // 2, y_pos))
        superficie.blit(render, rect)
        
        # Guardar el rectángulo y su estado de destino
        rectangulos.append((rect, estado_destino))
        
    return rectangulos

def dibujar_ranking(superficie, ranking_data):
    """Dibuja la lista del ranking en la pantalla."""
    
    # Dibuja el Ranking Top 5
    titulo = FUENTE.render("RANKING TOP 5", 1, BLANCO)
    superficie.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 80))

    FUENTE_RANKING = pygame.font.Font(None, 45)
    
    y_offset = 180
    
    if not ranking_data:
        vacio = FUENTE_RANKING.render("Aún no hay ganadores. ¡Juega para empezar!", 1, (150, 150, 150))
        superficie.blit(vacio, (ANCHO // 2 - vacio.get_width() // 2, y_offset + 50))

    for i, (nombre, puntos) in enumerate(ranking_data):
        nombre_str = nombre[0] if isinstance(nombre, list) or isinstance(nombre, tuple) else nombre
        
        texto_entrada = FUENTE_RANKING.render(f"#{i+1}: {nombre_str} - {puntos} puntos", 1, BLANCO)
        
        superficie.blit(texto_entrada, (ANCHO // 2 - texto_entrada.get_width() // 2, y_offset))
        y_offset += 50
    
    # Instrucción para regresar
    regresar = FUENTE_RANKING.render("Presiona ESC para volver al menú", 1, (200, 200, 200))
    superficie.blit(regresar, (ANCHO // 2 - regresar.get_width() // 2, ALTO - 50))


# Inicialización del Ranking 
ranking_ganadores = cargar_ranking()
rectangulos_menu = [] # Inicializamos aquí

# Bucle principal
jugando = True
while jugando:
    texto_sonido = "SONIDO: ON" if sonido_activo else "SONIDO: OFF"
    
    opciones_menu = [
        ("COMENZAR JUEGO", ESTADO_JUGANDO),
        ("RANKING TOP 5", ESTADO_RANKING),
        (texto_sonido, ACCION_SONIDO), 
        ("SALIR", ACCION_SALIR) 
    ]

        #MANEJO DE EVENTOS 
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            jugando = False

        # Manejo de Clics del Mouse 
        if estado_juego == ESTADO_MENU and evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1: # Clic izquierdo
                mouse_pos = evento.pos
                
                for rect, estado_destino in rectangulos_menu:
                    if rect.collidepoint(mouse_pos):
                        if estado_destino == ACCION_SALIR:
                            jugando = False # Opción salir
                        elif estado_destino == ACCION_SONIDO:
                            sonido_activo = not sonido_activo
                        else:
                            estado_juego = estado_destino
                            if estado_juego == ESTADO_JUGANDO:
                                # Reiniciar el juego si se comienza
                                puntuacion_a, puntuacion_b = reiniciar_partido(pelota, pala_a, pala_b)
                            if estado_juego == ESTADO_RANKING:
                                # Recargar el ranking para mostrar los últimos datos
                                ranking_ganadores = cargar_ranking()
                        break 
    
    # Obtener el estado de las teclas para movimiento continuo 
    teclas = pygame.key.get_pressed()
    
    #logica del juego/estado
    
    if estado_juego == ESTADO_JUGANDO:
        # Lógica de movimiento de las palas
        if teclas[pygame.K_w]:
            pala_a.mover_arriba()
        if teclas[pygame.K_s]:
            pala_a.mover_abajo()
        if teclas[pygame.K_UP]:
            pala_b.mover_arriba()
        if teclas[pygame.K_DOWN]:
            pala_b.mover_abajo()

        #  Actualiza la posición de la pelota
        pelota.update()
        
        # Colisión con las palas 
        if verificar_colision(pelota, pala_a):
            if pelota.vel_x < 0:
                if SONIDO_GOLPE and sonido_activo: 
                    SONIDO_GOLPE.play()
                pelota.vel_x *= -1.05
                pelota.vel_y *= 1.05 
                pelota.x = pala_a.x + pala_a.ancho + pelota.radio
        elif verificar_colision(pelota, pala_b):
            if pelota.vel_x > 0:
                if SONIDO_GOLPE and sonido_activo: 
                    SONIDO_GOLPE.play()
                pelota.vel_x *= -1.05
                pelota.vel_y *= 1.05 
                pelota.x = pala_b.x - pelota.radio
        
        #  Punto anotado y Comprobación de Máximo
        ganador_actual = None
        if pelota.x + pelota.radio < 0:
            puntuacion_b += 1 
            ganador_actual = "Jugador B"
        elif pelota.x - pelota.radio > ANCHO:
            puntuacion_a += 1
            ganador_actual = "Jugador A"
        
        if ganador_actual:
            # Lógica de Reinicio del Saque 
            pelota.x = ANCHO // 2
            pelota.y = ALTO // 2
            pelota.vel_y = VELOCIDAD_INICIAL_Y
            pelota.vel_x = VELOCIDAD_INICIAL_X * -1
            
            # Comprobación de Máximo
            if puntuacion_a >= PUNTUACION_MAXIMA or puntuacion_b >= PUNTUACION_MAXIMA:
                # Actualizar ranking y reiniciar partida
                ranking_ganadores = actualizar_ranking(ganador_actual, max(puntuacion_a, puntuacion_b))
                puntuacion_a, puntuacion_b = reiniciar_partido(pelota, pala_a, pala_b)
                # Volvemos al menú después de terminar el partido
                estado_juego = ESTADO_MENU 
        
        # Regreso al menú con ESC
        if teclas[pygame.K_ESCAPE]:
            estado_juego = ESTADO_MENU
            
    elif estado_juego == ESTADO_RANKING:
        # Regreso al menú con ESC
        if teclas[pygame.K_ESCAPE]:
            estado_juego = ESTADO_MENU
    
    PANTALLA.fill(NEGRO) # Rellena la pantalla de negro SIEMPRE primero
    
    if estado_juego == ESTADO_MENU:
        # Dibujar el menú y capturar los rectángulos
        rectangulos_menu = dibujar_menu(PANTALLA,opciones_menu)
        
    elif estado_juego == ESTADO_JUGANDO:
        # Dibujar objetos del juego
        pala_a.dibujar(PANTALLA)
        pala_b.dibujar(PANTALLA)
        pelota.dibujar(PANTALLA)

        # Dibujar marcador
        texto_a = FUENTE.render(str(puntuacion_a), 1, BLANCO)
        PANTALLA.blit(texto_a, (ANCHO // 4, 10))
        texto_b = FUENTE.render(str(puntuacion_b), 1, BLANCO)
        PANTALLA.blit(texto_b, (ANCHO * 3 // 4, 10))

    elif estado_juego == ESTADO_RANKING:
        # Dibujar el Ranking
        dibujar_ranking(PANTALLA, ranking_ganadores)
        
    # Actualizar la pantalla
    pygame.display.flip()
    
    # Controlar FPS
    RELOJ.tick(FPS)

# 5. Salir del juego
pygame.quit()
sys.exit()