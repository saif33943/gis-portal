#!/usr/bin/env python3
"""
Enhanced Search Module for GIS Portal
Handles comprehensive search across all data types with high efficiency
"""
import re
from typing import Dict, List, Optional, Any, Tuple
from collections import defaultdict
import json

class EnhancedSearchEngine:
    def __init__(self, real_data_loader):
        self.data_loader = real_data_loader
        self.search_index = {}
        self.build_search_index()
    
    def build_search_index(self):
        """Build comprehensive search index for fast lookups"""
        print("🔍 Building comprehensive search index...")
        
        # Index PAND data
        pand_data = self.data_loader.get_pand_geojson()
        for feature in pand_data.get('features', []):
            props = feature.get('properties', {})
            self._index_feature(feature, props, 'pand')
        
        # Index VHE data
        vhe_data = self.data_loader.get_vhe_geojson()
        for feature in vhe_data.get('features', []):
            props = feature.get('properties', {})
            self._index_feature(feature, props, 'vhe')
        
        print(f"✅ Search index built with {len(self.search_index)} entries")
    
    def _index_feature(self, feature: Dict, props: Dict, data_type: str):
        """Index a feature for fast search"""
        # Create searchable text from all relevant fields
        searchable_fields = []
        
        if data_type == 'pand':
            searchable_fields = [
                props.get('pand_id', ''),
                props.get('pand_type', ''),
                props.get('complex', ''),
                props.get('bouwblok', ''),
                props.get('name', ''),
                props.get('shp_cat', '')
            ]
        elif data_type == 'vhe':
            searchable_fields = [
                props.get('vhe_id', ''),
                props.get('vbo_id', ''),
                props.get('pand_id', ''),
                props.get('address', ''),
                props.get('postal_code', ''),
                props.get('city', ''),
                props.get('complex', ''),
                props.get('bouwblok', ''),
                props.get('name', ''),
                props.get('straatnaam', ''),
                props.get('huisnummer', ''),
                props.get('woonplaats', '')
            ]
        
        # Create searchable text
        searchable_text = ' '.join(str(field) for field in searchable_fields if field).lower()
        
        # Index by individual terms
        terms = searchable_text.split()
        for term in terms:
            if len(term) >= 2:  # Only index terms with 2+ characters
                if term not in self.search_index:
                    self.search_index[term] = []
                self.search_index[term].append({
                    'feature': feature,
                    'data_type': data_type,
                    'props': props,
                    'match_type': 'term'
                })
        
        # Index by full phrases
        phrases = [
            props.get('complex', ''),
            props.get('bouwblok', ''),
            props.get('straatnaam', ''),
            props.get('postcode', ''),
            props.get('woonplaats', ''),
            props.get('pand_id', ''),
            props.get('vhe_id', ''),
            props.get('vbo_id', ''),
            # Add the actual field names from real data loader
            props.get('postal_code', ''),
            props.get('city', ''),
            props.get('address', '')
        ]
        
        for phrase in phrases:
            if phrase:
                phrase_lower = phrase.lower()
                if phrase_lower not in self.search_index:
                    self.search_index[phrase_lower] = []
                self.search_index[phrase_lower].append({
                    'feature': feature,
                    'data_type': data_type,
                    'props': props,
                    'match_type': 'phrase'
                })
    
    def search(self, query: str, parsed: Optional[Dict] = None, search_types: Optional[List[str]] = None) -> Dict:
        """
        Comprehensive search across all data types
        
        Args:
            query: Search query
            parsed: NLP parsing information (optional)
            search_types: List of search types to include (None = all)
        
        Returns:
            Dict with search results and metadata
        """
        if not query or not query.strip():
            return self._get_all_data()
        
        query_lower = query.lower().strip()
        
        # Use NLP parsing information if available, otherwise analyze query
        if parsed and parsed.get("category"):
            search_strategy = self._analyze_query_with_nlp(query_lower, parsed)
        else:
            search_strategy = self._analyze_query(query_lower)
        
        # Perform search based on strategy
        results = self._execute_search(query_lower, search_strategy, search_types)
        
        return {
            "type": "FeatureCollection",
            "features": results['features'],
            "query": query,
            "search_strategy": search_strategy,
            "total_matches": len(results['features']),
            "search_types": search_types or ['all'],
            "metadata": results['metadata']
        }
    
    def _analyze_query(self, query: str) -> Dict:
        """Analyze query to determine search strategy"""
        # print(f"🔍 Analyzing query: '{query}'")  # Debug output removed
        strategy = {
            'type': 'comprehensive',
            'patterns': [],
            'priority_fields': []
        }
        
        # Check for specific patterns
        if re.match(r'^\d{4}\s*[A-Z]{2}$', query):  # Postal code pattern
            strategy['type'] = 'postal_code'
            strategy['priority_fields'] = ['postal_code']
            # print(f"🔍 Detected postal code pattern: {query}")  # Debug output removed
        elif re.match(r'^\d+$', query):  # Numeric ID
            strategy['type'] = 'id_search'
            strategy['priority_fields'] = ['pand_id', 'vbo_id', 'vhe_id', 'huisnummer']
            # print(f"🔍 Detected numeric ID pattern: {query}")  # Debug output removed
        # Check for exact address pattern (street name + house number)
        elif re.match(r'^[A-Za-z]+\s+\d+', query, re.IGNORECASE):  # Street + number (case insensitive)
            strategy['type'] = 'exact_address'
            strategy['priority_fields'] = ['straatnaam', 'huisnummer', 'address']
            # print(f"🔍 Detected exact address pattern: {query}")  # Debug output removed
        elif any(word in query for word in ['gebouw', 'building']):
            strategy['type'] = 'building_type'
            strategy['priority_fields'] = ['pand_type', 'shp_cat']
        elif any(word in query for word in ['buitenruimte', 'prive', 'private']):
            strategy['type'] = 'outdoor_space'
            strategy['priority_fields'] = ['pand_type', 'shp_cat']
        elif any(word in query for word in ['complex']):
            strategy['type'] = 'complex_search'
            strategy['priority_fields'] = ['complex']
        elif any(word in query for word in ['bouwblok']):
            strategy['type'] = 'bouwblok_search'
            strategy['priority_fields'] = ['bouwblok']
        
        return strategy
    
    def _analyze_query_with_nlp(self, query: str, parsed: Dict) -> Dict:
        """Analyze query using NLP parsing information"""
        # print(f"🔍 NLP: Analyzing query: '{query}' with parsed: {parsed}")  # Debug output removed
        strategy = {
            'type': 'comprehensive',
            'patterns': [],
            'priority_fields': [],
            'nlp_category': parsed.get('category'),
            'nlp_location': parsed.get('location'),
            'nlp_spatial_filter': parsed.get('spatial_filter')
        }
        
        # Use NLP category to determine search strategy
        category = parsed.get('category')
        if category == 'pand_gebied':
            strategy['type'] = 'pand_search'
            strategy['priority_fields'] = ['pand_id', 'pand_type']
        elif category == 'gebouw':
            strategy['type'] = 'building_type'
            strategy['priority_fields'] = ['pand_type', 'shp_cat']
        elif category == 'buitenruimte':
            strategy['type'] = 'outdoor_space'
            strategy['priority_fields'] = ['pand_type', 'shp_cat']
        elif category == 'complex':
            strategy['type'] = 'complex_search'
            strategy['priority_fields'] = ['complex']
        elif category == 'bouwblok':
            strategy['type'] = 'bouwblok_search'
            strategy['priority_fields'] = ['bouwblok']
        elif category == 'vbo_object':
            strategy['type'] = 'vhe_search'
            strategy['priority_fields'] = ['vhe_id', 'vbo_id', 'address']
        elif category == 'postal_code':
            strategy['type'] = 'postal_code'
            strategy['priority_fields'] = ['postcode']
        elif category == 'street':
            strategy['type'] = 'street_search'
            strategy['priority_fields'] = ['straatnaam', 'address']
        
        # Check for specific patterns
        if re.match(r'^\d{4}\s*[A-Z]{2}$', query):  # Postal code pattern
            strategy['type'] = 'postal_code'
            strategy['priority_fields'] = ['postal_code']
        elif re.match(r'^\d+$', query):  # Numeric ID
            strategy['type'] = 'id_search'
            strategy['priority_fields'] = ['pand_id', 'vbo_id', 'vhe_id', 'huisnummer']
        elif re.match(r'^[A-Za-z]+\s+\d+', query, re.IGNORECASE):  # Street + number (case insensitive)
            strategy['type'] = 'exact_address'
            strategy['priority_fields'] = ['straatnaam', 'huisnummer', 'address']
            # print(f"🔍 NLP: Detected exact address pattern: {query}")  # Debug output removed
        
        return strategy
    
    def _execute_search(self, query: str, strategy: Dict, search_types: Optional[List[str]]) -> Dict:
        """Execute search based on strategy"""
        results = {
            'features': [],
            'metadata': {
                'exact_matches': 0,
                'partial_matches': 0,
                'fuzzy_matches': 0
            }
        }
        
        # Get candidate matches from index
        candidates = self._get_candidates(query, strategy)
        
        # Score and filter candidates
        scored_results = []
        for candidate in candidates:
            score = self._calculate_score(candidate, query, strategy)
            # For exact address searches, only include high-scoring matches
            if strategy.get('type') == 'exact_address':
                if score >= 0.8:  # High threshold for exact address matches
                    scored_results.append((candidate, score))
            # For other searches, include all candidates regardless of score
            elif score > 0 or strategy.get('type') in ['street_search', 'address', 'comprehensive']:
                scored_results.append((candidate, score))
        
        # Sort by score and deduplicate
        scored_results.sort(key=lambda x: x[1], reverse=True)
        
        # Add unique features to results
        seen_features = set()
        for candidate, score in scored_results:
            feature_id = self._get_feature_id(candidate['feature'])
            if feature_id not in seen_features:
                seen_features.add(feature_id)
                results['features'].append(candidate['feature'])
                
                # Update metadata
                if score >= 0.9:
                    results['metadata']['exact_matches'] += 1
                elif score >= 0.7:
                    results['metadata']['partial_matches'] += 1
                else:
                    results['metadata']['fuzzy_matches'] += 1
        
        return results
    
    def _get_candidates(self, query: str, strategy: Dict) -> List[Dict]:
        """Get candidate matches from search index"""
        candidates = []
        
        # Direct matches
        if query in self.search_index:
            candidates.extend(self.search_index[query])
        
        # Partial matches
        for term, matches in self.search_index.items():
            if query in term or term in query:
                candidates.extend(matches)
        
        # Priority field matches
        for priority_field in strategy.get('priority_fields', []):
            for term, matches in self.search_index.items():
                for match in matches:
                    if priority_field in match['props']:
                        field_value = str(match['props'][priority_field]).lower()
                        if query in field_value or field_value in query:
                            candidates.append(match)
        
        return candidates
    
    def _calculate_score(self, candidate: Dict, query: str, strategy: Dict) -> float:
        """Calculate relevance score for a candidate"""
        score = 0.0
        props = candidate['props']
        
        # Special handling for exact address matches
        if strategy.get('type') == 'exact_address':
            # Parse the query to extract street name and house number
            query_parts = query.lower().split()
            if len(query_parts) >= 2:
                street_name = query_parts[0]
                house_number = query_parts[1]
                
                # Check for exact matches in address fields
                address_value = props.get('address', '').lower()
                straatnaam_value = props.get('straatnaam', '').lower()
                huisnummer_value = str(props.get('huisnummer', '')).lower()
                
                # Debug output for first few matches
                # print(f"🔍 Scoring: {query} vs {address_value} | {straatnaam_value} {huisnummer_value}")  # Debug output removed
                
                # Exact address match gets highest score
                if address_value == query.lower():
                    score += 2.0
                    # print(f"✅ Exact address match: {query}")  # Debug output removed
                # Street name + house number match
                elif straatnaam_value == street_name and huisnummer_value == house_number:
                    score += 1.8
                    # print(f"✅ Street+number match: {street_name} {house_number}")  # Debug output removed
                # Partial matches get lower scores
                elif street_name in straatnaam_value and house_number in huisnummer_value:
                    score += 0.5
                else:
                    score += 0.1  # Very low score for non-matches
        
        # Regular scoring for other search types
        else:
            # Exact matches get highest score
            for key, value in props.items():
                if value and query == str(value).lower():
                    score += 1.0
                elif value and query in str(value).lower():
                    score += 0.8
                elif value and str(value).lower() in query:
                    score += 0.6
            
            # Priority field bonus
            for priority_field in strategy.get('priority_fields', []):
                if priority_field in props and props[priority_field]:
                    field_value = str(props[priority_field]).lower()
                    if query in field_value:
                        score += 0.3
            
            # Match type bonus
            if candidate.get('match_type') == 'phrase':
                score += 0.2
        
        return min(score, 2.0)  # Allow scores up to 2.0 for exact matches
    
    def _get_feature_id(self, feature: Dict) -> str:
        """Get unique identifier for a feature"""
        props = feature.get('properties', {})
        return f"{props.get('pand_id', '')}_{props.get('vhe_id', '')}_{props.get('vbo_id', '')}"
    
    def _get_all_data(self) -> Dict:
        """Get all data when no query is provided"""
        pand_features = self.data_loader.get_pand_geojson().get('features', [])
        vhe_features = self.data_loader.get_vhe_geojson().get('features', [])
        
        return {
            "type": "FeatureCollection",
            "features": pand_features + vhe_features,
            "query": "",
            "search_strategy": {"type": "all_data"},
            "total_matches": len(pand_features) + len(vhe_features),
            "search_types": ['all'],
            "metadata": {
                "exact_matches": 0,
                "partial_matches": 0,
                "fuzzy_matches": 0
            }
        }
    
    def search_by_complex(self, complex_name: str) -> Dict:
        """Search by complex name"""
        if not complex_name or not complex_name.strip():
            return {
                "type": "FeatureCollection",
                "features": [],
                "query": complex_name,
                "search_strategy": {"type": "complex_search"},
                "total_matches": 0,
                "search_types": ['complex'],
                "metadata": {"exact_matches": 0, "partial_matches": 0, "fuzzy_matches": 0}
            }
        
        query_lower = complex_name.lower().strip()
        candidates = []
        
        # Search in complex field
        for term, matches in self.search_index.items():
            for match in matches:
                props = match['props']
                complex_value = props.get('complex', '').lower()
                if query_lower in complex_value or complex_value in query_lower:
                    candidates.append(match)
        
        # Score and filter
        scored_results = []
        for candidate in candidates:
            score = self._calculate_score(candidate, query_lower, {'type': 'complex_search', 'priority_fields': ['complex']})
            if score > 0:
                scored_results.append((candidate, score))
        
        # Sort and deduplicate
        scored_results.sort(key=lambda x: x[1], reverse=True)
        features = []
        seen_features = set()
        
        for candidate, score in scored_results:
            feature_id = self._get_feature_id(candidate['feature'])
            if feature_id not in seen_features:
                seen_features.add(feature_id)
                features.append(candidate['feature'])
        
        return {
            "type": "FeatureCollection",
            "features": features,
            "query": complex_name,
            "search_strategy": {"type": "complex_search"},
            "total_matches": len(features),
            "search_types": ['complex'],
            "metadata": {
                "exact_matches": len([f for f in features if any(query_lower == str(v).lower() for v in f.get('properties', {}).values() if v)]),
                "partial_matches": len(features),
                "fuzzy_matches": 0
            }
        }
    
    def search_by_bouwblok(self, bouwblok_name: str) -> Dict:
        """Search by bouwblok name"""
        if not bouwblok_name or not bouwblok_name.strip():
            return {
                "type": "FeatureCollection",
                "features": [],
                "query": bouwblok_name,
                "search_strategy": {"type": "bouwblok_search"},
                "total_matches": 0,
                "search_types": ['bouwblok'],
                "metadata": {"exact_matches": 0, "partial_matches": 0, "fuzzy_matches": 0}
            }
        
        query_lower = bouwblok_name.lower().strip()
        candidates = []
        
        # Search in bouwblok field
        for term, matches in self.search_index.items():
            for match in matches:
                props = match['props']
                bouwblok_value = props.get('bouwblok', '').lower()
                if query_lower in bouwblok_value or bouwblok_value in query_lower:
                    candidates.append(match)
        
        # Score and filter
        scored_results = []
        for candidate in candidates:
            score = self._calculate_score(candidate, query_lower, {'type': 'bouwblok_search', 'priority_fields': ['bouwblok']})
            if score > 0:
                scored_results.append((candidate, score))
        
        # Sort and deduplicate
        scored_results.sort(key=lambda x: x[1], reverse=True)
        features = []
        seen_features = set()
        
        for candidate, score in scored_results:
            feature_id = self._get_feature_id(candidate['feature'])
            if feature_id not in seen_features:
                seen_features.add(feature_id)
                features.append(candidate['feature'])
        
        return {
            "type": "FeatureCollection",
            "features": features,
            "query": bouwblok_name,
            "search_strategy": {"type": "bouwblok_search"},
            "total_matches": len(features),
            "search_types": ['bouwblok'],
            "metadata": {
                "exact_matches": len([f for f in features if any(query_lower == str(v).lower() for v in f.get('properties', {}).values() if v)]),
                "partial_matches": len(features),
                "fuzzy_matches": 0
            }
        }
    
    def search_by_pand(self, pand_query: str) -> Dict:
        """Search by PAND-related criteria"""
        if not pand_query or not pand_query.strip():
            return {
                "type": "FeatureCollection",
                "features": [],
                "query": pand_query,
                "search_strategy": {"type": "pand_search"},
                "total_matches": 0,
                "search_types": ['pand'],
                "metadata": {"exact_matches": 0, "partial_matches": 0, "fuzzy_matches": 0}
            }
        
        query_lower = pand_query.lower().strip()
        candidates = []
        
        # Search in PAND-specific fields
        for term, matches in self.search_index.items():
            for match in matches:
                if match['data_type'] == 'pand':
                    props = match['props']
                    pand_fields = [
                        props.get('pand_id', ''),
                        props.get('pand_type', ''),
                        props.get('name', ''),
                        props.get('shp_cat', '')
                    ]
                    searchable_text = ' '.join(str(field) for field in pand_fields if field).lower()
                    if query_lower in searchable_text:
                        candidates.append(match)
        
        # Score and filter
        scored_results = []
        for candidate in candidates:
            score = self._calculate_score(candidate, query_lower, {'type': 'pand_search', 'priority_fields': ['pand_id', 'pand_type', 'shp_cat']})
            if score > 0:
                scored_results.append((candidate, score))
        
        # Sort and deduplicate
        scored_results.sort(key=lambda x: x[1], reverse=True)
        features = []
        seen_features = set()
        
        for candidate, score in scored_results:
            feature_id = self._get_feature_id(candidate['feature'])
            if feature_id not in seen_features:
                seen_features.add(feature_id)
                features.append(candidate['feature'])
        
        return {
            "type": "FeatureCollection",
            "features": features,
            "query": pand_query,
            "search_strategy": {"type": "pand_search"},
            "total_matches": len(features),
            "search_types": ['pand'],
            "metadata": {
                "exact_matches": len([f for f in features if any(query_lower == str(v).lower() for v in f.get('properties', {}).values() if v)]),
                "partial_matches": len(features),
                "fuzzy_matches": 0
            }
        }
    
    def search_by_shp_cat(self, shp_cat: str) -> Dict:
        """Search by SHP_Cat (building type)"""
        if not shp_cat or not shp_cat.strip():
            return {
                "type": "FeatureCollection",
                "features": [],
                "query": shp_cat,
                "search_strategy": {"type": "shp_cat_search"},
                "total_matches": 0,
                "search_types": ['shp_cat'],
                "metadata": {"exact_matches": 0, "partial_matches": 0, "fuzzy_matches": 0}
            }
        
        query_lower = shp_cat.lower().strip()
        candidates = []
        
        # Search in SHP_Cat field
        for term, matches in self.search_index.items():
            for match in matches:
                props = match['props']
                shp_cat_value = props.get('shp_cat', '').lower()
                if query_lower in shp_cat_value or shp_cat_value in query_lower:
                    candidates.append(match)
        
        # Score and filter
        scored_results = []
        for candidate in candidates:
            score = self._calculate_score(candidate, query_lower, {'type': 'shp_cat_search', 'priority_fields': ['shp_cat']})
            if score > 0:
                scored_results.append((candidate, score))
        
        # Sort and deduplicate
        scored_results.sort(key=lambda x: x[1], reverse=True)
        features = []
        seen_features = set()
        
        for candidate, score in scored_results:
            feature_id = self._get_feature_id(candidate['feature'])
            if feature_id not in seen_features:
                seen_features.add(feature_id)
                features.append(candidate['feature'])
        
        return {
            "type": "FeatureCollection",
            "features": features,
            "query": shp_cat,
            "search_strategy": {"type": "shp_cat_search"},
            "total_matches": len(features),
            "search_types": ['shp_cat'],
            "metadata": {
                "exact_matches": len([f for f in features if any(query_lower == str(v).lower() for v in f.get('properties', {}).values() if v)]),
                "partial_matches": len(features),
                "fuzzy_matches": 0
            }
        }
    
    def search_by_vhe(self, vhe_query: str) -> Dict:
        """Search by VHE-related criteria"""
        if not vhe_query or not vhe_query.strip():
            return {
                "type": "FeatureCollection",
                "features": [],
                "query": vhe_query,
                "search_strategy": {"type": "vhe_search"},
                "total_matches": 0,
                "search_types": ['vhe'],
                "metadata": {"exact_matches": 0, "partial_matches": 0, "fuzzy_matches": 0}
            }
        
        query_lower = vhe_query.lower().strip()
        candidates = []
        
        # Search in VHE-specific fields
        for term, matches in self.search_index.items():
            for match in matches:
                if match['data_type'] == 'vhe':
                    props = match['props']
                    vhe_fields = [
                        props.get('vhe_id', ''),
                        props.get('vbo_id', ''),
                        props.get('pand_id', ''),
                        props.get('address', ''),
                        props.get('name', '')
                    ]
                    searchable_text = ' '.join(str(field) for field in vhe_fields if field).lower()
                    if query_lower in searchable_text:
                        candidates.append(match)
        
        # Score and filter
        scored_results = []
        for candidate in candidates:
            score = self._calculate_score(candidate, query_lower, {'type': 'vhe_search', 'priority_fields': ['vhe_id', 'vbo_id', 'address']})
            if score > 0:
                scored_results.append((candidate, score))
        
        # Sort and deduplicate
        scored_results.sort(key=lambda x: x[1], reverse=True)
        features = []
        seen_features = set()
        
        for candidate, score in scored_results:
            feature_id = self._get_feature_id(candidate['feature'])
            if feature_id not in seen_features:
                seen_features.add(feature_id)
                features.append(candidate['feature'])
        
        return {
            "type": "FeatureCollection",
            "features": features,
            "query": vhe_query,
            "search_strategy": {"type": "vhe_search"},
            "total_matches": len(features),
            "search_types": ['vhe'],
            "metadata": {
                "exact_matches": len([f for f in features if any(query_lower == str(v).lower() for v in f.get('properties', {}).values() if v)]),
                "partial_matches": len(features),
                "fuzzy_matches": 0
            }
        }
    
    def search_by_address(self, address: str) -> Dict:
        """Search by address (street + number)"""
        if not address or not address.strip():
            return {
                "type": "FeatureCollection",
                "features": [],
                "query": address,
                "search_strategy": {"type": "address_search"},
                "total_matches": 0,
                "search_types": ['address'],
                "metadata": {"exact_matches": 0, "partial_matches": 0, "fuzzy_matches": 0}
            }
        
        query_lower = address.lower().strip()
        candidates = []
        
        # Search in address-related fields
        for term, matches in self.search_index.items():
            for match in matches:
                if match['data_type'] == 'vhe':
                    props = match['props']
                    address_fields = [
                        props.get('address', ''),
                        props.get('straatnaam', ''),
                        props.get('huisnummer', '')
                    ]
                    searchable_text = ' '.join(str(field) for field in address_fields if field).lower()
                    if query_lower in searchable_text:
                        candidates.append(match)
        
        # Score and filter
        scored_results = []
        for candidate in candidates:
            score = self._calculate_score(candidate, query_lower, {'type': 'address_search', 'priority_fields': ['address', 'straatnaam', 'huisnummer']})
            if score > 0:
                scored_results.append((candidate, score))
        
        # Sort and deduplicate
        scored_results.sort(key=lambda x: x[1], reverse=True)
        features = []
        seen_features = set()
        
        for candidate, score in scored_results:
            feature_id = self._get_feature_id(candidate['feature'])
            if feature_id not in seen_features:
                seen_features.add(feature_id)
                features.append(candidate['feature'])
        
        return {
            "type": "FeatureCollection",
            "features": features,
            "query": address,
            "search_strategy": {"type": "address_search"},
            "total_matches": len(features),
            "search_types": ['address'],
            "metadata": {
                "exact_matches": len([f for f in features if any(query_lower == str(v).lower() for v in f.get('properties', {}).values() if v)]),
                "partial_matches": len(features),
                "fuzzy_matches": 0
            }
        }
    
    def search_by_street(self, street_name: str) -> Dict:
        """Search by street name"""
        if not street_name or not street_name.strip():
            return {
                "type": "FeatureCollection",
                "features": [],
                "query": street_name,
                "search_strategy": {"type": "street_search"},
                "total_matches": 0,
                "search_types": ['street'],
                "metadata": {"exact_matches": 0, "partial_matches": 0, "fuzzy_matches": 0}
            }
        
        query_lower = street_name.lower().strip()
        candidates = []
        
        # Search in street name field and address field
        for term, matches in self.search_index.items():
            for match in matches:
                if match['data_type'] == 'vhe':
                    props = match['props']
                    # Check both straatnaam and address fields
                    straatnaam_value = props.get('straatnaam', '').lower()
                    address_value = props.get('address', '').lower()
                    
                    # Only match when the field value is non-empty and contains the query
                    if straatnaam_value and (query_lower in straatnaam_value):
                        candidates.append(match)
                    elif address_value and (query_lower in address_value):
                        candidates.append(match)
        
        # Score and filter
        scored_results = []
        for candidate in candidates:
            score = self._calculate_score(candidate, query_lower, {'type': 'street_search', 'priority_fields': ['straatnaam', 'address']})
            # Include all street matches regardless of score
            if score > 0 or True:  # Always include street matches
                scored_results.append((candidate, score))
        
        # Sort and deduplicate
        scored_results.sort(key=lambda x: x[1], reverse=True)
        features = []
        seen_features = set()
        
        for candidate, score in scored_results:
            feature_id = self._get_feature_id(candidate['feature'])
            if feature_id not in seen_features:
                seen_features.add(feature_id)
                features.append(candidate['feature'])
        
        return {
            "type": "FeatureCollection",
            "features": features,
            "query": street_name,
            "search_strategy": {"type": "street_search"},
            "total_matches": len(features),
            "search_types": ['street'],
            "metadata": {
                "exact_matches": len([f for f in features if any(query_lower == str(v).lower() for v in f.get('properties', {}).values() if v)]),
                "partial_matches": len(features),
                "fuzzy_matches": 0
            }
        }
    
    def search_by_postal_code(self, postal_code: str) -> Dict:
        """Search by postal code"""
        if not postal_code or not postal_code.strip():
            return {
                "type": "FeatureCollection",
                "features": [],
                "query": postal_code,
                "search_strategy": {"type": "postal_search"},
                "total_matches": 0,
                "search_types": ['postal'],
                "metadata": {"exact_matches": 0, "partial_matches": 0, "fuzzy_matches": 0}
            }
        
        query_lower = postal_code.lower().strip()
        candidates = []
        
        # Search in postal code field (check both postcode and postal_code fields)
        for term, matches in self.search_index.items():
            for match in matches:
                if match['data_type'] == 'vhe':
                    props = match['props']
                    postcode_value = props.get('postcode', '').lower()
                    postal_code_value = props.get('postal_code', '').lower()
                    
                    # Only match when field is non-empty and equals or contains the query
                    if postcode_value and (query_lower == postcode_value or query_lower in postcode_value):
                        candidates.append(match)
                    elif postal_code_value and (query_lower == postal_code_value or query_lower in postal_code_value):
                        candidates.append(match)
        
        # Score and filter
        scored_results = []
        for candidate in candidates:
            score = self._calculate_score(candidate, query_lower, {'type': 'postal_search', 'priority_fields': ['postcode', 'postal_code']})
            if score > 0:
                scored_results.append((candidate, score))
        
        # Sort and deduplicate
        scored_results.sort(key=lambda x: x[1], reverse=True)
        features = []
        seen_features = set()
        
        for candidate, score in scored_results:
            feature_id = self._get_feature_id(candidate['feature'])
            if feature_id not in seen_features:
                seen_features.add(feature_id)
                features.append(candidate['feature'])
        
        return {
            "type": "FeatureCollection",
            "features": features,
            "query": postal_code,
            "search_strategy": {"type": "postal_search"},
            "total_matches": len(features),
            "search_types": ['postal'],
            "metadata": {
                "exact_matches": len([f for f in features if any(query_lower == str(v).lower() for v in f.get('properties', {}).values() if v)]),
                "partial_matches": len(features),
                "fuzzy_matches": 0
            }
        }
    
    def search_by_city(self, city: str) -> Dict:
        """Search by city/woonplaats"""
        if not city or not city.strip():
            return {
                "type": "FeatureCollection",
                "features": [],
                "query": city,
                "search_strategy": {"type": "city_search"},
                "total_matches": 0,
                "search_types": ['city'],
                "metadata": {"exact_matches": 0, "partial_matches": 0, "fuzzy_matches": 0}
            }
        
        query_lower = city.lower().strip()
        candidates = []
        
        # Search in city field (check both woonplaats and city fields)
        for term, matches in self.search_index.items():
            for match in matches:
                if match['data_type'] == 'vhe':
                    props = match['props']
                    woonplaats_value = props.get('woonplaats', '').lower()
                    city_value = props.get('city', '').lower()
                    
                    # Only match when field is non-empty and equals or contains the query
                    if woonplaats_value and (query_lower == woonplaats_value or query_lower in woonplaats_value):
                        candidates.append(match)
                    elif city_value and (query_lower == city_value or query_lower in city_value):
                        candidates.append(match)
        
        # Score and filter
        scored_results = []
        for candidate in candidates:
            score = self._calculate_score(candidate, query_lower, {'type': 'city_search', 'priority_fields': ['woonplaats', 'city']})
            if score > 0:
                scored_results.append((candidate, score))
        
        # Sort and deduplicate
        scored_results.sort(key=lambda x: x[1], reverse=True)
        features = []
        seen_features = set()
        
        for candidate, score in scored_results:
            feature_id = self._get_feature_id(candidate['feature'])
            if feature_id not in seen_features:
                seen_features.add(feature_id)
                features.append(candidate['feature'])
        
        return {
            "type": "FeatureCollection",
            "features": features,
            "query": city,
            "search_strategy": {"type": "city_search"},
            "total_matches": len(features),
            "search_types": ['city'],
            "metadata": {
                "exact_matches": len([f for f in features if any(query_lower == str(v).lower() for v in f.get('properties', {}).values() if v)]),
                "partial_matches": len(features),
                "fuzzy_matches": 0
            }
        }
    
    def search_by_id(self, id_query: str) -> Dict:
        """Search by ID (PAND_ID, VBO_ID, VHE_ID)"""
        if not id_query or not id_query.strip():
            return {
                "type": "FeatureCollection",
                "features": [],
                "query": id_query,
                "search_strategy": {"type": "id_search"},
                "total_matches": 0,
                "search_types": ['id'],
                "metadata": {"exact_matches": 0, "partial_matches": 0, "fuzzy_matches": 0}
            }
        
        query_lower = id_query.lower().strip()
        candidates = []
        
        # Search in ID fields
        for term, matches in self.search_index.items():
            for match in matches:
                props = match['props']
                id_fields = [
                    props.get('pand_id', ''),
                    props.get('vhe_id', ''),
                    props.get('vbo_id', '')
                ]
                for id_field in id_fields:
                    if id_field and query_lower in str(id_field).lower():
                        candidates.append(match)
                        break
        
        # Score and filter
        scored_results = []
        for candidate in candidates:
            score = self._calculate_score(candidate, query_lower, {'type': 'id_search', 'priority_fields': ['pand_id', 'vhe_id', 'vbo_id']})
            if score > 0:
                scored_results.append((candidate, score))
        
        # Sort and deduplicate
        scored_results.sort(key=lambda x: x[1], reverse=True)
        features = []
        seen_features = set()
        
        for candidate, score in scored_results:
            feature_id = self._get_feature_id(candidate['feature'])
            if feature_id not in seen_features:
                seen_features.add(feature_id)
                features.append(candidate['feature'])
        
        return {
            "type": "FeatureCollection",
            "features": features,
            "query": id_query,
            "search_strategy": {"type": "id_search"},
            "total_matches": len(features),
            "search_types": ['id'],
            "metadata": {
                "exact_matches": len([f for f in features if any(query_lower == str(v).lower() for v in f.get('properties', {}).values() if v)]),
                "partial_matches": len(features),
                "fuzzy_matches": 0
            }
        }
    
    def search_by_direction(self, direction_query: str) -> Dict:
        """Search by directional proximity"""
        return self.data_loader.search_by_direction(direction_query)
    
    def get_search_suggestions(self, partial_query: str, max_suggestions: int = 10) -> List[str]:
        """Get search suggestions based on partial query"""
        suggestions = []
        partial_lower = partial_query.lower()
        
        # Get suggestions from search index
        for term in self.search_index.keys():
            if partial_lower in term and len(suggestions) < max_suggestions:
                suggestions.append(term)
        
        # Add common search patterns
        common_patterns = [
            "gebouw", "buitenruimte", "complex", "bouwblok",
            "pand", "vhe", "straat", "postcode", "woonplaats"
        ]
        
        for pattern in common_patterns:
            if partial_lower in pattern and pattern not in suggestions:
                suggestions.append(pattern)
        
        return suggestions[:max_suggestions]
