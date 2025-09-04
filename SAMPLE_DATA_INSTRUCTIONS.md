# 📁 Sample Data Instructions

## 🎯 How to Add Your Own GeoJSON Data

### 1. **Place Your GeoJSON Files**
Put your `.geojson` files in the `sample_data/` directory:

```
sample_data/
├── your_pand_data.geojson      # PAND (flood areas) data
├── your_vbo_data.geojson       # VBO (residential objects) data
├── your_parks_data.geojson     # Parks and recreational areas
└── your_buildings_data.geojson # Buildings and infrastructure
```

### 2. **GeoJSON Format Requirements**

#### For PAND (Flood Areas) Data:
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": {
        "pand_id": "PAND001",
        "pand_type": "urban_development",
        "flood_risk_level": "low|medium|high|critical",
        "water_level_m": -2.5,
        "evacuation_zone": false,
        "flood_protection_measures": ["dikes", "drainage_system"],
        "name": "PAND001 - Urban Development Area"
      },
      "geometry": {
        "type": "Polygon",
        "coordinates": [[[lon1, lat1], [lon2, lat2], ...]]
      }
    }
  ]
}
```

#### For VBO (Residential Objects) Data:
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": {
        "vbo_id": "VBO001",
        "address": "Stadhuisplein 1",
        "postal_code": "1315 HR",
        "city": "Almere",
        "building_type": "apartment_building",
        "construction_year": 1988,
        "floor_area_m2": 15000.0,
        "num_floors": 8,
        "energy_label": "A|B|C|D|E|F|G",
        "occupancy_status": "occupied|vacant",
        "property_type": "residential|commercial|public",
        "name": "VBO001 - Stadhuisplein 1"
      },
      "geometry": {
        "type": "Point",
        "coordinates": [longitude, latitude]
      }
    }
  ]
}
```

### 3. **Coordinate System**
- Use **WGS84** (EPSG:4326) coordinates
- **Longitude** first, then **Latitude**
- For Almere area: approximately `[5.2647, 52.3508]`

### 4. **Test Your Data**
Run this command to test if your files load correctly:
```bash
python geojson_loader.py
```

### 5. **Example Queries to Try**
Once your data is loaded, try these searches in the web interface:
- "flood risk areas"
- "energy efficient buildings"
- "pand gebied near Almere"
- "vbo objects in Almere"

### 6. **File Naming Convention**
- `*_pand_*.geojson` - Will be loaded as PAND data
- `*_vbo_*.geojson` - Will be loaded as VBO data
- `*_parks_*.geojson` - Will be loaded as parks data

### 7. **Quick Start**
1. Copy your GeoJSON files to `sample_data/`
2. Restart the server: `docker compose restart server`
3. Open: http://localhost:3000
4. Login and test your data!

## 🚀 Ready to Add Your Data?

Just place your `.geojson` files in the `sample_data/` directory and they'll be automatically loaded into the GIS Portal!
