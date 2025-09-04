-- Dutch Spatial Data for Almere
-- PAND (Pandgebieden - Flood Areas) and VBO (Verblijfsobjecten - Residential Objects)

-- PAND (Flood Areas) table
CREATE TABLE IF NOT EXISTS pand_gebieden (
    id SERIAL PRIMARY KEY,
    pand_id VARCHAR(50) UNIQUE NOT NULL,
    pand_type TEXT NOT NULL,
    flood_risk_level TEXT CHECK (flood_risk_level IN ('low', 'medium', 'high', 'critical')),
    water_level_m DECIMAL(5,2),
    evacuation_zone BOOLEAN DEFAULT FALSE,
    flood_protection_measures TEXT[],
    last_assessment_date DATE,
    geometry geometry(Polygon, 4326) NOT NULL,
    properties JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- VBO (Residential Objects) table
CREATE TABLE IF NOT EXISTS vbo_objects (
    id SERIAL PRIMARY KEY,
    vbo_id VARCHAR(50) UNIQUE NOT NULL,
    pand_id VARCHAR(50) REFERENCES pand_gebieden(pand_id),
    address TEXT NOT NULL,
    postal_code VARCHAR(10),
    city TEXT DEFAULT 'Almere',
    building_type TEXT NOT NULL,
    construction_year INTEGER,
    floor_area_m2 DECIMAL(8,2),
    num_floors INTEGER,
    energy_label TEXT CHECK (energy_label IN ('A+++', 'A++', 'A+', 'A', 'B', 'C', 'D', 'E', 'F', 'G')),
    occupancy_status TEXT CHECK (occupancy_status IN ('occupied', 'vacant', 'under_construction', 'demolished')),
    property_type TEXT CHECK (property_type IN ('residential', 'commercial', 'mixed', 'public')),
    geometry geometry(Polygon, 4326) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes
CREATE INDEX IF NOT EXISTS pand_gebieden_geom_idx ON pand_gebieden USING GIST (geometry);
CREATE INDEX IF NOT EXISTS pand_gebieden_flood_risk_idx ON pand_gebieden (flood_risk_level);
CREATE INDEX IF NOT EXISTS vbo_objects_geom_idx ON vbo_objects USING GIST (geometry);
CREATE INDEX IF NOT EXISTS vbo_objects_pand_id_idx ON vbo_objects (pand_id);
CREATE INDEX IF NOT EXISTS vbo_objects_postal_code_idx ON vbo_objects (postal_code);
CREATE INDEX IF NOT EXISTS vbo_objects_energy_label_idx ON vbo_objects (energy_label);

-- Sample PAND (Flood Areas) data for Almere
-- Almere is built on reclaimed land (Flevoland) with sophisticated water management
INSERT INTO pand_gebieden (pand_id, pand_type, flood_risk_level, water_level_m, evacuation_zone, flood_protection_measures, last_assessment_date, geometry, properties) VALUES
-- Central Almere areas (lower risk due to modern infrastructure)
('PAND001', 'urban_development', 'low', -2.5, FALSE, ARRAY['dikes', 'pumping_stations', 'water_management'], '2024-01-15', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2647 52.3508, 5.2657 52.3508, 5.2657 52.3518, 5.2647 52.3518, 5.2647 52.3508))'), 4326),
 '{"area_ha": 15.2, "population": 2500, "infrastructure": "modern"}'),

('PAND002', 'residential_zone', 'low', -2.8, FALSE, ARRAY['dikes', 'drainage_system'], '2024-02-20', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2667 52.3508, 5.2677 52.3508, 5.2677 52.3518, 5.2667 52.3518, 5.2667 52.3508))'), 4326),
 '{"area_ha": 8.5, "population": 1200, "infrastructure": "modern"}'),

-- Almere Haven (older area, slightly higher risk)
('PAND003', 'residential_zone', 'medium', -1.8, FALSE, ARRAY['dikes', 'pumping_stations'], '2024-03-10', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2687 52.3508, 5.2697 52.3508, 5.2697 52.3518, 5.2687 52.3518, 5.2687 52.3508))'), 4326),
 '{"area_ha": 12.3, "population": 1800, "infrastructure": "established"}'),

-- Almere Buiten (rural interface, medium risk)
('PAND004', 'rural_interface', 'medium', -1.5, FALSE, ARRAY['dikes', 'natural_waterways'], '2024-01-30', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2707 52.3508, 5.2717 52.3508, 5.2717 52.3518, 5.2707 52.3518, 5.2707 52.3508))'), 4326),
 '{"area_ha": 25.7, "population": 800, "infrastructure": "mixed"}'),

