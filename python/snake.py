import pygame

class Snake:
    def __init__(self, skin=None):
        self.body = [(100, 100), (80, 100), (60, 100)]
        self.direction = "RIGHT"
        self.grow_pending = False
        self.skin = skin

    def change_direction(self, new_direction):
        opposites = {"UP":"DOWN", "DOWN":"UP", "LEFT":"RIGHT", "RIGHT":"LEFT"}
        if new_direction != opposites.get(self.direction):
            self.direction = new_direction

    def move(self):
        x, y = self.body[0]
        if self.direction == "UP":
            y -= 20
        elif self.direction == "DOWN":
            y += 20
        elif self.direction == "LEFT":
            x -= 20
        elif self.direction == "RIGHT":
            x += 20

        new_head = (x, y)
        self.body.insert(0, new_head)

        if self.grow_pending:
            self.grow_pending = False
        else:
            self.body.pop()

    def grow(self):
        self.grow_pending = True

    def reset(self):
        """Reinicia la serpiente a su estado inicial"""
        self.body = [(100, 100), (80, 100), (60, 100)]
        self.direction = "RIGHT"
        self.grow_pending = False

    def draw(self, screen, default_color, cell_size):
        for i, (x, y) in enumerate(self.body):
            if self.skin:
                # Usar colores de la skin
                if i == 0:  # Cabeza
                    color = self.skin.head_color
                else:  # Cuerpo
                    color = self.skin.body_color
            else:
                color = default_color
            
            pygame.draw.rect(screen, color, (x, y, cell_size, cell_size))
