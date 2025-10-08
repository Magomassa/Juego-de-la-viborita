from __future__ import annotations

import pygame
import sys
import time
import json
import os
import random
from dataclasses import dataclass
from typing import Optional
from snake import Snake
from food import Food, SpecialFood

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
BACKGROUND_IMAGE_PATH = os.path.join(ASSETS_DIR, "backgrounds", "retro_grid.bmp")
MUSIC_DIR = os.path.join(ASSETS_DIR, "musica de fondo")

pygame.init()
pygame.mixer.init()

# Configuración pantalla
WIDTH, HEIGHT = 800, 600
CELL_SIZE = 20
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game 🐍")

# Colores
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
PURPLE = (128, 0, 128)  # Color para comida especial
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)

clock = pygame.time.Clock()

def load_background_surface(path, size):
    """Carga y ajusta el fondo a las dimensiones de la pantalla."""
    if not os.path.exists(path):
        print(f"Advertencia: no se encontró la imagen de fondo en {path}")
        return None
    try:
        image = pygame.image.load(path).convert()
        return pygame.transform.scale(image, size)
    except pygame.error as exc:
        print(f"Advertencia: no se pudo cargar la imagen de fondo ({path}): {exc}")
        return None

background_surface = load_background_surface(BACKGROUND_IMAGE_PATH, (WIDTH, HEIGHT))

def draw_background(target_surface):
    """Dibuja el fondo del juego o un color plano si no está disponible."""
    if background_surface:
        target_surface.blit(background_surface, (0, 0))
    else:
        target_surface.fill(BLACK)

def start_background_music(music_option: Optional[BackgroundMusicOption]) -> None:
    """Carga y reproduce la música de fondo seleccionada en loop."""
    if music_option is None:
        pygame.mixer.music.stop()
        return

    if not os.path.exists(music_option.path):
        print(f"Advertencia: no se encontró la música de fondo en {music_option.path}")
        pygame.mixer.music.stop()
        return

    try:
        pygame.mixer.music.stop()
        pygame.mixer.music.load(music_option.path)
        pygame.mixer.music.set_volume(music_option.volume)
        pygame.mixer.music.play(-1)
        print(f"Reproduciendo música de fondo: {music_option.name}")
    except pygame.error as exc:
        pygame.mixer.music.stop()
        print(f"Advertencia: no se pudo reproducir la música '{music_option.name}': {exc}")

def stop_background_music():
    """Detiene cualquier música de fondo que esté sonando."""
    pygame.mixer.music.stop()

@dataclass
class SnakeSkin:
    """Configuración de skin para la serpiente"""
    name: str
    head_color: tuple
    body_color: tuple
    description: str

@dataclass
class BackgroundMusicOption:
    """Configuración de pistas de música de fondo"""
    name: str
    path: str
    description: str
    volume: float = 0.5

@dataclass
class DifficultyConfig:
    """Configuración de dificultad del juego"""
    name: str
    speed: int  # FPS del juego
    special_food_chance: int  # Probabilidad de aparición de comida especial (1 entre X)
    special_food_duration: int  # Duración en frames
    bonus_activation_interval: int  # Cada cuántos puntos se activa el bonus
    bonus_duration: int  # Duración del bonus en frames
    color: tuple  # Color para identificar la dificultad

def select_difficulty(level: str) -> DifficultyConfig:
    """
    Devuelve la configuración de dificultad según el nivel seleccionado.
    
    Args:
        level (str): Nivel de dificultad en {"Fácil", "Normal", "Difícil"}
    
    Returns:
        DifficultyConfig: Configuración de dificultad
        
    Raises:
        ValueError: Si el nivel no es válido
    """
    difficulties = {
        "Fácil": DifficultyConfig(
            name="Fácil",
            speed=8,  # Más lento
            special_food_chance=400,  # Menos frecuente
            special_food_duration=100,  # Más tiempo (10 segundos)
            bonus_activation_interval=3,  # Cada 3 puntos
            bonus_duration=400,  # Bonus más largo
            color=GREEN
        ),
        "Normal": DifficultyConfig(
            name="Normal",
            speed=10,  # Velocidad estándar
            special_food_chance=250,  # Frecuencia media
            special_food_duration=70,  # 7 segundos
            bonus_activation_interval=5,  # Cada 5 puntos
            bonus_duration=300,  # Bonus estándar
            color=BLUE
        ),
        "Difícil": DifficultyConfig(
            name="Difícil",
            speed=15,  # Más rápido
            special_food_chance=150,  # Más frecuente
            special_food_duration=50,  # Menos tiempo (5 segundos)
            bonus_activation_interval=7,  # Cada 7 puntos
            bonus_duration=200,  # Bonus más corto
            color=RED
        )
    }
    
    if level not in difficulties:
        raise ValueError(f"Nivel de dificultad inválido: {level}. Niveles válidos: {list(difficulties.keys())}")
    
    return difficulties[level]

