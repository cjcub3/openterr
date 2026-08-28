from map_data import MapData

# this file is useless unless you want to generate a new map from a geotiff, which is obviously too large to upload on github
# if you would like to create your own map, get a geotiff, put it in the relevant directory and run this script

map_data = MapData.generate(
    "geofiles/europe.tif",
    bbox=(-11, 35, 29, 71),
    resolution=(1000, 800),
)

map_data.save("maps/europe")
