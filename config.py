from pathlib import Path

GRID_WIDTH = 22
GRID_HEIGHT = 16
CELL_SIZE_MM = 25
MIN_ROOMS = 2
MAX_ROOMS = 4
MIN_ROOM_WIDTH = 3
MIN_ROOM_HEIGHT = 4
MAX_ROOM_WIDTH = 6
MAX_ROOM_HEIGHT = 5
MIN_CORRIDOR_WIDTH = 1
MAX_CORRIDOR_WIDTH = 2
MIN_ROOM_CONNECTIONS = 2
DOOR_CHANCE = 0.90
RARE_FLOOR_CHANCE = 0.05
ROOM_OBJECT_CHANCE = 0.05
MAX_ROOM_OBJECTS = 3
DOOR_CLEARANCE = 1
A3_WIDTH_MM = 297
A3_HEIGHT_MM = 420
PANEL_WIDTH_MM = 275
PANEL_HEIGHT_MM = 400
GRID_WIDTH = 22
GRID_HEIGHT = 16
PAGE_MARGIN_X_MM = 22 / 2
PAGE_MARGIN_Y_MM = 20 / 2
PAGE_GAP_MM = 10
DPI = 300
CELL_PIXELS = 300

OUTPUT = Path("output")
COLORED = OUTPUT / "colored"
UNCOLORED = OUTPUT / "uncolored"
COLORED.mkdir(parents=True, exist_ok=True)
UNCOLORED.mkdir(parents=True, exist_ok=True)

WALL_ASSET_FOLDER = Path("assets/walls")
wall_images = {}
FLOOR_ASSET_FOLDER = Path("assets/floors")
floor_image = None
RARE_FLOOR_ASSET = Path("assets/floors/rare_floor.png")
rare_floor_image = None
PATH_ASSET_FOLDER = Path("assets/paths")
path_image = None
DOOR_ASSET_FOLDER = Path("assets/doors")
door_images = {}
RESIZED_IMAGE_CACHE = {}
DOOR_ORIENTATION_CACHE = {}
OBJECT_ASSET_FOLDER = Path("assets/objects")
room_object_images = []