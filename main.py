import arcade

from config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    WINDOW_TITLE,
    TERRAIN_WIDTH,
    TERRAIN_HEIGHT,
    PIXEL_SIZE,
    START_LAT,
    START_LON,
    PLAYER_COLOUR,
    TERRITORY_RENDER_INTERVAL
)

from map_data import MapData
from player import Player
from territory import Territory
from expansion import Expansion
from terrain_renderer import TerrainRenderer
from territory_renderer import TerritoryRenderer
from ui_renderer import UIRenderer
from maphelpers import latlon_to_pixel


class Game(arcade.Window):

    def __init__(self):
        super().__init__(
            SCREEN_WIDTH,
            SCREEN_HEIGHT,
            WINDOW_TITLE,
            resizable=True,
            update_rate=1 / 60,
        )

        self.background_color = arcade.color.ARSENIC

        # ---------------------------------------------------------
        # Static world data
        # ---------------------------------------------------------
        self.map = MapData.load("maps/europe")

        # ---------------------------------------------------------
        # Dynamic game state
        # ---------------------------------------------------------
        self.territory = Territory()

        self.player = Player(player_id=1)

        self.expansion = Expansion(
            self.player,
            self.map,
            self.territory,
        )

        # Starting position.
        start_x, start_y = latlon_to_pixel(
            START_LAT,
            START_LON,
            self.map.bbox,
            TERRAIN_WIDTH,
            TERRAIN_HEIGHT,
        )

        self.territory.create_starting_territory(
            start_x,
            start_y,
            self.player.id,
            radius=3.5,
            land_mask=self.map.land,
        )

        # The starting territory must exist before the initial
        # frontline is calculated and before the territory renderer
        # builds its first set of chunks.
        self.expansion.initialize_frontline()

        # ---------------------------------------------------------
        # Renderers
        # ---------------------------------------------------------
        self.terrain_renderer = TerrainRenderer(self.map)
        self.territory_renderer = TerritoryRenderer()
        self.territory_render_timer = 0

        self.ui_camera = arcade.Camera2D()
        self.ui = UIRenderer(
            self.player,
            self.height,
        )

        # Initial territory texture.
        self.territory_renderer.initialize(
            self.territory,
            self.expansion.frontline_mask,
        )

        # ---------------------------------------------------------
        # World camera
        # ---------------------------------------------------------
        self.camera = arcade.Camera2D()

        self.camera.zoom = 0.1
        self.camera.position = (
            (TERRAIN_WIDTH * PIXEL_SIZE) / 2,
            (TERRAIN_HEIGHT * PIXEL_SIZE) / 2,
        )

        self.is_dragging = False

    # =============================================================
    # Simulation
    # =============================================================

    def on_update(self, delta_time):
        self.expansion.update(delta_time)

        # Mark changed pixels immediately. The renderer keeps dirty
        # chunks pending until the next permitted render update.
        # This is important because changed_pixels is cleared at the
        # start of the next Expansion.update().
        for x, y in self.expansion.changed_pixels:
            self.territory_renderer.mark_pixel_changed(x, y)

        # Rebuild dirty chunks at the configured visual update rate.
        # This is independent of whether the expansion happened to
        # produce changes on this particular frame.
        self.territory_render_timer += delta_time

        if (
            self.territory_renderer.dirty_chunks
            and self.territory_render_timer >= TERRITORY_RENDER_INTERVAL
        ):
            self.territory_renderer.update(
                self.territory,
                self.expansion.frontline_mask,
            )

            self.territory_render_timer = 0

        self.ui.update()

    # =============================================================
    # Rendering
    # =============================================================

    def on_draw(self):
        self.clear()

        self.camera.use()

        self.terrain_renderer.draw()
        self.territory_renderer.draw()

        self.ui_camera.use()
        self.ui.draw()

    # =============================================================
    # Input
    # =============================================================

    def on_mouse_press(self, x, y, button, modifiers):
        if button == arcade.MOUSE_BUTTON_LEFT:
            self.is_dragging = True

        elif button == arcade.MOUSE_BUTTON_RIGHT:
            # Send another fraction of the population.
            self.player.send_troops()
            self.expansion.start()

    def on_mouse_release(self, x, y, button, modifiers):
        if button == arcade.MOUSE_BUTTON_LEFT:
            self.is_dragging = False

    # =============================================================
    # Camera
    # =============================================================

    def clamp_camera(self):
        map_width = TERRAIN_WIDTH * PIXEL_SIZE
        map_height = TERRAIN_HEIGHT * PIXEL_SIZE

        visible_w = self.width / self.camera.zoom
        visible_h = self.height / self.camera.zoom

        margin_x = visible_w * 0.4
        margin_y = visible_h * 0.4

        target_x, target_y = self.camera.position

        min_x = -margin_x
        max_x = map_width + margin_x
        min_y = -margin_y
        max_y = map_height + margin_y

        self.camera.position = (
            max(min_x, min(target_x, max_x)),
            max(min_y, min(target_y, max_y)),
        )

    def on_resize(self, width, height):
        super().on_resize(width, height)

        self.camera.match_window(
            viewport=True,
            projection=True,
        )

        self.ui_camera = arcade.Camera2D()

        self.ui.on_resize(height)

        self.clamp_camera()

    def on_mouse_drag(
        self,
        x,
        y,
        dx,
        dy,
        buttons,
        modifiers,
    ):
        if not self.is_dragging:
            return

        target_x = (
            self.camera.position[0]
            - dx / self.camera.zoom
        )

        target_y = (
            self.camera.position[1]
            - dy / self.camera.zoom
        )

        self.camera.position = (
            target_x,
            target_y,
        )

        self.clamp_camera()

    def on_mouse_scroll(
        self,
        x,
        y,
        scroll_x,
        scroll_y,
    ):
        zoom_factor = (
            1.1
            if scroll_y > 0
            else 0.9
        )

        target_zoom = (
            self.camera.zoom * zoom_factor
        )

        if not 0.05 <= target_zoom <= 30.0:
            return

        world_mouse_before = (
            self.camera.unproject((x, y))
        )

        self.camera.zoom = target_zoom

        world_mouse_after = (
            self.camera.unproject((x, y))
        )

        dx = (
            world_mouse_before[0]
            - world_mouse_after[0]
        )

        dy = (
            world_mouse_before[1]
            - world_mouse_after[1]
        )

        self.camera.position = (
            self.camera.position[0] + dx,
            self.camera.position[1] + dy,
        )

        self.clamp_camera()


if __name__ == "__main__":
    game = Game()
    arcade.run()