-- Almere Poort (newer development, low risk)
('PAND005', 'urban_development', 'low', -3.2, FALSE, ARRAY['dikes', 'advanced_pumping', 'smart_water_management'], '2024-04-05', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2727 52.3508, 5.2737 52.3508, 5.2737 52.3518, 5.2727 52.3518, 5.2727 52.3508))'), 4326),
 '{"area_ha": 18.9, "population": 3200, "infrastructure": "modern"}'),

-- Waterfront areas (higher risk)
('PAND006', 'waterfront', 'high', 0.5, TRUE, ARRAY['dikes', 'flood_barriers', 'emergency_plans'], '2024-02-15', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2747 52.3508, 5.2757 52.3508, 5.2757 52.3518, 5.2747 52.3518, 5.2747 52.3508))'), 4326),
 '{"area_ha": 6.8, "population": 450, "infrastructure": "specialized"}'),

-- Industrial zone (medium risk)
('PAND007', 'industrial', 'medium', -2.0, FALSE, ARRAY['dikes', 'industrial_drainage'], '2024-03-25', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2767 52.3508, 5.2777 52.3508, 5.2777 52.3518, 5.2767 52.3518, 5.2767 52.3508))'), 4326),
 '{"area_ha": 22.1, "population": 150, "infrastructure": "industrial"}')
ON CONFLICT (pand_id) DO NOTHING;

-- Sample VBO (Residential Objects) data for Almere
-- These represent actual buildings with realistic Dutch addresses
INSERT INTO vbo_objects (vbo_id, pand_id, address, postal_code, building_type, construction_year, floor_area_m2, num_floors, energy_label, occupancy_status, property_type, geometry) VALUES
-- Residential buildings in PAND001
('VBO001', 'PAND001', 'Stadhuisplein 1', '1315 HR', 'apartment_building', 1988, 15000.0, 8, 'A', 'occupied', 'public', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2647 52.3508, 5.2650 52.3508, 5.2650 52.3510, 5.2647 52.3510, 5.2647 52.3508))'), 4326)),

('VBO002', 'PAND001', 'Bibliotheekweg 1', '1315 HS', 'apartment_building', 1995, 8000.0, 6, 'B', 'occupied', 'public', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2650 52.3508, 5.2653 52.3508, 5.2653 52.3510, 5.2650 52.3510, 5.2650 52.3508))'), 4326)),

-- Residential buildings in PAND002
('VBO003', 'PAND002', 'Woonstraat 1', '1315 HT', 'single_family_house', 2010, 180.0, 2, 'A+', 'occupied', 'residential', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2667 52.3508, 5.2670 52.3508, 5.2670 52.3510, 5.2667 52.3510, 5.2667 52.3508))'), 4326)),

('VBO004', 'PAND002', 'Woonstraat 3', '1315 HT', 'single_family_house', 2010, 185.0, 2, 'A+', 'occupied', 'residential', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2670 52.3508, 5.2673 52.3508, 5.2673 52.3510, 5.2670 52.3510, 5.2670 52.3508))'), 4326)),

('VBO005', 'PAND002', 'Woonstraat 5', '1315 HT', 'single_family_house', 2010, 175.0, 2, 'A+', 'occupied', 'residential', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2673 52.3508, 5.2676 52.3508, 5.2676 52.3510, 5.2673 52.3510, 5.2673 52.3508))'), 4326)),

-- Buildings in PAND003 (Almere Haven)
('VBO006', 'PAND003', 'Havenstraat 10', '1358 AL', 'apartment_building', 1980, 2500.0, 4, 'C', 'occupied', 'residential', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2687 52.3508, 5.2690 52.3508, 5.2690 52.3510, 5.2687 52.3510, 5.2687 52.3508))'), 4326)),

('VBO007', 'PAND003', 'Havenstraat 12', '1358 AL', 'apartment_building', 1982, 2800.0, 4, 'C', 'occupied', 'residential', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2690 52.3508, 5.2693 52.3508, 5.2693 52.3510, 5.2690 52.3510, 5.2690 52.3508))'), 4326)),

