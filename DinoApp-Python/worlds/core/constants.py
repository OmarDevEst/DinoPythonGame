import pygame

# ================== VENTANA ==================
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# ================== FÍSICA / TAMAÑOS ==================
TILE = 64
GRAVITY = 0.4
JUMP_VEL = -12
PLAYER_SPEED = 6

PLAYER_FRAME_SIZE = (134, 134)

# ================== MONEDAS ==================
WORLD_TARGET_COINS = 50

# ================== COLORES ==================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK  = (40, 40, 40)
GREEN = (0, 200, 0)
RED   = (200, 0, 0)


# ======================================================
#               ASSETS DEL JUGADOR
# ======================================================

ASSETS_PLAYER = {
    "idle": [
        "./sprites/player/idle/idle_0.png", "./sprites/player/idle/idle_1.png",
        "./sprites/player/idle/idle_0.png", "./sprites/player/idle/idle_2.png",
        "./sprites/player/idle/idle_2.png", "./sprites/player/idle/idle_3.png",
        "./sprites/player/idle/idle_4.png", "./sprites/player/idle/idle_4.png",
        "./sprites/player/idle/idle_0.png", "./sprites/player/idle/idle_5.png",
        "./sprites/player/idle/idle_0.png", "./sprites/player/idle/idle_6.png",
        "./sprites/player/idle/idle_6.png", "./sprites/player/idle/idle_7.png"
    ],
    "run": [
        "./sprites/player/run/run_0.png",
        "./sprites/player/run/run_1.png",
        "./sprites/player/run/run_2.png",
        "./sprites/player/run/run_3.png",
        "./sprites/player/run/run_4.png",
        "./sprites/player/run/run_5.png",
        "./sprites/player/run/run_6.png",
        "./sprites/player/run/run_7.png",
        "./sprites/player/run/run_8.png",
        "./sprites/player/run/run_9.png"
    ],
    "jump": [
        "./sprites/player/idle/idle_0.png",
        "./sprites/player/idle/idle_1.png"
    ]
}


# ======================================================
#               ASSETS DEL MUNDO
# ======================================================

ASSETS_WORLD = {
    "bg": "./sprites/bg_selva.png",
    "tile": "./sprites/Tiles/tileset_playa.png",
    "enemy": "./sprites/enemy/Villano 1.png",
    "coin": "./sprites/worlds/Moneda.png",
    "flag": "./sprites/worlds/Checkpoint.png",
    "checkpoint": "./sprites/worlds/Checkpoint.png",
    "sign_board": "./sprites/worlds/Letrero.png",
    "mundo_1_bg": "./sprites/bg_selva.png",

    # Decoraciones del mapa
    "decor": {
        "palmera": "./sprites/worlds/world_1/Palmera.png",
        "nube": "./sprites/worlds/world_1/Nube.png",
        "roca": "./sprites/worlds/world_1/Roca 2.png",
        "calavera": "./sprites/worlds/world_1/Calavera.png",
    },

    # Imágenes que aparecen en los letreros
    "words": {
        "ROCA": "./sprites/worlds/words/Arania.png",
        "HUEVO": "./sprites/worlds/words/Audifonos.png",
        "ARBOLES": "./sprites/worlds/words/Astronauta.png",
    }
}


# ======================================================
#        IMÁGENES DEL DESAFÍO (ENEMIGO - 3 OPCIONES)
# ======================================================

ASSETS_UI = {
    "dino1": "./sprites/excersice_Images/Bailarin-removebg-preview.png",
    "dino2": "./sprites/excersice_Images/chef-removebg-preview.png",
"dino3": "./sprites/excersice_Images/Bombero-removebg-preview.png"

}


# ======================================================
#            CONFIGURACIÓN DE DECORACIÓN
# ======================================================

# Tamaños finales
DECOR_SIZES = {
    "palmera": (180, 220),
    "nube":    (220, 130),
    "roca":    (120, 90),
    "calavera":(80,  80),
}

# Modo por defecto
DECOR_DEFAULT_MODE = {
    "palmera": "g",  # g = ground (toca el suelo)
    "nube":    "f",  # f = float (flota)
    "roca":    "g",
    "calavera":"g",
}

# Token en el mapa -> asset
DECOR_TOKENS = {
    'T': "palmera",
    'N': "nube",
    'R': "roca",
    'A': "calavera",
}


# ======================================================
#                   MAPA NIVEL 1
# ======================================================

LEVEL_1 = [
"................................................................................",
"................................................................................",
"................................................................................",
"................................................................................",
"................................................................................",
"................................................................................",
".......................C........................................................",
"................................................................................",
"................................................................C.............",
"................................................................................",
"....C...........................................................................",
".....S SS........................................................................",
"................................................................................",
".SSSS..........E.....................K.........................................K...",
"################################################################################"
]


# ======================================================
#     COMPATIBILIDAD CON LEVEL_BUILDER (IMPORTANTE)
# ======================================================

# Para que no marque error en level_builder.py
DECOR_ASSETS = ASSETS_WORLD["decor"]

ASSETS_TILES = {
    "ground": ASSETS_WORLD["tile"]
}
