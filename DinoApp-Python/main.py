import pygame, sys
# --- Login ---
from login.flow import LoginFlow
from login.db import load_db, save_db

# --- Tu menú y mundo existentes (reubicados) ---
from menu import MenuScreen
from worlds.mundo_1 import LevelScene  # (load_save/save_game se usan dentro del mundo)

pygame.init()
WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dino Adventure")
clock = pygame.time.Clock()

# ---------------- Estado inicial: LOGIN ----------------
state = "login"

db = load_db()
flow = LoginFlow(screen, WIDTH, HEIGHT, db)
current_user = None

# Instancias del juego (se crean tras login)
menu = None
current_level = None
current_world_index = None

def start_world(world_index: int):
    """Callback desde el menú para entrar a un mundo."""
    global state, current_level, current_world_index
    current_world_index = world_index
    # En este ejemplo, tanto 1 (“Selva”) como 2 (“Cueva”) cargan la misma escena.
    current_level = LevelScene(WIDTH, HEIGHT, world_id=f"mundo_{world_index}")
    state = f"mundo_{world_index}"

def back_to_menu():
    """Salir del mundo al menú (guardando si existe save_progress)."""
    global state, current_level, current_world_index
    if current_level is not None and hasattr(current_level, "save_progress"):
        current_level.save_progress()
    current_level = None
    current_world_index = None
    state = "menu"

def on_authenticated(user):
    """Se llama cuando LoginFlow valida al usuario."""
    global state, current_user, menu
    current_user = user
    menu = MenuScreen(WIDTH, HEIGHT)
    menu.on_world_selected = start_world
    state = "menu"
    save_db(db)

# Registrar callback al flujo de login
flow.on_authenticated = on_authenticated

# Si ya hay sesión en db.json, saltar directo al menú
if db["session"].get("current_user_id"):
    uid = db["session"]["current_user_id"]
    for u in db.get("users", []):
        if u["id"] == uid:
            on_authenticated(u)
            break
    else:
        db["session"]["current_user_id"] = None
        save_db(db)
        state = "login"

# ----------------- Bucle principal -----------------
while True:
    keys = pygame.key.get_pressed()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            if current_level is not None and hasattr(current_level, "save_progress"):
                current_level.save_progress()
            save_db(db)
            pygame.quit(); sys.exit()

        if state == "login":
            flow.handle_event(event)

        elif state == "menu":
            if menu:
                menu.handle_event(event)
            # ESC en menú: cerrar sesión y volver a login (útil para pruebas)
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                db["session"]["current_user_id"] = None
                save_db(db)
                current_user = None
                menu = None
                state = "login"

        else:
            # Estamos en un mundo (mundo_1, mundo_2, ...)
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if current_level is not None and hasattr(current_level, "enemy_focus") and current_level.enemy_focus is not None:
                    current_level.enemy_focus = None
                else:
                    back_to_menu()

    # UPDATE
    if state == "login":
        flow.update()
    elif state == "menu":
        if menu: menu.update()
    else:
        if current_level is not None:
            current_level.update(keys)

    # DRAW
    if state == "login":
        flow.draw()
    elif state == "menu":
        if menu: menu.draw(screen)
    else:
        if current_level is not None:
            current_level.draw(screen)

    pygame.display.flip()
    clock.tick(60)
