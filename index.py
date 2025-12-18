from datetime import datetime
import requests
import geopandas as gpd
from shapely.geometry import shape

QUADRANT_API = 'https://data.calgary.ca/resource/g2n2-qnvh.json'
SOLAR_API = 'https://data.calgary.ca/resource/tbsv-89ps.json'


def create_gfd(api, feature):
    response = requests.get(api)
    response.raise_for_status()

    geojson = response.json()
    gdf = gpd.GeoDataFrame(
        geojson,
        geometry=[shape(row[feature]) for row in geojson],
        crs="EPSG:4326"
    )
    return gdf


solar_gdf = create_gfd(SOLAR_API, "geom")
quadrant_gdf = create_gfd(QUADRANT_API, "multipolygon")

solar_in_quadrant = gpd.sjoin(
    solar_gdf,
    quadrant_gdf,
    predicate="within",
    how="inner"
)
solar_in_quadrant = solar_in_quadrant[['facility_name', 'facility_address',
                                       'geom', 'rated_capacity', 'geometry', 'index_right', 'quadrant', 'multipolygon']]

filtered_SQ = solar_in_quadrant[solar_in_quadrant["quadrant"].isin([
                                                                   "NW", "SW"])]
fsq_json = filtered_SQ.to_json()

print(fsq_json)
