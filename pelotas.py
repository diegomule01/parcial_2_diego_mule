import pygame
#aca defino el comportamiento y cualidades de la pelota

class Pelota:
    def __init__(self, color, radio, ancho_pantalla, alto_pantalla):
        # inicializacion de la pelota
        self.color = color
        self.radio = radio
        self.ancho_pantalla = ancho_pantalla # Guardamos el ancho de la pantalla
        self.alto_pantalla = alto_pantalla   # Guardamos el alto de la pantalla
        
        self.x = self.ancho_pantalla // 2 # Usa self.ancho_pantalla
        self.y = self.alto_pantalla // 2  # Usa self.alto_pantalla
        
        # Velocidad en X y Y
        self.vel_x = 3
        self.vel_y = 3

    def update(self):
        self.x += self.vel_x
        self.y += self.vel_y

        # Colisiones con los bordes superior/inferior
        if self.y + self.radio > self.alto_pantalla or self.y - self.radio < 0:
            self.vel_y *= -1 # Invierte la dirección vertical

    def dibujar(self, superficie):
        pygame.draw.circle(superficie, self.color, (int(self.x), int(self.y)), self.radio)