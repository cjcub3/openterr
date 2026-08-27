from pathlib import Path
import json
import numpy as np
from PIL import Image

from config import (
    BBOX,
    HEIGHTMAP_FILE,
    TERRAIN_WIDTH,
    TERRAIN_HEIGHT,
    HEIGHT_COST,
    SLOPE_COST,
    TERRAIN_COST_EXPONENT,
    LAND_GRADIENT,
)
from maphelpers import load_heightmap, heightmap_to_color


class MapData:

    def __init__(
        self,
        heights,
        land,
        slope,
        terrain_cost,
        base_rgba,
        bbox,
    ):
        self.heights = heights
        self.land = land
        self.water = ~land
        self.slope = slope
        self.terrain_cost = terrain_cost
        self.base_rgba = base_rgba
        self.bbox = bbox

        self.height, self.width = heights.shape

    @classmethod
    def generate(
        cls,
        filename,
        bbox,
        resolution,
    ):
        """Generate all map data from the source GeoTIFF."""

        heights = load_heightmap(
            filename,
            bbox=bbox,
            resolution=resolution,
        ).astype(np.float32)

        land = heights >= 0

        grad_y, grad_x = np.gradient(heights)

        slope = np.sqrt(
            grad_x * grad_x +
            grad_y * grad_y
        ).astype(np.float32)

        # -------------------------
        # Terrain cost
        # -------------------------

        terrain_cost = np.full(
            heights.shape,
            np.inf,
            dtype=np.float32,
        )

        land_heights = heights[land]
        max_height = max(
            float(np.max(land_heights)),
            1.0,
        )

        height_norm = np.clip(
            heights / max_height,
            0,
            1,
        )

        land_slopes = slope[land]
        slope_scale = max(
            float(np.percentile(land_slopes, 95)),
            1.0,
        )

        slope_norm = np.clip(
            slope / slope_scale,
            0,
            1,
        )

        terrain_cost[land] = (
            1
            + HEIGHT_COST
              * height_norm[land] ** TERRAIN_COST_EXPONENT
            + SLOPE_COST
              * slope_norm[land] ** TERRAIN_COST_EXPONENT
        )

        # -------------------------
        # Base map colours
        # -------------------------

        base_rgba = heightmap_to_color(
            heights,
            gradient=LAND_GRADIENT,
        )

        return cls(
            heights,
            land,
            slope,
            terrain_cost,
            base_rgba,
            bbox,
        )

    def save(self, directory):

        directory = Path(directory)
        directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        np.save(
            directory / "heights.npy",
            self.heights,
        )

        np.save(
            directory / "land.npy",
            self.land,
        )

        np.save(
            directory / "slope.npy",
            self.slope,
        )

        np.save(
            directory / "terrain_cost.npy",
            self.terrain_cost,
        )

        Image.fromarray(
            self.base_rgba
        ).save(
            directory / "base.png"
        )

        metadata = {
            "bbox": self.bbox,
            "width": self.width,
            "height": self.height,
        }

        with open(
            directory / "metadata.json",
            "w",
        ) as f:
            json.dump(metadata, f)

    @classmethod
    def load(cls, directory):

        directory = Path(directory)

        with open(
            directory / "metadata.json"
        ) as f:
            metadata = json.load(f)

        heights = np.load(
            directory / "heights.npy"
        )

        land = np.load(
            directory / "land.npy"
        )

        slope = np.load(
            directory / "slope.npy"
        )

        terrain_cost = np.load(
            directory / "terrain_cost.npy"
        )

        base_rgba = np.array(
            Image.open(
                directory / "base.png"
            )
        )

        return cls(
            heights,
            land,
            slope,
            terrain_cost,
            base_rgba,
            tuple(metadata["bbox"]),
        )