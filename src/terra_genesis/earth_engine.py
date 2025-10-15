import ee


def initialize():
    """Initialize the Earth Engine client.

    Assumes the environment is already authenticated (user or service account).
    """
    try:
        ee.Initialize()
    except Exception as e:
        raise RuntimeError(
            "Earth Engine initialization failed. Ensure authentication is complete."
        ) from e


def get_ndvi_image(aoi: ee.Geometry) -> ee.Image:
    """Fetch mean NDVI for the given AOI and time range (2024-01-01 to 2024-12-31)."""
    image = (
        ee.ImageCollection("MODIS/006/MOD13A2")
        .filterDate("2024-01-01", "2024-12-31")
        .filterBounds(aoi)
        .select("NDVI")
        .mean()
    )
    return image.clip(aoi)
