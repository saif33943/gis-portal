-- Enhanced BIM Integration Database Schema
-- Phase 1: Foundation Setup

-- BIM Models table for storing model metadata and precise placement data
CREATE TABLE IF NOT EXISTS bim_models (
    model_id VARCHAR(100) PRIMARY KEY,
    vhe_id VARCHAR(50) REFERENCES vbo_objects(vbo_id),
    complex_id VARCHAR(50),
    model_name VARCHAR(200) NOT NULL,
    building_name VARCHAR(200),
    
    -- File paths
    revit_file_path VARCHAR(500),
    ifc_file_path VARCHAR(500),
    web_model_path VARCHAR(500),
    
    -- Precise placement coordinates
    exact_coordinates JSONB, -- {lat, lng, elevation}
    building_footprint GEOGRAPHY(POLYGON, 4326),
    orientation_degrees DECIMAL(5,2) DEFAULT 0,
    
    -- Model metadata
    total_rooms INTEGER DEFAULT 0,
    total_floors INTEGER DEFAULT 0,
    model_version VARCHAR(50),
    file_size_bytes BIGINT,
    
    -- Conversion and placement status
    conversion_status VARCHAR(50) DEFAULT 'pending', -- pending, converting, completed, failed
    placement_verified BOOLEAN DEFAULT FALSE,
    placement_accuracy_meters DECIMAL(10,3),
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_conversion_at TIMESTAMP,
    
    -- Additional metadata
    metadata JSONB
);

-- BIM Room mapping table for VHE_ID linkage
CREATE TABLE IF NOT EXISTS bim_rooms (
    room_id SERIAL PRIMARY KEY,
    model_id VARCHAR(100) REFERENCES bim_models(model_id) ON DELETE CASCADE,
    vhe_id VARCHAR(50) REFERENCES vbo_objects(vbo_id),
    room_name VARCHAR(200),
    room_type VARCHAR(100),
    floor_level INTEGER,
    
    -- Room geometry and properties
    area_sqm DECIMAL(10,2),
    volume_cubic_m DECIMAL(10,2),
    room_geometry JSONB, -- 3D geometry data
    
    -- Room metadata
    room_properties JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Placement verification table for accuracy tracking
CREATE TABLE IF NOT EXISTS bim_placement_verification (
    verification_id SERIAL PRIMARY KEY,
    model_id VARCHAR(100) REFERENCES bim_models(model_id) ON DELETE CASCADE,
    
    -- Verification data
    exact_coordinates JSONB, -- Expected coordinates from VHE database
    placed_coordinates JSONB, -- Actual placed coordinates
    distance_meters DECIMAL(10,3),
    accuracy_level VARCHAR(50), -- Excellent, Good, Acceptable, Poor
    verification_passed BOOLEAN,
    
    -- Verification metadata
    verification_method VARCHAR(100),
    verified_by VARCHAR(100),
    verified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Additional verification data
    verification_notes TEXT
);

-- BIM conversion logs for tracking conversion process
CREATE TABLE IF NOT EXISTS bim_conversion_logs (
    log_id SERIAL PRIMARY KEY,
    model_id VARCHAR(100) REFERENCES bim_models(model_id) ON DELETE CASCADE,
    
    -- Conversion details
    conversion_step VARCHAR(100), -- rvt_to_ifc, ifc_processing, web_optimization
    status VARCHAR(50), -- started, completed, failed
    error_message TEXT,
    
    -- Performance metrics
    duration_seconds DECIMAL(10,2),
    file_size_input BIGINT,
    file_size_output BIGINT,
    
    -- Timestamps
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_bim_models_vhe_id ON bim_models(vhe_id);
CREATE INDEX IF NOT EXISTS idx_bim_models_complex_id ON bim_models(complex_id);
CREATE INDEX IF NOT EXISTS idx_bim_models_conversion_status ON bim_models(conversion_status);
CREATE INDEX IF NOT EXISTS idx_bim_models_placement_verified ON bim_models(placement_verified);

CREATE INDEX IF NOT EXISTS idx_bim_rooms_model_id ON bim_rooms(model_id);
CREATE INDEX IF NOT EXISTS idx_bim_rooms_vhe_id ON bim_rooms(vhe_id);
CREATE INDEX IF NOT EXISTS idx_bim_rooms_floor_level ON bim_rooms(floor_level);

CREATE INDEX IF NOT EXISTS idx_bim_placement_verification_model_id ON bim_placement_verification(model_id);
CREATE INDEX IF NOT EXISTS idx_bim_placement_verification_verified_at ON bim_placement_verification(verified_at);

CREATE INDEX IF NOT EXISTS idx_bim_conversion_logs_model_id ON bim_conversion_logs(model_id);
CREATE INDEX IF NOT EXISTS idx_bim_conversion_logs_status ON bim_conversion_logs(status);

-- Create spatial indexes for geographic queries
CREATE INDEX IF NOT EXISTS idx_bim_models_footprint ON bim_models USING GIST(building_footprint);

-- Add comments for documentation
COMMENT ON TABLE bim_models IS 'Stores BIM model metadata and precise placement information';
COMMENT ON TABLE bim_rooms IS 'Maps BIM rooms to VHE objects for detailed integration';
COMMENT ON TABLE bim_placement_verification IS 'Tracks placement accuracy verification results';
COMMENT ON TABLE bim_conversion_logs IS 'Logs conversion process for monitoring and debugging';

-- Sample data for testing (optional)
INSERT INTO bim_models (model_id, vhe_id, complex_id, model_name, building_name, conversion_status) VALUES
('bim_test_001', 'VBO001', 'COMPLEX_1132', 'Test Building Model', 'Almere City Hall', 'pending')
ON CONFLICT (model_id) DO NOTHING;
