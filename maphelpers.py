import numpy as np
import rasterio
from rasterio.vrt import WarpedVRT
from rasterio.transform import from_bounds
from rasterio.enums import Resampling

def load_heightmap(
    filename,
    bbox,
    resolution,
    bbox_crs="EPSG:4326",
    resampling=Resampling.bilinear
):
    """
    Load a geographic region from a GeoTIFF and resample it
    to a specified resolution.

    Parameters
    ----------
    filename : str
        Path to the GeoTIFF.

    bbox : tuple
        (min_x, min_y, max_x, max_y)

        If bbox_crs is EPSG:4326, these are:
        (min_longitude, min_latitude,
         max_longitude, max_latitude)

    resolution : tuple
        (width, height) of the resulting heightmap.

    bbox_crs : str
        CRS of the bounding box.

    resampling : rasterio.enums.Resampling
        Resampling method. Bilinear is generally appropriate
        for elevation data.

    Returns
    -------
    numpy.ndarray
        2D array of elevations in metres.
        Shape is (height, width).
    """

    min_x, min_y, max_x, max_y = bbox
    width, height = resolution

    with rasterio.open(filename) as src:
        # Create a virtual raster covering exactly our
        # requested bounding box at exactly our requested
        # resolution.
        transform = from_bounds(
            min_x,
            min_y,
            max_x,
            max_y,
            width,
            height
        )

        with WarpedVRT(
            src,
            crs=bbox_crs,
            transform=transform,
            width=width,
            height=height,
            resampling=resampling
        ) as vrt:

            heights = vrt.read(1)
    TERR_GAMMA = 0.2
    t = np.where(heights >= 0, heights ** TERR_GAMMA, heights)
    print("Extracted and ramped heights from", filename, str(bbox), str(resolution))
    return t / t.max()

def latlon_to_pixel(lat, lon, bbox, width, height):
    min_lon, min_lat, max_lon, max_lat = bbox

    x = (lon - min_lon) / (max_lon - min_lon) * width

    # Image/NumPy coordinates increase downward,
    # while latitude increases upward.
    y = (max_lat - lat) / (max_lat - min_lat) * height

    return int(x), int(y)

def apply_land_gradient(heights, mask, gradient, rgba):
    """
    Applies a height-positioned gradient to pixels selected by mask.
    """

    gradient_heights = np.array(
        [x[0] for x in gradient],
        dtype=np.float32
    )

    gradient_colours = np.array(
        [x[1] for x in gradient],
        dtype=np.float32
    )

    values = np.clip(heights[mask], 0, 1)

    # Find which two gradient points surround each height
    indices = np.searchsorted(
        gradient_heights,
        values,
        side="right"
    )

    indices = np.clip(
        indices,
        1,
        len(gradient) - 1
    )

    lower = indices - 1
    upper = indices

    h1 = gradient_heights[lower]
    h2 = gradient_heights[upper]

    c1 = gradient_colours[lower]
    c2 = gradient_colours[upper]

    t = (values - h1) / (h2 - h1)

    colours = c1 + (c2 - c1) * t[:, None]

    rgba[mask, :3] = colours.astype(np.uint8)

def fast_shift_2d(arr, num, axis=(0,1), fill_value=0):
    shift_y, shift_x = num
        
    # 1. Roll the array (under the hood C-memmove)
    result = np.roll(arr, num, axis=axis)
    
    # 2. Wipe the wrapped edge elements
    if shift_y > 0:
        result[:shift_y, :] = fill_value
    elif shift_y < 0:
        result[shift_y:, :] = fill_value
        
    # 3. Wipe wrapped column elements (Horizontal)
    if shift_x > 0:
        result[:, :shift_x] = fill_value
    elif shift_x < 0:
        result[:, shift_x:] = fill_value

    return result

def heightmap_to_color(heights, gradient):

    h, w = heights.shape

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, 3] = 255

    water = heights < 0
    land = ~water

    # Find coastline
    coastline = np.zeros_like(heights, dtype=bool)

    for dy, dx in [(0,1), (1,0), (0,-1), (-1,0)]:
        if dx == 0 and dy == 0:
            continue

        shifted = fast_shift_2d(
            heights,
            (dy, dx),
            axis=(0, 1)
        )

        coastline |= (
            (water & (shifted >= 0)) |
            (land & (shifted < 0))
        )

    coastal_water = water & coastline
    coastal_land = land & coastline
    deep_water = water & ~coastline
    interior_land = land & ~coastline

    # Deep water #4280B0
    rgba[deep_water, :3] = (0x42, 0x80, 0xB0)

    # Coastal water #7EAACB
    rgba[coastal_water, :3] = (0x7E, 0xAA, 0xCB)

    # Coastal land #CCCB9E
    rgba[coastal_land, :3] = (0xCC, 0xCB, 0x9E)

    # Gradient for interior land
    apply_land_gradient(
        heights,
        interior_land,
        gradient,
        rgba
    )

    return rgba

if __name__ == "__main__":
    TERRAIN_WIDTH = 1000
    TERRAIN_HEIGHT = 800

    heights = load_heightmap(
        "geofiles/europe.tif",
        bbox=(-11, 35, 29, 71),
        resolution=(TERRAIN_WIDTH, TERRAIN_HEIGHT)
    )

    print(heights.shape)
    print(heights.min())
    print(heights.max())