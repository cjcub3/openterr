import numpy as np
import arcade
from PIL import Image

from config import (
    PLAYER_COLOUR,
    FRONTLINE_COLOUR,
    PIXEL_SIZE,
    TERRAIN_WIDTH,
    TERRAIN_HEIGHT,
    CHUNK_SIZE,
    NUM_CHUNKS_X,
    NUM_CHUNKS_Y,
    DIRECTIONS_4,
)
from territory import Territory


class TerritoryChunk:

    def __init__(self, cx, cy):

        self.cx = cx
        self.cy = cy

        self.x0 = cx * CHUNK_SIZE
        self.y0 = cy * CHUNK_SIZE

        self.width = min(
            CHUNK_SIZE,
            TERRAIN_WIDTH - self.x0,
        )

        self.height = min(
            CHUNK_SIZE,
            TERRAIN_HEIGHT - self.y0,
        )

        self.rgba = np.zeros(
            (self.height, self.width, 4),
            dtype=np.uint8,
        )

        # IMPORTANT:
        # Every chunk gets its own unique atlas texture.
        self.texture = arcade.Texture.create_empty(
            name=f"territory_chunk_{cx}_{cy}",
            size=(self.width, self.height),
        )

        self.sprite = arcade.Sprite(
            self.texture,
            scale=PIXEL_SIZE,
        )

        self.sprite.center_x = (
            self.x0 + self.width / 2
        ) * PIXEL_SIZE

        self.sprite.center_y = (
            TERRAIN_HEIGHT
            - self.y0
            - self.height / 2
        ) * PIXEL_SIZE


class TerritoryRenderer:
    """Renders dynamic territory using independent 32x32 texture chunks.

    The actual territory/frontline state remains in Territory and
    Expansion. This class only caches their visual representation.

    Only chunks affected by a territory/frontline change are rebuilt.
    """

    def __init__(self):
        self.chunks = {}
        self.dirty_chunks = set()

        self.sprite_list = arcade.SpriteList()

        for cy in range(NUM_CHUNKS_Y):
            for cx in range(NUM_CHUNKS_X):
                chunk = TerritoryChunk(cx, cy)
                self.chunks[(cx, cy)] = chunk
                self.sprite_list.append(chunk.sprite)

    # -----------------------------------------------------------------
    # Dirty-chunk management
    # -----------------------------------------------------------------

    def mark_dirty(self, x, y):
        """Mark the chunk containing map pixel (x, y) for rebuilding."""
        if not (
            0 <= x < TERRAIN_WIDTH
            and 0 <= y < TERRAIN_HEIGHT
        ):
            return

        cx = x // CHUNK_SIZE
        cy = y // CHUNK_SIZE

        self.dirty_chunks.add((cx, cy))

    def mark_pixel_changed(self, x, y):
        """Mark a changed pixel and all pixels whose 4-neighbour
        frontline status can have been affected.

        The extra neighbouring chunks are cheap because dirty_chunks is
        a set, so many changed pixels in one chunk still cause only one
        rebuild.
        """
        self.mark_dirty(x, y)

        for dx, dy in DIRECTIONS_4:
            self.mark_dirty(x + dx, y + dy)

    def mark_all_dirty(self):
        """Mark every chunk dirty. Used only for initial construction
        or a complete visual refresh."""
        self.dirty_chunks = set(self.chunks.keys())

    # -----------------------------------------------------------------
    # Chunk construction
    # -----------------------------------------------------------------

    def rebuild_chunk(
        self,
        cx,
        cy,
        territory: Territory,
        frontline,
    ):
        """Rebuild one 32x32 (or edge-sized) chunk."""

        chunk = self.chunks[(cx, cy)]

        x0 = chunk.x0
        y0 = chunk.y0
        x1 = x0 + chunk.width
        y1 = y0 + chunk.height

        rgba = chunk.rgba
        rgba.fill(0)

        owners = territory.owner[y0:y1, x0:x1]
        frontline_view = frontline[y0:y1, x0:x1]

        # Normal territory.
        owned = owners == 1
        rgba[owned] = PLAYER_COLOUR

        # Frontline is drawn over the territory colour.
        rgba[frontline_view] = FRONTLINE_COLOUR

        # Recreate ONLY this tiny texture.
        image = Image.fromarray(rgba, mode="RGBA")
        chunk.texture.image = image

        self.sprite_list.atlas.update_texture_image(
            chunk.texture
        )

    def initialize(
        self,
        territory: Territory,
        frontline,
    ):
        """Build the initial visual state.

        This is called after the starting territory and frontline have
        been created, so the player is visible before the first attack.
        """
        self.mark_all_dirty()
        self.update(territory, frontline)

    def update(
        self,
        territory: Territory,
        frontline,
    ):
        """Rebuild only chunks that have changed since the last update."""

        if not self.dirty_chunks:
            return

        # Take a snapshot so the set can safely be reused.
        dirty = tuple(self.dirty_chunks)
        self.dirty_chunks.clear()

        for cx, cy in dirty:
            self.rebuild_chunk(
                cx,
                cy,
                territory,
                frontline,
            )

    def draw(self):
        self.sprite_list.draw(pixelated=True)
