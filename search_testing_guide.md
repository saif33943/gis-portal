# 🔍 GIS Portal Search Testing Guide

## 📋 **Complete List of Search Texts for Client Testing**

### **1. PAND (Building) Searches**
```
pand
gebouw
building
buitenruimte
private outdoor space
prive buitenruimte
```

### **2. Complex & Bouwblok Searches**
```
complex
bouwblok
building block
```

### **3. SHP_Cat (Building Type) Searches**
```
gebouw
building
shp_cat
building type
```

### **4. VHE (Residential Object) Searches**
```
vhe
vbo
residential
residential object
```

### **5. Address Searches**
```
jaagmeent
straat
street
address
huisnummer
house number
```

### **6. Postal Code Searches**
```
1132
1130
1120
1280
postcode
postal code
```

### **7. City/Location Searches**
```
almere
woonplaats
city
location
```

### **8. ID Searches**
```
0034100000093107
0034100000099071
13000011
12000017
12000317
13200014
pand_id
vhe_id
vbo_id
```

### **9. Directional Searches**
```
north
south
east
west
northeast
northwest
southeast
southwest
noord
zuid
oost
westen
noordoost
noordwest
zuidoost
zuidwest
n
s
e
w
ne
nw
se
sw
```

### **10. Combined Address Searches**
```
jaagmeent 1
jaagmeent 172
oevergriend 49
oevergriend 74
straatnaam huisnummer
street number
```

### **11. Specific Building Types**
```
gebouw
buitenruimte
prive buitenruimte
private outdoor space
building
```

### **12. Test Edge Cases**
```
test123
nonexistent
xyz
random
empty string
whitespace only
```

### **13. Partial Searches (for suggestions)**
```
p
ge
com
113
alm
jaag
oever
```

---

## 🎯 **Search Endpoints to Test**

### **Main Search Endpoint**
- **URL**: `POST /search`
- **Test with**: All search texts above

### **Specific Search Endpoints**
- **Complex**: `POST /search/complex`
- **Bouwblok**: `POST /search/bouwblok`
- **PAND**: `POST /search/pand`
- **SHP_Cat**: `POST /search/shp-cat`
- **VHE**: `POST /search/vhe`
- **Address**: `POST /search/address`
- **Street**: `POST /search/street`
- **Postal**: `POST /search/postal`
- **City**: `POST /search/city`
- **ID**: `POST /search/id`

### **Special Endpoints**
- **Direction Search**: `POST /direction-search`
- **Search Suggestions**: `GET /search-suggestions/{partial_query}`

---

## 📊 **Expected Results Summary**

### **High Result Counts (>500 features)**
- `pand` → ~1,186 features
- `gebouw` → ~498 features
- `buitenruimte` → ~457 features
- `almere` → ~644 features
- `vhe` → ~644 features

### **Medium Result Counts (50-500 features)**
- `jaagmeent` → ~233 features
- `1132` → ~66 features
- `gebouw` (SHP_Cat) → ~1,142 features

### **Low Result Counts (<50 features)**
- `0034100000093107` → 2 features (exact match)
- `jaagmeent` (Address) → ~96 features

### **Zero Results**
- `test123` → 0 features
- `nonexistent` → 0 features
- `complex` → 0 features (if no complex data)
- `bouwblok` → 0 features (if no bouwblok data)

### **All Data (Empty Queries)**
- `""` (empty) → ~1,830 features
- `"   "` (whitespace) → ~1,830 features

---

## 🔧 **Testing Instructions for Client**

### **1. Basic Search Testing**
1. Use the main `/search` endpoint
2. Test with different search texts from the list above
3. Verify results are returned quickly (< 5 seconds)
4. Check that result counts are reasonable

### **2. Specific Endpoint Testing**
1. Test each specific endpoint with relevant search texts
2. Verify that results are filtered appropriately
3. Check that search strategies are detected correctly

### **3. Edge Case Testing**
1. Test with empty queries
2. Test with non-existent terms
3. Test with very short queries
4. Test with special characters

### **4. Performance Testing**
1. Test response times
2. Test with multiple concurrent requests
3. Test caching behavior

### **5. Search Suggestions Testing**
1. Test partial queries
2. Verify suggestions are relevant
3. Check suggestion count limits

---

## 📝 **Sample Test Cases**

### **Quick Test Set**
```
1. "pand" → Should return ~1,186 features
2. "gebouw" → Should return ~498 features
3. "1132" → Should return ~66 features
4. "jaagmeent" → Should return ~233 features
5. "almere" → Should return ~644 features
6. "test123" → Should return 0 features
7. "" (empty) → Should return ~1,830 features
```

### **Advanced Test Set**
```
1. "0034100000093107" → Should return 2 exact matches
2. "north" → Should return directional results
3. "jaagmeent 1" → Should return address results
4. "gebouw" (SHP_Cat endpoint) → Should return ~1,142 features
5. "vhe" (VHE endpoint) → Should return ~644 features
```

---

## ⚠️ **Important Notes**

1. **Authentication Required**: All endpoints require JWT token authentication
2. **Case Insensitive**: Searches are case-insensitive
3. **Partial Matching**: Supports partial text matching
4. **Caching**: Results are cached for performance
5. **Fallback**: Enhanced search engine with fallback to original logic
6. **Real Data**: Uses real Dutch municipal data from Almere

---

## 🚀 **Ready for Client Testing**

This comprehensive list covers all search functionalities and edge cases. The client can use these search texts to thoroughly test the GIS Portal's search capabilities across all endpoints and scenarios.
