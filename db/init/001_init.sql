CREATE EXTENSION IF NOT EXISTS postgis;

-- Basic gazetteer tables for demo
CREATE TABLE IF NOT EXISTS cities (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  geometry geometry(Point, 4326) NOT NULL
);

CREATE TABLE IF NOT EXISTS regions (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  geometry geometry(Polygon, 4326) NOT NULL
);

CREATE TABLE IF NOT EXISTS places (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  category TEXT NOT NULL,
  style TEXT,
  region TEXT,
  geometry geometry(Point, 4326) NOT NULL
);

CREATE INDEX IF NOT EXISTS cities_geom_idx ON cities USING GIST (geometry);
CREATE INDEX IF NOT EXISTS regions_geom_idx ON regions USING GIST (geometry);
CREATE INDEX IF NOT EXISTS places_geom_idx ON places USING GIST (geometry);

-- Seed demo data for Netherlands
INSERT INTO cities (name, geometry) VALUES
('Almere', ST_SetSRID(ST_Point(5.2647, 52.3508), 4326)),
('Lelystad', ST_SetSRID(ST_Point(5.4753, 52.5185), 4326)),
('Zeewolde', ST_SetSRID(ST_Point(5.5417, 52.3300), 4326)),
('Dronten', ST_SetSRID(ST_Point(5.7167, 52.5167), 4326)),
('Urk', ST_SetSRID(ST_Point(5.6000, 52.6667), 4326)),
('Emmeloord', ST_SetSRID(ST_Point(5.7500, 52.7167), 4326))
ON CONFLICT DO NOTHING;

-- Flevoland region (approximate polygon)
INSERT INTO regions (name, geometry)
VALUES
('Flevoland', ST_SetSRID(ST_MakePolygon(ST_GeomFromText('LINESTRING(5.2 52.2, 6.0 52.2, 6.0 53.0, 5.2 53.0, 5.2 52.2)')), 4326))
ON CONFLICT DO NOTHING;

-- Sample places in Almere and Flevoland
INSERT INTO places (name, category, style, region, geometry) VALUES
-- Parks and Recreation
('Almere Stad Park', 'park', 'Urban', 'Almere', ST_SetSRID(ST_Point(5.2647, 52.3508), 4326)),
('Lelystad Nature Park', 'park', 'Natural', 'Lelystad', ST_SetSRID(ST_Point(5.4753, 52.5185), 4326)),
('Zeewolde Forest', 'park', 'Forest', 'Zeewolde', ST_SetSRID(ST_Point(5.5417, 52.3300), 4326)),
('Almere Beach', 'park', 'Beach', 'Almere', ST_SetSRID(ST_Point(5.2200, 52.3800), 4326)),

-- Heritage Sites
('Almere Museum', 'heritage_site', 'Modern', 'Almere', ST_SetSRID(ST_Point(5.2700, 52.3550), 4326)),
('Lelystad Aviation Museum', 'heritage_site', 'Aviation', 'Lelystad', ST_SetSRID(ST_Point(5.4800, 52.5200), 4326)),
('Urk Lighthouse', 'heritage_site', 'Historic', 'Urk', ST_SetSRID(ST_Point(5.6000, 52.6667), 4326)),
('Flevoland Polder Museum', 'heritage_site', 'Agricultural', 'Lelystad', ST_SetSRID(ST_Point(5.4900, 52.5150), 4326)),

-- Wildlife and Nature
('Oostvaardersplassen', 'wildlife_sanctuary', 'Wetland', 'Lelystad', ST_SetSRID(ST_Point(5.4000, 52.4500), 4326)),
('Almere Forest Reserve', 'wildlife_sanctuary', 'Forest', 'Almere', ST_SetSRID(ST_Point(5.2800, 52.3600), 4326)),
('Zeewolde Bird Sanctuary', 'wildlife_sanctuary', 'Bird', 'Zeewolde', ST_SetSRID(ST_Point(5.5500, 52.3350), 4326)),

-- Schools and Education
('Almere University', 'school', 'University', 'Almere', ST_SetSRID(ST_Point(5.2650, 52.3510), 4326)),
('Lelystad Technical College', 'school', 'Technical', 'Lelystad', ST_SetSRID(ST_Point(5.4750, 52.5180), 4326)),
('Zeewolde Primary School', 'school', 'Primary', 'Zeewolde', ST_SetSRID(ST_Point(5.5420, 52.3305), 4326))
ON CONFLICT DO NOTHING;


