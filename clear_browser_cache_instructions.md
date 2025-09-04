# Browser Cache Clearing Instructions

## Why Clear Browser Cache?
The GIS portal has been updated with fixes for exact address searches and other improvements. Clearing your browser cache ensures you get the latest version of the application and fresh search results.

## How to Clear Cache in Different Browsers

### Google Chrome
1. **Quick Method (Ctrl+Shift+Delete)**:
   - Press `Ctrl + Shift + Delete`
   - Set time range to "All time"
   - Check "Cached images and files"
   - Click "Clear data"

2. **Alternative Method**:
   - Click the three dots menu (⋮) → Settings
   - Go to Privacy and security → Clear browsing data
   - Select "All time" and check "Cached images and files"
   - Click "Clear data"

### Mozilla Firefox
1. **Quick Method (Ctrl+Shift+Delete)**:
   - Press `Ctrl + Shift + Delete`
   - Set time range to "Everything"
   - Check "Cache"
   - Click "Clear Now"

2. **Alternative Method**:
   - Click the hamburger menu (☰) → Settings
   - Go to Privacy & Security → Cookies and Site Data
   - Click "Clear Data" → Check "Cached Web Content"
   - Click "Clear"

### Microsoft Edge
1. **Quick Method (Ctrl+Shift+Delete)**:
   - Press `Ctrl + Shift + Delete`
   - Set time range to "All time"
   - Check "Cached images and files"
   - Click "Clear now"

2. **Alternative Method**:
   - Click the three dots menu (⋯) → Settings
   - Go to Privacy, search, and services → Clear browsing data
   - Click "Choose what to clear" → Select "All time"
   - Check "Cached images and files"
   - Click "Clear now"

### Safari (Mac)
1. **Quick Method**:
   - Press `Cmd + Option + E` to clear cache
   - Or go to Safari → Develop → Empty Caches

2. **Alternative Method**:
   - Go to Safari → Preferences → Advanced
   - Check "Show Develop menu in menu bar"
   - Go to Develop → Empty Caches

## Hard Refresh (Force Reload)
After clearing cache, you can also force a hard refresh:
- **Windows/Linux**: `Ctrl + F5` or `Ctrl + Shift + R`
- **Mac**: `Cmd + Shift + R`

## Verify the Fix
After clearing your browser cache:
1. Go to the GIS portal
2. Search for an exact address like "Jaagmeent 177"
3. You should now see exactly 1 result instead of 244

## Server-Side Cache Status
✅ The server has been configured to bypass cache for exact address queries, ensuring fresh results for address searches.

## Additional Notes
- If you're still seeing old results after clearing cache, try opening the portal in an incognito/private window
- The server automatically bypasses cache for exact address patterns (street name + number)
- All other search functionality remains cached for optimal performance
