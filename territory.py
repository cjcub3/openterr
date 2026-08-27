import numpy as np

from config import TERRAIN_WIDTH, TERRAIN_HEIGHT


class Territory:
    """Stores ownership of every map pixel.

    Values:
        0 = wilderness
        1+ = player IDs
    """

    def __init__(self, width=TERRAIN_WIDTH, height=TERRAIN_HEIGHT):
        self.width = width
        self.height = height

        self.owner = np.zeros(
            (height, width),
            dtype=np.uint8,
        )

    def is_owned(self, x, y):
        return self.owner[y, x] != 0

    def is_owned_by(self, x, y, player_id):
        return self.owner[y, x] == player_id

    def capture(self, x, y, player_id):
        self.owner[y, x] = player_id

    def create_starting_territory(
        self,
        x,
        y,
        player_id,
        radius,
        land_mask,
    ):
        """Create a circular starting territory, restricted to land."""
        yy, xx = np.ogrid[
            :self.height,
            :self.width,
        ]

        mask = (
            (xx - x) ** 2 +
            (yy - y) ** 2
            <= radius ** 2
        )

        mask &= land_mask
        self.owner[mask] = player_id
