# 🚀 GIS Portal - Share with Friends

## ✅ Your GIS Portal is Ready to Share!

Your GIS Portal with address-based NLP search is now fully functional and ready to share with friends for review.

## 📍 Current Status
- **Local Access**: http://localhost:3000
- **Local Network**: http://192.168.100.217:3000
- **Login**: admin / admin123
- **Status**: ✅ Running and fully functional

## 🔗 Sharing Options

### Option 1: Local Network Sharing (Same WiFi)
If your friend is on the same WiFi/network:
- **URL**: http://192.168.100.217:3000
- **Login**: admin / admin123
- **Status**: ✅ Ready to use

### Option 2: External Sharing with ngrok (Recommended)
For sharing with anyone, anywhere:

1. **Start the tunnel**:
   ```bash
   python start_sharing.py
   ```

2. **Share the generated URL** with your friend

3. **Send them the test instructions**:
   - Login: admin / admin123
   - Try these search queries:
     - `Oevergriend` (street name)
     - `1356EC` (postal code)
     - `Almere` (city)
     - `Complex 1120+1272` (neighborhood)
     - `Bouwblok 1120` (building block)

### Option 3: Cloud Deployment
For permanent hosting, follow the `DEPLOYMENT_GUIDE.md` file.

## 🎯 Features to Show Your Friend

### 1. Address-Based NLP Search
- **Street Names**: "Oevergriend", "Jaagmeent"
- **Postal Codes**: "1356EC", "1356 AB"
- **Cities**: "Almere"
- **Neighborhoods**: "Complex 1120+1272"
- **Building Blocks**: "Bouwblok 1120"

### 2. Map Features
- **Smart Zoom**: Zoom out for markers, zoom in for detailed shapes
- **Clustering**: Points cluster when zoomed out
- **Color-coded Shapes**:
  - 🟢 Green: Private gardens (buitenruimte)
  - ⚫ Gray: Buildings (gebouw)
- **Directional Search**: "north-east private buitenruimte"

### 3. User Interface
- **Apple-like Design**: Clean, modern interface
- **Full-screen Map**: Map takes up most of the screen
- **Responsive Layout**: Works on different screen sizes

## 📋 Quick Start Commands

```bash
# Check if everything is running
docker compose ps

# Start sharing with ngrok
python start_sharing.py

# Test locally
curl http://localhost:3000
curl http://localhost:8000/health
```

## 🔧 What Your Friend Should Test

1. **Login**: admin / admin123
2. **Search Functionality**:
   - Try different address formats
   - Test street names, postal codes, cities
   - Try neighborhood searches
3. **Map Interaction**:
   - Zoom in/out to see smart zoom
   - Click on shapes to see details
   - Try directional searches
4. **User Experience**:
   - How intuitive is the interface?
   - How fast does it respond?
   - How well does the search work?

## 📊 Technical Details

- **Backend**: FastAPI with PostgreSQL/PostGIS
- **Frontend**: HTML/CSS/JavaScript with Leaflet.js
- **Data**: Real Almere, Netherlands GIS data
- **Search**: Advanced NLP-based address and spatial search
- **Features**: Smart zoom, clustering, color-coded visualization

## 🎉 Ready to Share!

Your GIS Portal is now ready for external review. The address-based NLP search is working perfectly, and you have multiple sharing options available.

**Next Step**: Run `python start_sharing.py` to get a public URL for your friend!
