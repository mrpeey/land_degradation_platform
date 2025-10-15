import os
from typing import Any, Dict

import psycopg2
from psycopg2.extras import RealDictCursor


def connect_postgis():
    """Create a connection to PostGIS using env vars.

    Env:
      DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT
    """
    conn = psycopg2.connect(
        dbname=os.getenv("DB_NAME", "terra_genesis_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        cursor_factory=RealDictCursor,
    )
    return conn


def insert_geospatial_data(conn, geom_wkt: str, properties: Dict[str, Any]) -> None:
    """Insert a geometry WKT and a JSON properties dict into a land_data table.

    The land_data table must exist with columns:
      - geom geometry(Geometry, 4326)
      - properties jsonb
    """
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO land_data (geom, properties)
            VALUES (ST_GeomFromText(%s, 4326), %s);
            """,
            (geom_wkt, properties),
        )
        conn.commit()
