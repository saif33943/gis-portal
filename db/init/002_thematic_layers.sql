-- Thematic layers for Dutch municipalities
-- Energy labels and building maintenance data

-- Buildings table with energy labels
CREATE TABLE IF NOT EXISTS buildings (
    id SERIAL PRIMARY KEY,
    name TEXT,
    address TEXT,
    building_type TEXT NOT NULL,
    energy_label TEXT CHECK (energy_label IN ('A+++', 'A++', 'A+', 'A', 'B', 'C', 'D', 'E', 'F', 'G')),
    construction_year INTEGER,
    floor_area_m2 DECIMAL(10,2),
    geometry geometry(Polygon, 4326) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Maintenance records
CREATE TABLE IF NOT EXISTS maintenance_records (
    id SERIAL PRIMARY KEY,
    building_id INTEGER REFERENCES buildings(id) ON DELETE CASCADE,
    maintenance_type TEXT NOT NULL,
    description TEXT,
    priority TEXT CHECK (priority IN ('low', 'medium', 'high', 'critical')),
    status TEXT CHECK (status IN ('pending', 'in_progress', 'completed', 'cancelled')),
    estimated_cost DECIMAL(10,2),
    scheduled_date DATE,
    completed_date DATE,
    assigned_to TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Energy consumption data
CREATE TABLE IF NOT EXISTS energy_consumption (
    id SERIAL PRIMARY KEY,
    building_id INTEGER REFERENCES buildings(id) ON DELETE CASCADE,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL,
    electricity_kwh DECIMAL(10,2),
    gas_m3 DECIMAL(10,2),
    water_m3 DECIMAL(10,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(building_id, year, month)
);

-- Infrastructure assets
CREATE TABLE IF NOT EXISTS infrastructure (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    asset_type TEXT NOT NULL,
    condition_rating INTEGER CHECK (condition_rating BETWEEN 1 AND 5),
    installation_date DATE,
    last_inspection_date DATE,
    next_inspection_date DATE,
    geometry geometry(Geometry, 4326) NOT NULL,
    properties JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes
CREATE INDEX IF NOT EXISTS buildings_geom_idx ON buildings USING GIST (geometry);
CREATE INDEX IF NOT EXISTS buildings_energy_label_idx ON buildings (energy_label);
CREATE INDEX IF NOT EXISTS buildings_type_idx ON buildings (building_type);
CREATE INDEX IF NOT EXISTS maintenance_building_idx ON maintenance_records (building_id);
CREATE INDEX IF NOT EXISTS maintenance_status_idx ON maintenance_records (status);
CREATE INDEX IF NOT EXISTS energy_building_idx ON energy_consumption (building_id);
CREATE INDEX IF NOT EXISTS infrastructure_geom_idx ON infrastructure USING GIST (geometry);
CREATE INDEX IF NOT EXISTS infrastructure_type_idx ON infrastructure (asset_type);

-- Sample data for Almere/Flevoland region
INSERT INTO buildings (name, address, building_type, energy_label, construction_year, floor_area_m2, geometry) VALUES
('Almere City Hall', 'Stadhuisplein 1, Almere', 'government', 'A', 1988, 15000.0, ST_SetSRID(ST_GeomFromText('POLYGON((5.2647 52.3508, 5.2657 52.3508, 5.2657 52.3518, 5.2647 52.3518, 5.2647 52.3508))'), 4326)),
('Almere Library', 'Bibliotheekweg 1, Almere', 'cultural', 'B', 1995, 8000.0, ST_SetSRID(ST_GeomFromText('POLYGON((5.2667 52.3508, 5.2677 52.3508, 5.2677 52.3518, 5.2667 52.3518, 5.2667 52.3508))'), 4326)),
('Almere Hospital', 'Hospitaalweg 1, Almere', 'healthcare', 'C', 2000, 25000.0, ST_SetSRID(ST_GeomFromText('POLYGON((5.2687 52.3508, 5.2697 52.3508, 5.2697 52.3518, 5.2687 52.3518, 5.2687 52.3508))'), 4326)),
('Residential Complex A', 'Woonstraat 1, Almere', 'residential', 'A+', 2010, 5000.0, ST_SetSRID(ST_GeomFromText('POLYGON((5.2707 52.3508, 5.2717 52.3508, 5.2717 52.3518, 5.2707 52.3518, 5.2707 52.3508))'), 4326)),
('Shopping Center', 'Winkelcentrum 1, Almere', 'commercial', 'B', 2005, 12000.0, ST_SetSRID(ST_GeomFromText('POLYGON((5.2727 52.3508, 5.2737 52.3508, 5.2737 52.3518, 5.2727 52.3518, 5.2727 52.3508))'), 4326))
ON CONFLICT DO NOTHING;

-- Sample maintenance records
INSERT INTO maintenance_records (building_id, maintenance_type, description, priority, status, estimated_cost, scheduled_date, assigned_to) VALUES
(1, 'roof_inspection', 'Annual roof inspection and gutter cleaning', 'medium', 'pending', 2500.00, '2024-06-15', 'inspector'),
(2, 'hvac_maintenance', 'HVAC system maintenance and filter replacement', 'high', 'in_progress', 5000.00, '2024-05-20', 'technician'),
(3, 'electrical_inspection', 'Electrical safety inspection', 'critical', 'completed', 3000.00, '2024-04-10', 'electrician'),
(4, 'window_replacement', 'Energy-efficient window replacement', 'medium', 'pending', 15000.00, '2024-07-01', 'contractor'),
(5, 'parking_repair', 'Parking lot surface repair', 'low', 'pending', 8000.00, '2024-08-15', 'contractor')
ON CONFLICT DO NOTHING;

-- Sample energy consumption data
INSERT INTO energy_consumption (building_id, year, month, electricity_kwh, gas_m3, water_m3) VALUES
(1, 2024, 1, 45000.0, 12000.0, 800.0),
(1, 2024, 2, 42000.0, 11000.0, 750.0),
(2, 2024, 1, 25000.0, 8000.0, 500.0),
(2, 2024, 2, 23000.0, 7500.0, 480.0),
(3, 2024, 1, 80000.0, 25000.0, 1500.0),
(3, 2024, 2, 75000.0, 23000.0, 1400.0)
ON CONFLICT DO NOTHING;

-- Sample infrastructure
INSERT INTO infrastructure (name, asset_type, condition_rating, installation_date, last_inspection_date, next_inspection_date, geometry, properties) VALUES
('Almere Bridge', 'bridge', 4, '1990-01-01', '2023-06-15', '2024-06-15', ST_SetSRID(ST_GeomFromText('LINESTRING(5.2647 52.3508, 5.2657 52.3518)'), 4326), '{"length_m": 150, "material": "steel"}'),
('Main Water Pump', 'pump_station', 3, '1995-03-15', '2023-12-01', '2024-12-01', ST_SetSRID(ST_GeomFromText('POINT(5.2667 52.3528)'), 4326), '{"capacity_lps": 500, "power_kw": 75}'),
('Solar Farm', 'renewable_energy', 5, '2020-08-20', '2024-01-15', '2025-01-15', ST_SetSRID(ST_GeomFromText('POLYGON((5.2687 52.3528, 5.2707 52.3528, 5.2707 52.3548, 5.2687 52.3548, 5.2687 52.3528))'), 4326), '{"capacity_mw": 2.5, "panels": 10000}'),
('Waste Treatment Plant', 'waste_management', 4, '1998-11-10', '2023-09-20', '2024-09-20', ST_SetSRID(ST_GeomFromText('POINT(5.2727 52.3528)'), 4326), '{"capacity_tpd": 500, "technology": "anaerobic_digestion"}')
ON CONFLICT DO NOTHING;
