import random
import pygame

class Food:
    def __init__(self, width, height, cell_size):
        self.cell_size = cell_size
        self.position = (0, 0)
        self.new_position(width, height, cell_size, [])

    def new_position(self, width, height, cell_size, snake_body):
        while True:
            x = random.randrange(0, width, cell_size)
            y = random.randrange(0, height, cell_size)
            if (x, y) not in snake_body:
                self.position = (x, y)
                break

    def draw(self, screen, color, cell_size):
        pygame.draw.rect(screen, color, (self.position[0], self.position[1], cell_size, cell_size))

class SpecialFood:
    def __init__(self, width, height, cell_size):
        self.cell_size = cell_size
        self.position = (0, 0)
        self.is_active = False
        self.timer = 0
        self.width = width
        self.height = height

    def activate(self, snake_body, duration_frames=70):  # 7 segundos a 10 FPS
        """Activa la comida especial en una posición aleatoria"""
        self.is_active = True
        self.timer = duration_frames
        self.new_position(snake_body)

    def new_position(self, snake_body):
        """Genera una nueva posición para la comida especial"""
        attempts = 0
        while attempts < 100:  # Máximo 100 intentos para evitar bucle infinito
            x = random.randrange(0, self.width, self.cell_size)
            y = random.randrange(0, self.height, self.cell_size)
            if (x, y) not in snake_body:
                self.position = (x, y)
                return
            attempts += 1
        # Si no se puede encontrar posición, desactivar
        self.is_active = False

    def update(self):
        """Actualiza el timer de la comida especial"""
        if self.is_active:
            self.timer -= 1
            if self.timer <= 0:
                self.is_active = False

    def draw(self, screen, color, cell_size):
        if self.is_active:
            pygame.draw.rect(screen, color, (self.position[0], self.position[1], cell_size, cell_size))