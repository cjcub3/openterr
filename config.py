# =========================
# Window
# =========================

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 600
WINDOW_TITLE = "Openfront"

# =========================
# Map
# =========================

TERRAIN_WIDTH = 1000
TERRAIN_HEIGHT = 800
PIXEL_SIZE = 10

HEIGHTMAP_FILE = "geofiles/europe.tif"
BBOX = (-11, 35, 29, 71)

# =========================
# Player
# =========================

START_LAT = 50
START_LON = 10
START_POPULATION = 2_000_000

TROOP_FRACTION = 0.20
CASUALTIES_PER_PIXEL = 5

PLAYER_COLOUR = (220, 60, 60, 110)
FRONTLINE_COLOUR = (255, 180, 60, 190)

CHUNK_SIZE = 32
NUM_CHUNKS_X = (
    TERRAIN_WIDTH + CHUNK_SIZE - 1
) // CHUNK_SIZE

NUM_CHUNKS_Y = (
    TERRAIN_HEIGHT + CHUNK_SIZE - 1
) // CHUNK_SIZE

# =========================
# Expansion
# =========================

HEIGHT_COST = 8.0
SLOPE_COST = 32.0
TERRAIN_COST_EXPONENT = 2.0

TROOP_REFERENCE = 1_000
TROOP_SPEED_EXPONENT = 0.5

TERRITORY_RENDER_INTERVAL = 1 / 30

# Precomputed movement distances for the 8 neighbours.
DIRECTIONS = (
    (-1,  0, 1.0),
    ( 1,  0, 1.0),
    ( 0, -1, 1.0),
    ( 0,  1, 1.0),
    (-1, -1, 1.41421356237),
    (-1,  1, 1.41421356237),
    ( 1, -1, 1.41421356237),
    ( 1,  1, 1.41421356237),
)
DIRECTIONS_4 = [(0,1), (1,0), (0,-1), (-1,0)]

# =========================
# Terrain rendering
# =========================

LAND_GRADIENT = [
    (0.00, (190, 202, 138)),
    (0.20, (190, 208, 138)),
    (0.40, (190, 214, 138)),
    (0.55, (190, 220, 138)),
    (0.65, (220, 203, 158)),
    (0.72, (226, 209, 164)),
    (0.80, (232, 215, 170)),
    (0.88, (238, 221, 176)),
    (0.94, (243, 243, 243)),
    (1.00, (245, 245, 245)),
]
