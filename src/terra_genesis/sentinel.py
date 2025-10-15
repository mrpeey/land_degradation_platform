import os

from sentinelhub import (
    BBox,
    DataCollection,
    MimeType,
    SentinelHubRequest,
    SHConfig,
)


def _config_from_env() -> SHConfig:
    cfg = SHConfig()
    cfg.instance_id = os.getenv("SH_INSTANCE_ID") or cfg.instance_id
    cfg.sh_client_id = os.getenv("SH_CLIENT_ID") or cfg.sh_client_id
    cfg.sh_client_secret = os.getenv("SH_CLIENT_SECRET") or cfg.sh_client_secret
    return cfg


def request_sentinel2_rgb(data_folder: str, bbox_coords: tuple, size=(512, 512)):
    """Request an RGB (B08,B04,B03) image and optionally save it to data_folder."""
    cfg = _config_from_env()
    bbox = BBox(tuple(bbox_coords), crs="EPSG:4326")
    request = SentinelHubRequest(
        data_folder=data_folder,
        evalscript="//VERSION=3\nreturn [B08, B04, B03];",
        input_data=[SentinelHubRequest.input_data(DataCollection.SENTINEL2_L2A)],
        responses=[SentinelHubRequest.output_response("default", MimeType.TIFF)],
        bbox=bbox,
        size=size,
        config=cfg,
    )
    return request.get_data(save_data=True)
