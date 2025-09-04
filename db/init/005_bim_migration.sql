-- BIM Integration Migration Script
-- Add missing columns to existing bim_models table

-- Add VHE_ID reference column
ALTER TABLE bim_models 
ADD COLUMN IF NOT EXISTS vhe_id VARCHAR(50);

-- Add complex_id column
ALTER TABLE bim_models 
ADD COLUMN IF NOT EXISTS complex_id VARCHAR(50);

-- Add precise placement columns
ALTER TABLE bim_models 
ADD COLUMN IF NOT EXISTS exact_coordinates JSONB;

ALTER TABLE bim_models 
ADD COLUMN IF NOT EXISTS building_footprint GEOGRAPHY(POLYGON, 4326);

ALTER TABLE bim_models 
ADD COLUMN IF NOT EXISTS orientation_degrees DECIMAL(5,2) DEFAULT 0;

-- Add web model path column
ALTER TABLE bim_models 
ADD COLUMN IF NOT EXISTS web_model_path VARCHAR(500);

-- Add file size column
ALTER TABLE bim_models 
ADD COLUMN IF NOT EXISTS file_size_bytes BIGINT;

-- Add conversion and placement status columns
ALTER TABLE bim_models 
ADD COLUMN IF NOT EXISTS conversion_status VARCHAR(50) DEFAULT 'pending';

ALTER TABLE bim_models 
ADD COLUMN IF NOT EXISTS placement_verified BOOLEAN DEFAULT FALSE;

ALTER TABLE bim_models 
ADD COLUMN IF NOT EXISTS placement_accuracy_meters DECIMAL(10,3);

-- Add updated_at column
ALTER TABLE bim_models 
ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;

-- Add last_conversion_at column
ALTER TABLE bim_models 
ADD COLUMN IF NOT EXISTS last_conversion_at TIMESTAMP;

-- Create indexes for new columns
CREATE INDEX IF NOT EXISTS idx_bim_models_vhe_id ON bim_models(vhe_id);
CREATE INDEX IF NOT EXISTS idx_bim_models_complex_id ON bim_models(complex_id);
CREATE INDEX IF NOT EXISTS idx_bim_models_conversion_status ON bim_models(conversion_status);
CREATE INDEX IF NOT EXISTS idx_bim_models_placement_verified ON bim_models(placement_verified);
CREATE INDEX IF NOT EXISTS idx_bim_models_footprint ON bim_models USING GIST(building_footprint);

-- Update existing records with default values
UPDATE bim_models 
SET conversion_status = 'pending' 
WHERE conversion_status IS NULL;

UPDATE bim_models 
SET placement_verified = FALSE 
WHERE placement_verified IS NULL;

-- Add foreign key constraint for VHE_ID (if vbo_objects table exists)
-- ALTER TABLE bim_models 
-- ADD CONSTRAINT fk_bim_models_vhe_id 
-- FOREIGN KEY (vhe_id) REFERENCES vbo_objects(vbo_id);

-- Verify the migration
SELECT column_name, data_type, is_nullable 
FROM information_schema.columns 
WHERE table_name = 'bim_models' 
ORDER BY ordinal_position;
