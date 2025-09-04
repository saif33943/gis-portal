# GIS Portal - Shareable Link

## Access Information
- **URL**: [Will be provided by ngrok]
- **Login**: admin / admin123

## Features to Test

### 1. Address-Based Search
Try these search queries:
- `Oevergriend` (street name)
- `1356EC` (postal code)
- `Almere` (city)
- `Complex 1120+1272` (neighborhood)
- `Bouwblok 1120` (building block)

### 2. Map Features
- **Smart Zoom**: Zoom out to see markers, zoom in to see detailed shapes
- **Clustering**: Points cluster together when zoomed out
- **Layer Management**: Different data layers (PAND, VHE, Complex, Bouwblok)
- **Directional Search**: Try "north-east private buitenruimte"

### 3. Visual Features
- **Apple-like Design**: Clean, modern interface
- **Full-screen Map**: Map takes up most of the screen
- **Color-coded Shapes**: 
  - Green: Private buitenruimte (private gardens)
  - Gray: Gebouw (buildings)
  - Gray borders: Building boundaries

## Technical Details
- **Backend**: FastAPI with PostgreSQL/PostGIS
- **Frontend**: HTML/CSS/JavaScript with Leaflet.js
- **Data**: Real Almere, Netherlands GIS data
- **Search**: NLP-based address and spatial search

## Feedback Areas
1. **User Experience**: How intuitive is the interface?
2. **Search Functionality**: How well does the address search work?
3. **Map Interaction**: How responsive is the map?
4. **Visual Design**: How appealing is the design?
5. **Performance**: How fast does it load and respond?

## Known Issues
- Some postal codes may not return results (data limitations)
- Complex queries might need refinement
- Mobile responsiveness could be improved

## Contact
For technical questions or feedback, please contact the developer.
