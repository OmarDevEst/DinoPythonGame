import json
import os

SAVE_FILE = "savegame.json"

# Estructura base del save
DEFAULT_SAVE = {
    "total_coins": 0,
    "worlds": {}
}


def load_save():
    """Carga archivo de guardado o crea uno nuevo"""
    if not os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "w") as f:
            json.dump(DEFAULT_SAVE, f, indent=4)
        return DEFAULT_SAVE.copy()

    try:
        with open(SAVE_FILE, "r") as f:
            return json.load(f)
    except Exception:
        # Si está corrupto, recrea
        return DEFAULT_SAVE.copy()


def save_game(data):
    """Guarda el progreso de forma segura"""
    temp_file = SAVE_FILE + ".tmp"

    with open(temp_file, "w") as f:
        json.dump(data, f, indent=4)

    # Reemplazo seguro
    os.replace(temp_file, SAVE_FILE)


def ensure_world_slot(data, world_id):
    """Asegura que cada mundo tenga su estructura correcta"""
    if "worlds" not in data:
        data["worlds"] = {}

    if world_id not in data["worlds"]:
        data["worlds"][world_id] = {
            "completed": False,
            "coins_collected": [],
            "enemies_defeated": [],
            "coins_bank": 0,
            "losses": 0,
            "expanded": False,
            "player_pos": None
        }