-- Buildings in PAND004 (Almere Buiten)
('VBO008', 'PAND004', 'Buitenweg 25', '1359 AB', 'single_family_house', 2005, 220.0, 2, 'B', 'occupied', 'residential', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2707 52.3508, 5.2710 52.3508, 5.2710 52.3510, 5.2707 52.3510, 5.2707 52.3508))'), 4326)),

('VBO009', 'PAND004', 'Buitenweg 27', '1359 AB', 'single_family_house', 2005, 215.0, 2, 'B', 'occupied', 'residential', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2710 52.3508, 5.2713 52.3508, 5.2713 52.3510, 5.2710 52.3510, 5.2710 52.3508))'), 4326)),

-- Buildings in PAND005 (Almere Poort)
('VBO010', 'PAND005', 'Poortweg 100', '1361 AP', 'apartment_building', 2015, 12000.0, 12, 'A++', 'occupied', 'mixed', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2727 52.3508, 5.2730 52.3508, 5.2730 52.3510, 5.2727 52.3510, 5.2727 52.3508))'), 4326)),

('VBO011', 'PAND005', 'Poortweg 102', '1361 AP', 'apartment_building', 2016, 15000.0, 15, 'A++', 'occupied', 'mixed', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2730 52.3508, 5.2733 52.3508, 5.2733 52.3510, 5.2730 52.3510, 5.2730 52.3508))'), 4326)),

-- Buildings in PAND006 (Waterfront - higher risk)
('VBO012', 'PAND006', 'Waterfront 1', '1362 AW', 'apartment_building', 2018, 8000.0, 10, 'A+++', 'occupied', 'residential', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2747 52.3508, 5.2750 52.3508, 5.2750 52.3510, 5.2747 52.3510, 5.2747 52.3508))'), 4326)),

('VBO013', 'PAND006', 'Waterfront 3', '1362 AW', 'apartment_building', 2019, 7500.0, 8, 'A+++', 'occupied', 'residential', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2750 52.3508, 5.2753 52.3508, 5.2753 52.3510, 5.2750 52.3510, 5.2750 52.3508))'), 4326)),

-- Buildings in PAND007 (Industrial)
('VBO014', 'PAND007', 'Industrieweg 50', '1363 AI', 'warehouse', 2000, 5000.0, 2, 'D', 'occupied', 'commercial', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2767 52.3508, 5.2770 52.3508, 5.2770 52.3510, 5.2767 52.3510, 5.2767 52.3508))'), 4326)),

('VBO015', 'PAND007', 'Industrieweg 52', '1363 AI', 'factory', 1998, 8000.0, 3, 'E', 'occupied', 'commercial', 
 ST_SetSRID(ST_GeomFromText('POLYGON((5.2770 52.3508, 5.2773 52.3508, 5.2773 52.3510, 5.2770 52.3510, 5.2770 52.3508))'), 4326))
ON CONFLICT (vbo_id) DO NOTHING;

-- Create a view for flood risk analysis
CREATE OR REPLACE VIEW flood_risk_analysis AS
SELECT 
    p.pand_id,
    p.pand_type,
    p.flood_risk_level,
    p.water_level_m,
    p.evacuation_zone,
    COUNT(v.vbo_id) as num_buildings,
    AVG(v.floor_area_m2) as avg_building_size,
    COUNT(CASE WHEN v.energy_label IN ('A+++', 'A++', 'A+', 'A') THEN 1 END) as energy_efficient_buildings,
    COUNT(CASE WHEN v.occupancy_status = 'occupied' THEN 1 END) as occupied_buildings
FROM pand_gebieden p
LEFT JOIN vbo_objects v ON p.pand_id = v.pand_id
GROUP BY p.pand_id, p.pand_type, p.flood_risk_level, p.water_level_m, p.evacuation_zone;

-- Create a view for building statistics by postal code
CREATE OR REPLACE VIEW building_statistics_by_postal_code AS
SELECT 
    postal_code,
    COUNT(*) as total_buildings,
    AVG(floor_area_m2) as avg_floor_area,
    AVG(construction_year) as avg_construction_year,
    COUNT(CASE WHEN energy_label IN ('A+++', 'A++', 'A+', 'A') THEN 1 END) as energy_efficient_count,
    COUNT(CASE WHEN occupancy_status = 'occupied' THEN 1 END) as occupied_count,
    COUNT(CASE WHEN property_type = 'residential' THEN 1 END) as residential_count,
    COUNT(CASE WHEN property_type = 'commercial' THEN 1 END) as commercial_count
FROM vbo_objects
GROUP BY postal_code
ORDER BY postal_code;
