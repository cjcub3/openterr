from map_data import MapData

map_data = MapData.generate(
    "geofiles/europe.tif",
    bbox=(-11, 35, 29, 71),
    resolution=(1000, 800),
)

map_data.save("maps/europe")