def get_snake_skins():
    """Devuelve todas las skins disponibles para la serpiente"""
    return {
        "Clásica": SnakeSkin(
            name="Clásica",
            head_color=GREEN,
            body_color=GREEN,
            description="La serpiente verde tradicional"
        ),
        "Fuego": SnakeSkin(
            name="Fuego",
            head_color=RED,
            body_color=ORANGE,
            description="Serpiente de fuego ardiente"
        ),
        "Hielo": SnakeSkin(
            name="Hielo",
            head_color=(173, 216, 230),  # Azul claro
            body_color=(135, 206, 235),  # Azul cielo
            description="Serpiente de hielo cristalina"
        ),
        "Oro": SnakeSkin(
            name="Oro",
            head_color=YELLOW,
            body_color=(255, 215, 0),  # Oro
            description="Serpiente dorada preciosa"
        )
    }

def get_background_music_options():
    """Devuelve las pistas de música de fondo disponibles"""
    return {
        "La Colabo": BackgroundMusicOption(
            name="La Colabo",
            path=os.path.join(MUSIC_DIR, "lacolabo.wav"),
            description="Groove urbano con ritmo constante",
            volume=0.6
        ),
        "Tranquilidad": BackgroundMusicOption(
            name="Tranquilidad",
            path=os.path.join(MUSIC_DIR, "tranquilidad.wav"),
            description="Ambient relajante para partidas largas",
            volume=0.55
        ),
        "Lets Gamble": BackgroundMusicOption(
            name="Lets Gamble",
            path=os.path.join(MUSIC_DIR, "letsgamble.wav"),
            description="Beat enérgico ideal para subir la adrenalina",
            volume=0.6
        ),
        "Violence": BackgroundMusicOption(
            name="Violence",
            path=os.path.join(MUSIC_DIR, "violence.wav"),
            description="Sonido intenso para desafíos difíciles",
            volume=0.65
        )
    }

def load_sounds(assets_dir: str, volumes: dict[str, float] = None) -> dict[str, pygame.mixer.Sound]:
    """
    Carga y devuelve un diccionario de efectos de sonido usando pygame.mixer.
    
    Args:
        assets_dir (str): Directorio donde están los archivos de sonido
        volumes (dict[str, float], optional): Volúmenes para cada sonido (0-1). 
                                            Claves: 'comer', 'die', 'pause', 'bonus'
    
    Returns:
        dict[str, pygame.mixer.Sound]: Diccionario con los sonidos cargados
    
    Raises:
        FileNotFoundError: Si un archivo de sonido obligatorio no existe
        ValueError: Si los volúmenes están fuera del rango 0-1
    """
    # Inicializar pygame.mixer si no está inicializado
    if not pygame.mixer.get_init():
        pygame.mixer.init()
    
    # Volúmenes por defecto
    default_volumes = {
        'comer': 0.7,
        'die': 0.8,
        'pause': 0.6,
        'bonus': 0.9
    }
    
    # Aplicar volúmenes personalizados si se proporcionan
    if volumes is not None:
        for key, volume in volumes.items():
            if not (0 <= volume <= 1):
                raise ValueError(f"El volumen para '{key}' debe estar entre 0 y 1, se recibió: {volume}")
            default_volumes[key] = volume
    
    # Archivos de sonido requeridos
    sound_files = {
        'comer': 'comer.wav',
        'die': 'muerte.wav', 
        'pause': 'pausa.wav',
        'bonus': 'bonus.wav'
    }
    
    # Extensiones de audio soportadas
    supported_extensions = ['.wav', '.ogg']
    
    sounds = {}
    
    for sound_name, filename in sound_files.items():
        sound_loaded = False
        
        # Intentar cargar con diferentes extensiones
        for ext in supported_extensions:
            sound_path = os.path.join(assets_dir, filename.replace('.wav', ext))
            
            if os.path.exists(sound_path):
                try:
                    sound = pygame.mixer.Sound(sound_path)
                    sound.set_volume(default_volumes[sound_name])
                    sounds[sound_name] = sound
                    sound_loaded = True
                    print(f"Sonido cargado: {sound_path}")
                    break
                except pygame.error as e:
                    print(f"Error cargando {sound_path}: {e}")
        
        # Si no se pudo cargar con ninguna extensión, lanzar excepción
        if not sound_loaded:
            available_files = []
            for ext in supported_extensions:
                test_path = os.path.join(assets_dir, filename.replace('.wav', ext))
                available_files.append(test_path)
            
            raise FileNotFoundError(
                f"No se pudo encontrar el archivo de sonido '{sound_name}'. "
                f"Archivos buscados: {', '.join(available_files)}"
            )
    
    return sounds

