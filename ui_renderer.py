import arcade

from config import TROOP_FRACTION
from player import Player


class UIRenderer:
    """HUD for player statistics."""

    def __init__(self, player: Player, height):
        self.player = player

        self.population_text = arcade.Text(
            "",
            20,
            height - 40,
            font_size=18,
        )

        self.troops_text = arcade.Text(
            "",
            20,
            height - 70,
            font_size=18,
        )

        self.attack_ratio_text = arcade.Text(
            "",
            20,
            height - 100,
            font_size=18,
        )

        self.update()

    def update(self):
        self.population_text.text = (
            f"Population: {self.player.population:,}"
        )

        self.troops_text.text = (
            f"Troops: {self.player.active_troops:,}"
        )

        self.attack_ratio_text.text = (
            f"Attack ratio: {TROOP_FRACTION:.0%}"
        )

    def on_resize(self, height):
        self.population_text.y = height - 40
        self.troops_text.y = height - 70
        self.attack_ratio_text.y = height - 100

    def draw(self):
        self.population_text.draw()
        self.troops_text.draw()
        self.attack_ratio_text.draw()
