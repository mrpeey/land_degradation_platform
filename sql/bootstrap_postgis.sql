-- Enable PostGIS extension (requires superuser or appropriate privileges)
CREATE EXTENSION IF NOT EXISTS postgis;

-- Core table for geospatial features and arbitrary properties
CREATE TABLE IF NOT EXISTS land_data (
    id SERIAL PRIMARY KEY,
    geom geometry(Geometry, 4326) NOT NULL,
    properties JSONB NOT NULL DEFAULT '{}'
);

-- Helpful index for spatial queries
CREATE INDEX IF NOT EXISTS land_data_geom_gix
    ON land_data USING GIST (geom);