# Archivo para guardar el récord
RECORD_FILE = "snake_record.json"

# Variable global para los sonidos
sounds = None

def init_sounds():
    """Inicializa los sonidos del juego"""
    global sounds
    try:
        sounds = load_sounds(os.path.join(ASSETS_DIR, "sounds"))
        print("Sonidos cargados exitosamente")
        return True
    except Exception as e:
        print(f"Error cargando sonidos: {e}")
        print("El juego continuará sin sonidos")
        sounds = None
        return False

def load_record():
    """Carga el récord guardado desde el archivo"""
    try:
        if os.path.exists(RECORD_FILE):
            with open(RECORD_FILE, 'r') as f:
                data = json.load(f)
                return data.get('record', 0)
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    return 0

def save_record(record):
    """Guarda el nuevo récord en el archivo"""
    try:
        with open(RECORD_FILE, 'w') as f:
            json.dump({'record': record}, f)
    except Exception as e:
        print(f"Error guardando récord: {e}")

def draw_snake_logo(screen, x, y, size=100):
    """Dibuja un logo de serpiente usando círculos"""
    # Cabeza de la serpiente
    pygame.draw.circle(screen, GREEN, (x, y), size//10)
    pygame.draw.circle(screen, WHITE, (x + size//20, y - size//30), size//25)
    pygame.draw.circle(screen, WHITE, (x - size//20, y - size//30), size//25)
    pygame.draw.circle(screen, BLACK, (x + size//20, y - size//30), size//50)
    pygame.draw.circle(screen, BLACK, (x - size//20, y - size//30), size//50)
    
    # Cuerpo de la serpiente (ondulado)
    body_positions = [
        (x + size//8, y),
        (x + size//4, y - size//15),
        (x + size//3, y + size//20),
        (x + size//2, y - size//25),
        (x + size//1.5, y + size//30),
        (x + size//1.2, y - size//20)
    ]
    
    for i, (bx, by) in enumerate(body_positions):
        radius = size//12 - i*2
        if radius > 0:
            pygame.draw.circle(screen, GREEN, (int(bx), int(by)), radius)

def show_start_screen(initial_skin_name: Optional[str] = None, initial_music_name: Optional[str] = None):
    """Muestra la pantalla de inicio con logo y selección de dificultad"""
    # Detener todos los sonidos al entrar al menú
    if sounds:
        pygame.mixer.stop()
    stop_background_music()
    
    font_title = pygame.font.Font(None, 72)
    font_subtitle = pygame.font.Font(None, 36)
    font_difficulty = pygame.font.Font(None, 48)
    font_instructions = pygame.font.Font(None, 24)
    
    # Opciones del menú principal
    menu_options = ["Jugar", "Skins", "Salir"]
    selected_option = 0
    
    difficulties = ["Fácil", "Normal", "Difícil"]
    selected_difficulty = 1  # Normal por defecto
    difficulty_colors = [GREEN, BLUE, RED]
    
    # Skin por defecto
    snake_skins = get_snake_skins()
    selected_skin = snake_skins.get(initial_skin_name, snake_skins["Clásica"])
    
    # Música por defecto
    music_options = get_background_music_options()
    selected_music = music_options.get(initial_music_name, music_options["La Colabo"])
    
    current_menu = "main"  # "main" o "difficulty"
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if current_menu == "main":
                    if event.key == pygame.K_UP:
                        selected_option = (selected_option - 1) % len(menu_options)
                    elif event.key == pygame.K_DOWN:
                        selected_option = (selected_option + 1) % len(menu_options)
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        if menu_options[selected_option] == "Jugar":
                            current_menu = "difficulty"
                        elif menu_options[selected_option] == "Skins":
                            skin_result, music_result = show_customization_menu(selected_skin, selected_music)
                            selected_skin = skin_result
                            selected_music = music_result
                        elif menu_options[selected_option] == "Salir":
                            pygame.quit()
                            sys.exit()
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                
                elif current_menu == "difficulty":
                    if event.key == pygame.K_UP:
                        selected_difficulty = (selected_difficulty - 1) % len(difficulties)
                    elif event.key == pygame.K_DOWN:
                        selected_difficulty = (selected_difficulty + 1) % len(difficulties)
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        return select_difficulty(difficulties[selected_difficulty]), selected_skin, selected_music
                    elif event.key == pygame.K_ESCAPE:
                        current_menu = "main"
        
        draw_background(screen)
        
        if current_menu == "main":
            # Logo del juego
            draw_snake_logo(screen, WIDTH//2 - 150, HEIGHT//4, 120)
            
            # Título del juego
            title_text = font_title.render("SNAKE GAME", True, GREEN)
            title_rect = title_text.get_rect(center=(WIDTH//2, HEIGHT//3))
            screen.blit(title_text, title_rect)
            
            # Subtítulo
            subtitle_text = font_subtitle.render("El clásico juego de la serpiente", True, WHITE)
            subtitle_rect = subtitle_text.get_rect(center=(WIDTH//2, HEIGHT//3 + 50))
            screen.blit(subtitle_text, subtitle_rect)
            
            # Opciones del menú principal
            menu_text = font_subtitle.render("Selecciona una opción:", True, WHITE)
            menu_rect = menu_text.get_rect(center=(WIDTH//2, HEIGHT//2))
            screen.blit(menu_text, menu_rect)
            
            for i, option in enumerate(menu_options):
                color = GREEN if i == selected_option else GRAY
                option_text = font_difficulty.render(option, True, color)
                option_rect = option_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 80 + i * 60))
                screen.blit(option_text, option_rect)
                
                # Indicador de selección
                if i == selected_option:
                    arrow_text = font_difficulty.render("►", True, color)
                    arrow_rect = arrow_text.get_rect(center=(WIDTH//2 - 100, HEIGHT//2 + 80 + i * 60))
                    screen.blit(arrow_text, arrow_rect)
            
            # Mostrar skin actual
            skin_text = font_instructions.render(f"Skin actual: {selected_skin.name}", True, LIGHT_GRAY)
            skin_rect = skin_text.get_rect(center=(WIDTH//2, HEIGHT - 120))
            screen.blit(skin_text, skin_rect)
            
            # Mostrar música actual
            music_text = font_instructions.render(f"Música: {selected_music.name}", True, LIGHT_GRAY)
            music_rect = music_text.get_rect(center=(WIDTH//2, HEIGHT - 90))
            screen.blit(music_text, music_rect)
        
        elif current_menu == "difficulty":
            # Logo del juego
            draw_snake_logo(screen, WIDTH//2 - 150, HEIGHT//4, 120)
            
            # Título del juego
            title_text = font_title.render("SNAKE GAME", True, GREEN)
            title_rect = title_text.get_rect(center=(WIDTH//2, HEIGHT//3))
            screen.blit(title_text, title_rect)
            
            # Selección de dificultad
            difficulty_text = font_subtitle.render("Selecciona la dificultad:", True, WHITE)
            difficulty_rect = difficulty_text.get_rect(center=(WIDTH//2, HEIGHT//2))
            screen.blit(difficulty_text, difficulty_rect)
            
            # Opciones de dificultad
            for i, difficulty in enumerate(difficulties):
                color = difficulty_colors[i] if i == selected_difficulty else GRAY
                diff_text = font_difficulty.render(difficulty, True, color)
                diff_rect = diff_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 80 + i * 60))
                screen.blit(diff_text, diff_rect)
                
                # Indicador de selección
                if i == selected_difficulty:
                    arrow_text = font_difficulty.render("►", True, color)
                    arrow_rect = arrow_text.get_rect(center=(WIDTH//2 - 100, HEIGHT//2 + 80 + i * 60))
                    screen.blit(arrow_text, arrow_rect)
        
        # Instrucciones dinámicas
        if current_menu == "main":
            instructions = [
                "Usa las flechas para navegar",
                "ENTER o ESPACIO para seleccionar",
                "ESC para salir"
            ]
        else:  # difficulty menu
            instructions = [
                "Usa las flechas para navegar",
                "ENTER o ESPACIO para jugar",
                "ESC para volver"
            ]
        
        for i, instruction in enumerate(instructions):
            inst_text = font_instructions.render(instruction, True, LIGHT_GRAY)
            inst_rect = inst_text.get_rect(center=(WIDTH//2, HEIGHT - 80 + i * 25))
            screen.blit(inst_text, inst_rect)
        
        pygame.display.update()
        clock.tick(10)

def show_customization_menu(current_skin: SnakeSkin, current_music: BackgroundMusicOption) -> tuple[SnakeSkin, BackgroundMusicOption]:
    """Menú principal de personalización (skins y música)."""
    if sounds:
        pygame.mixer.stop()
    stop_background_music()
    
    font_title = pygame.font.Font(None, 54)
    font_option = pygame.font.Font(None, 42)
    font_summary = pygame.font.Font(None, 28)
    font_instructions = pygame.font.Font(None, 24)
    
    options = ["Víbora", "Música de fondo", "Volver"]
    selected_option = 0
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected_option = (selected_option - 1) % len(options)
                elif event.key == pygame.K_DOWN:
                    selected_option = (selected_option + 1) % len(options)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    choice = options[selected_option]
                    if choice == "Víbora":
                        current_skin = show_snake_skins_menu(current_skin)
                    elif choice == "Música de fondo":
                        current_music = show_music_menu(current_music)
                    else:
                        return current_skin, current_music
                elif event.key == pygame.K_ESCAPE:
                    return current_skin, current_music
        
        draw_background(screen)
        
        title_text = font_title.render("PERSONALIZACIÓN", True, WHITE)
        title_rect = title_text.get_rect(center=(WIDTH//2, 80))
        screen.blit(title_text, title_rect)
        
        for idx, option in enumerate(options):
            color = GREEN if idx == selected_option else LIGHT_GRAY
            option_text = font_option.render(option, True, color)
            option_rect = option_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 40 + idx * 60))
            screen.blit(option_text, option_rect)
            
            if idx == selected_option:
                arrow_text = font_option.render("►", True, color)
                arrow_rect = arrow_text.get_rect(center=(WIDTH//2 - 180, HEIGHT//2 - 40 + idx * 60))
                screen.blit(arrow_text, arrow_rect)
        
        skin_summary = font_summary.render(f"Skin actual: {current_skin.name}", True, WHITE)
        skin_rect = skin_summary.get_rect(center=(WIDTH//2, HEIGHT - 140))
        screen.blit(skin_summary, skin_rect)
        
        music_summary = font_summary.render(f"Música actual: {current_music.name}", True, WHITE)
        music_rect = music_summary.get_rect(center=(WIDTH//2, HEIGHT - 110))
        screen.blit(music_summary, music_rect)
        
        instructions = [
            "Usa las flechas para navegar",
            "ENTER o ESPACIO para acceder",
            "ESC para volver"
        ]
        for i, instruction in enumerate(instructions):
            inst_text = font_instructions.render(instruction, True, LIGHT_GRAY)
            inst_rect = inst_text.get_rect(center=(WIDTH//2, HEIGHT - 70 + i * 25))
            screen.blit(inst_text, inst_rect)
        
        pygame.display.update()
        clock.tick(10)

def show_snake_skins_menu(current_skin: SnakeSkin) -> SnakeSkin:
    """Submenú de selección de skins para la serpiente."""
    if sounds:
        pygame.mixer.stop()
    
    font_title = pygame.font.Font(None, 48)
    font_skin = pygame.font.Font(None, 36)
    font_description = pygame.font.Font(None, 20)
    font_instructions = pygame.font.Font(None, 24)
    
    skins = get_snake_skins()
    skin_names = list(skins.keys())
    try:
        selected_index = skin_names.index(current_skin.name)
    except ValueError:
        selected_index = 0
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected_index = (selected_index - 1) % len(skin_names)
                elif event.key == pygame.K_DOWN:
                    selected_index = (selected_index + 1) % len(skin_names)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return skins[skin_names[selected_index]]
                elif event.key == pygame.K_ESCAPE:
                    return current_skin
        
        draw_background(screen)
        
        title_text = font_title.render("SKINS DE VÍBORA", True, WHITE)
        title_rect = title_text.get_rect(center=(WIDTH//2, 50))
        screen.blit(title_text, title_rect)
        
        start_y = 120
        for i, skin_name in enumerate(skin_names):
            skin = skins[skin_name]
            y_pos = start_y + i * 80
            color = skin.head_color if i == selected_index else GRAY
            
            skin_text = font_skin.render(skin_name, True, color)
            skin_rect = skin_text.get_rect(center=(WIDTH//2, y_pos))
            screen.blit(skin_text, skin_rect)
            
            desc_text = font_description.render(skin.description, True, LIGHT_GRAY)
            desc_rect = desc_text.get_rect(center=(WIDTH//2, y_pos + 25))
            screen.blit(desc_text, desc_rect)
            
            if i == selected_index:
                arrow_text = font_skin.render("►", True, color)
                arrow_rect = arrow_text.get_rect(center=(WIDTH//2 - 150, y_pos))
                screen.blit(arrow_text, arrow_rect)
                
                preview_x = WIDTH//2 + 100
                preview_y = y_pos - 10
                pygame.draw.circle(screen, skin.head_color, (preview_x, preview_y), 15)
                pygame.draw.circle(screen, WHITE, (preview_x + 5, preview_y - 5), 5)
                pygame.draw.circle(screen, WHITE, (preview_x - 5, preview_y - 5), 5)
                pygame.draw.circle(screen, BLACK, (preview_x + 5, preview_y - 5), 2)
                pygame.draw.circle(screen, BLACK, (preview_x - 5, preview_y - 5), 2)
                
                for j in range(3):
                    pygame.draw.circle(screen, skin.body_color, (preview_x + 20 + j*15, preview_y), 12 - j*2)
        
        instructions = [
            "Usa las flechas para navegar",
            "ENTER o ESPACIO para seleccionar",
            "ESC para volver"
        ]
        for i, instruction in enumerate(instructions):
            inst_text = font_instructions.render(instruction, True, LIGHT_GRAY)
            inst_rect = inst_text.get_rect(center=(WIDTH//2, HEIGHT - 80 + i * 25))
            screen.blit(inst_text, inst_rect)
        
        pygame.display.update()
        clock.tick(10)

def show_music_menu(current_music: BackgroundMusicOption) -> BackgroundMusicOption:
    """Submenú de selección de música de fondo."""
    if sounds:
        pygame.mixer.stop()
    stop_background_music()
    
    font_title = pygame.font.Font(None, 48)
    font_option = pygame.font.Font(None, 36)
    font_description = pygame.font.Font(None, 22)
    font_instructions = pygame.font.Font(None, 24)
    
    music_options = get_background_music_options()
    music_names = list(music_options.keys())
    try:
        selected_index = music_names.index(current_music.name)
    except ValueError:
        selected_index = 0
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected_index = (selected_index - 1) % len(music_names)
                elif event.key == pygame.K_DOWN:
                    selected_index = (selected_index + 1) % len(music_names)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return music_options[music_names[selected_index]]
                elif event.key == pygame.K_ESCAPE:
                    return current_music
        
        draw_background(screen)
        
        title_text = font_title.render("MÚSICA DE FONDO", True, WHITE)
        title_rect = title_text.get_rect(center=(WIDTH//2, 60))
        screen.blit(title_text, title_rect)
        
        for i, music_name in enumerate(music_names):
            music_option = music_options[music_name]
            y_pos = 140 + i * 90
            color = YELLOW if i == selected_index else LIGHT_GRAY
            
            option_text = font_option.render(music_name, True, color)
            option_rect = option_text.get_rect(center=(WIDTH//2, y_pos))
            screen.blit(option_text, option_rect)
            
            desc_text = font_description.render(music_option.description, True, LIGHT_GRAY)
            desc_rect = desc_text.get_rect(center=(WIDTH//2, y_pos + 30))
            screen.blit(desc_text, desc_rect)
            
            if i == selected_index:
                arrow_text = font_option.render("►", True, color)
                arrow_rect = arrow_text.get_rect(center=(WIDTH//2 - 200, y_pos))
                screen.blit(arrow_text, arrow_rect)
        
        instructions = [
            "Usa las flechas para navegar",
            "ENTER o ESPACIO para seleccionar",
            "ESC para volver"
        ]
        for i, instruction in enumerate(instructions):
            inst_text = font_instructions.render(instruction, True, LIGHT_GRAY)
            inst_rect = inst_text.get_rect(center=(WIDTH//2, HEIGHT - 80 + i * 25))
            screen.blit(inst_text, inst_rect)
        
        pygame.display.update()
        clock.tick(10)

def draw_score(screen, score, record, bonus_active=False, bonus_timer=0, special_food=None):
    """Dibuja la puntuación actual y el récord en pantalla"""
    font = pygame.font.Font(None, 24)
    
    # Puntuación actual
    score_text = font.render(f"Puntuación: {score}", True, GREEN)
    screen.blit(score_text, (10, 10))
    
    # Récord
    record_text = font.render(f"Récord: {record}", True, GREEN)
    screen.blit(record_text, (10, 35))
    
    # Indicador de bonus
    if bonus_active:
        bonus_text = font.render(f"BONUS ACTIVO! ({bonus_timer//10}s)", True, (255, 255, 0))  # Amarillo
        screen.blit(bonus_text, (10, 60))
    
    # Indicador de comida especial
    if special_food and special_food.is_active:
        special_text = font.render(f"COMIDA ESPECIAL! ({special_food.timer//10}s)", True, PURPLE)
        screen.blit(special_text, (10, 85))

def game_loop(difficulty_config, snake_skin, music_option):
    # Detener todos los sonidos al inicio de una nueva partida
    if sounds:
        pygame.mixer.stop()
    start_background_music(music_option)
    
    snake = Snake(snake_skin)
    food = Food(WIDTH, HEIGHT, CELL_SIZE)
    special_food = SpecialFood(WIDTH, HEIGHT, CELL_SIZE)
    score = 0
    paused = False
    bonus_active = False
    bonus_timer = 0
    special_food_timer = 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                stop_background_music()
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                    # Reproducir sonido de pausa
                    if sounds and 'pause' in sounds:
                        sounds['pause'].play()

        # Si está pausado, mostrar mensaje y continuar el bucle
        if paused:
            draw_background(screen)
            font = pygame.font.Font(None, 48)
            pause_text = font.render("PAUSA", True, (255, 255, 0))  # Amarillo
            pause_rect = pause_text.get_rect(center=(WIDTH//2, HEIGHT//2))
            screen.blit(pause_text, pause_rect)
            
            small_font = pygame.font.Font(None, 24)
            instruction_text = small_font.render("Presiona ESPACIO para continuar", True, GREEN)
            instruction_rect = instruction_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 40))
            screen.blit(instruction_text, instruction_rect)
            
            pygame.display.update()
            clock.tick(10)
            continue

        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP]:
            snake.change_direction("UP")
        if keys[pygame.K_DOWN]:
            snake.change_direction("DOWN")
        if keys[pygame.K_LEFT]:
            snake.change_direction("LEFT")
        if keys[pygame.K_RIGHT]:
            snake.change_direction("RIGHT")

        snake.move()

        # Manejar timer del bonus
        if bonus_active:
            bonus_timer -= 1
            if bonus_timer <= 0:
                bonus_active = False

        # Manejar timer de comida especial
        if special_food_timer > 0:
            special_food_timer -= 1
        elif not special_food.is_active:
            # Generar comida especial ocasionalmente según la dificultad
            if random.randint(1, difficulty_config.special_food_chance) == 1:
                special_food.activate(snake.body, difficulty_config.special_food_duration)
                special_food_timer = 300  # 30 segundos antes de poder generar otra

        # Actualizar comida especial
        special_food.update()

        # Colisión con comida normal
        if snake.body[0] == food.position:
            score += 1
            if sounds and 'comer' in sounds:
                sounds['comer'].play()
            
            snake.grow()
            food.new_position(WIDTH, HEIGHT, CELL_SIZE, snake.body)
            
            # Activar bonus ocasionalmente según la dificultad
            if score % difficulty_config.bonus_activation_interval == 0 and not bonus_active:
                bonus_active = True
                bonus_timer = difficulty_config.bonus_duration
                # Reproducir sonido de bonus
                if sounds and 'bonus' in sounds:
                    sounds['bonus'].play()

        # Colisión con comida especial
        if special_food.is_active and snake.body[0] == special_food.position:
            score += 5  # 5 puntos por comida especial
            if sounds and 'bonus' in sounds:
                sounds['bonus'].play()
            
            snake.grow()
            special_food.is_active = False  # Desactivar comida especial

        # Colisión con límites
        x, y = snake.body[0]
        if x < 0 or x >= WIDTH or y < 0 or y >= HEIGHT:
            # Reproducir sonido de muerte
            stop_background_music()
            if sounds and 'die' in sounds:
                sounds['die'].play()
            break

        # Colisión con sí mismo
        if snake.body[0] in snake.body[1:]:
            # Reproducir sonido de muerte
            stop_background_music()
            if sounds and 'die' in sounds:
                sounds['die'].play()
            break

        draw_background(screen)
        snake.draw(screen, GREEN, CELL_SIZE)
        food.draw(screen, RED, CELL_SIZE)
        special_food.draw(screen, PURPLE, CELL_SIZE)
        
        # Mostrar puntuación actual y récord
        record = load_record()
        draw_score(screen, score, record, bonus_active, bonus_timer, special_food)

        pygame.display.update()
        clock.tick(difficulty_config.speed)

    stop_background_music()
    return score

def show_game_over_screen(score):
    """Pantalla de Game Over. Devuelve la acción seleccionada."""
    font = pygame.font.Font(None, 36)
    small_font = pygame.font.Font(None, 24)
    
    # Verificar y actualizar récord
    current_record = load_record()
    is_new_record = score > current_record
    if is_new_record:
        save_record(score)
        current_record = score
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return "restart"  # Reiniciar con misma configuración
                elif event.key == pygame.K_q:
                    return "menu"  # Volver al menú principal
                elif event.key == pygame.K_ESCAPE:
                    return "quit"  # Salir del juego
        
        draw_background(screen)
        
        # Texto Game Over
        game_over_text = font.render("GAME OVER!", True, RED)
        game_over_rect = game_over_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 80))
        screen.blit(game_over_text, game_over_rect)
        
        # Mensaje de nuevo récord si aplica
        if is_new_record:
            new_record_text = font.render("¡NUEVO RÉCORD!", True, (255, 255, 0))  # Amarillo
            new_record_rect = new_record_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 40))
            screen.blit(new_record_text, new_record_rect)
        
        # Puntuación
        score_text = font.render(f"Puntuación: {score}", True, GREEN)
        score_rect = score_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 10))
        screen.blit(score_text, score_rect)
        
        # Récord
        record_text = font.render(f"Récord: {current_record}", True, GREEN)
        record_rect = record_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 20))
        screen.blit(record_text, record_rect)
        
        # Instrucciones
        restart_text = small_font.render("R: Reiniciar partida  |  Q: Menú principal  |  ESC: Salir", True, GREEN)
        restart_rect = restart_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 60))
        screen.blit(restart_text, restart_rect)
        
        # Información sobre controles
        controls_text = small_font.render("Durante el juego: ESPACIO para pausar", True, GREEN)
        controls_rect = controls_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 85))
        screen.blit(controls_text, controls_rect)
        
        pygame.display.update()
        clock.tick(10)

if __name__ == "__main__":
    # Inicializar sonidos al inicio del juego
    print("Inicializando juego...")
    init_sounds()
    
    current_setup: Optional[tuple[DifficultyConfig, SnakeSkin, BackgroundMusicOption]] = None
    last_skin_name: Optional[str] = None
    last_music_name: Optional[str] = None
    
    while True:
        if current_setup is None:
            # Mostrar pantalla de inicio y seleccionar configuración
            current_setup = show_start_screen(last_skin_name, last_music_name)
        
        difficulty_config, snake_skin, music_option = current_setup
        print(f"Dificultad seleccionada: {difficulty_config.name}")
        print(f"Skin seleccionada: {snake_skin.name}")
        print(f"Música seleccionada: {music_option.name}")
        last_skin_name = snake_skin.name
        last_music_name = music_option.name
        
        # Jugar con la configuración seleccionada
        score = game_loop(difficulty_config, snake_skin, music_option)
        action = show_game_over_screen(score)
        
        if action == "restart":
            continue  # Mantener configuración y volver a jugar
        elif action == "menu":
            current_setup = None  # Volver al menú principal
            continue
        elif action == "quit":
            break
        else:
            current_setup = None
