import arcade
from PIL import Image

from config import PIXEL_SIZE, TERRAIN_WIDTH, TERRAIN_HEIGHT
from map_data import MapData


class TerrainRenderer:
    """Draws the immutable base terrain."""

    def __init__(self, map_data: MapData):
        image = Image.fromarray(map_data.base_rgba)

        texture = arcade.Texture(image)
        self.sprite = arcade.Sprite(texture)

        self.sprite.scale = PIXEL_SIZE
        self.sprite.center_x = (
            TERRAIN_WIDTH * PIXEL_SIZE
        ) / 2
        self.sprite.center_y = (
            TERRAIN_HEIGHT * PIXEL_SIZE
        ) / 2

        self.sprite_list = arcade.SpriteList()
        self.sprite_list.append(self.sprite)

    def draw(self):
        self.sprite_list.draw(pixelated=True)