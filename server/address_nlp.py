#!/usr/bin/env python3
"""
Address-based NLP Search for GIS Portal
Handles street names, addresses, neighborhoods, and postal codes
"""

import re
import string
from typing import Dict, List, Tuple, Optional
from collections import defaultdict
import difflib

class AddressNLPSearch:
    def __init__(self):
        # Dutch address-related synonyms and variations
        self.street_synonyms = {
            'straat': ['street', 'st', 'str'],
            'weg': ['road', 'rd', 'way'],
            'laan': ['lane', 'ln', 'avenue', 'ave'],
            'plein': ['square', 'sq', 'plaza'],
            'hof': ['court', 'ct', 'hof'],
            'dreef': ['drive', 'dr', 'dreef'],
            'kade': ['quay', 'kade', 'wharf'],
            'gracht': ['canal', 'gracht'],
            'brug': ['bridge', 'brug'],
            'park': ['park', 'park'],
            'bos': ['forest', 'bos', 'woods'],
            'meent': ['meadow', 'meent', 'field'],
            'polder': ['polder', 'polder'],
            'haven': ['harbor', 'haven', 'port']
        }
        
        # Common Dutch neighborhood/area terms
        self.neighborhood_terms = {
            'centrum': ['center', 'centrum', 'downtown', 'city center'],
            'wijk': ['neighborhood', 'wijk', 'district', 'area'],
            'buurt': ['neighborhood', 'buurt', 'area', 'district'],
            'zone': ['zone', 'zone', 'area'],
            'gebied': ['area', 'gebied', 'region', 'district'],
            'complex': ['complex', 'complex', 'development'],
            'project': ['project', 'project', 'development']
        }
        
        # Dutch city/region variations
        self.city_variations = {
            'almere': ['almere', 'almere stad', 'almere city'],
            'almere haven': ['almere haven', 'haven', 'almere harbor'],
            'almere buiten': ['almere buiten', 'buiten', 'almere outside'],
            'almere poort': ['almere poort', 'poort', 'almere gate'],
            'almere hout': ['almere hout', 'hout', 'almere wood'],
            'almere strand': ['almere strand', 'strand', 'almere beach']
        }
        
        # Common address patterns
        self.address_patterns = [
            r'(\w+)\s+(\d+[a-zA-Z]*)',  # Street name + house number
            r'(\d+[a-zA-Z]*)\s+(\w+)',  # House number + street name
            r'(\w+)\s+(\d{4}\s*[a-zA-Z]{2})',  # Street + postal code
            r'(\d{4}\s*[a-zA-Z]{2})\s+(\w+)',  # Postal code + street
        ]
        
        # Build reverse lookup dictionaries
        self._build_reverse_lookups()
        
    def _build_reverse_lookups(self):
        """Build reverse lookup dictionaries for faster searching"""
        self.all_street_terms = set()
        self.all_neighborhood_terms = set()
        self.all_city_terms = set()
        
        # Build street terms
        for dutch, synonyms in self.street_synonyms.items():
            self.all_street_terms.add(dutch)
            self.all_street_terms.update(synonyms)
            
        # Build neighborhood terms
        for dutch, synonyms in self.neighborhood_terms.items():
            self.all_neighborhood_terms.add(dutch)
            self.all_neighborhood_terms.update(synonyms)
            
        # Build city terms
        for dutch, variations in self.city_variations.items():
            self.all_city_terms.add(dutch)
            self.all_city_terms.update(variations)
    
    def normalize_query(self, query: str) -> str:
        """Normalize query for better matching"""
        # Convert to lowercase
        query = query.lower()
        
        # Remove punctuation except for numbers and spaces
        query = re.sub(r'[^\w\s\d]', ' ', query)
        
        # Normalize whitespace
        query = ' '.join(query.split())
        
        return query
    
    def extract_address_components(self, query: str) -> Dict:
        """Extract address components from query"""
        normalized_query = self.normalize_query(query)
        components = {
            'street_name': None,
            'house_number': None,
            'postal_code': None,
            'city': None,
            'neighborhood': None,
            'complex': None,
            'bouwblok': None,
            'original_query': query
        }
        
        # Extract postal code (Dutch format: 1234 AB or 1234AB)
        postal_match = re.search(r'(\d{4})\s*([a-zA-Z]{2})', normalized_query)
        if postal_match:
            components['postal_code'] = f"{postal_match.group(1)}{postal_match.group(2).upper()}"
        
        # Extract house number
        house_match = re.search(r'(\d+[a-zA-Z]*)', normalized_query)
        if house_match:
            components['house_number'] = house_match.group(1)
        
        # Try to identify street names
        words = normalized_query.split()
        potential_streets = []
        
        # First, check if any word is a known street term
        for i, word in enumerate(words):
            if word in self.all_street_terms:
                # Look for street name before this term
                if i > 0:
                    street_name = ' '.join(words[:i])
                    if street_name:
                        potential_streets.append(street_name)
                # Look for street name after this term
                if i < len(words) - 1:
                    street_name = ' '.join(words[i+1:])
                    if street_name:
                        potential_streets.append(street_name)
        
        # If no street terms found, treat the first word as potential street name
        # (unless it's a number or known city/neighborhood term)
        if not potential_streets and words:
            first_word = words[0]
            if (not first_word.isdigit() and 
                first_word not in self.all_city_terms and 
                first_word not in self.all_neighborhood_terms):
                potential_streets.append(first_word)
        
        if potential_streets:
            components['street_name'] = potential_streets[0]  # Take the first match
        
        # Identify city/neighborhood terms
        for word in words:
            if word in self.all_city_terms:
                components['city'] = word
            elif word in self.all_neighborhood_terms:
                components['neighborhood'] = word
        
        # Special handling for bouwblok queries
        if "bouwblok" in normalized_query:
            # Extract the bouwblok identifier (e.g., "A", "B", "1132", etc.)
            bouwblok_match = re.search(r'bouwblok\s+([a-zA-Z0-9]+)', normalized_query)
            if bouwblok_match:
                components['bouwblok'] = bouwblok_match.group(1)
        
        # Special handling for complex queries
        if "complex" in normalized_query:
            # Extract the complex identifier (e.g., "1132", "1120+1272", etc.)
            complex_match = re.search(r'complex\s+([a-zA-Z0-9+\-]+)', normalized_query)
            if complex_match:
                components['complex'] = complex_match.group(1)
        
        # Special handling for "Almere Haven" - treat as city
        if "almere" in normalized_query and "haven" in normalized_query:
            components['city'] = "almere haven"
            components['street_name'] = None  # Clear any street name extraction
        
        return components
    
    def fuzzy_match_street(self, query_street: str, data_streets: List[str], threshold: float = 0.6) -> List[str]:
        """Fuzzy match street names"""
        if not query_street:
            return []
        
        matches = []
        query_street_lower = query_street.lower()
        
        for data_street in data_streets:
            data_street_lower = data_street.lower()
            
            # Exact match
            if query_street_lower == data_street_lower:
                matches.append(data_street)
                continue
            
            # Partial match
            if query_street_lower in data_street_lower or data_street_lower in query_street_lower:
                matches.append(data_street)
                continue
            
            # Fuzzy match using difflib
            similarity = difflib.SequenceMatcher(None, query_street_lower, data_street_lower).ratio()
            if similarity >= threshold:
                matches.append(data_street)
        
        return matches
    
    def search_by_address(self, query: str, vhe_data: List[Dict]) -> List[Dict]:
        """Search VHE data by address components"""
        if not query or not vhe_data:
            return []
        
        components = self.extract_address_components(query)
        matches = []
        
        # Check if this is an exact address query (street name + house number)
        is_exact_address = components['street_name'] and components['house_number']
        
        # Extract all unique street names from data
        all_streets = set()
        all_cities = set()
        all_complexes = set()
        all_bouwblokken = set()
        
        for feature in vhe_data:
            props = feature.get('properties', {})
            if props.get('address'):
                all_streets.add(props.get('address', '').split()[0])  # First word of address
            if props.get('city'):
                all_cities.add(props.get('city', ''))
            if props.get('complex'):
                all_complexes.add(props.get('complex', ''))
            if props.get('bouwblok'):
                all_bouwblokken.add(props.get('bouwblok', ''))
        
        # Score each feature based on component matches
        for feature in vhe_data:
            props = feature.get('properties', {})
            score = 0
            match_reasons = []
            
            # Check street name match
            if components['street_name'] and props.get('address'):
                address_parts = props.get('address', '').split()
                if address_parts:
                    data_street = address_parts[0]
                    query_street = components['street_name'].lower()
                    data_street_lower = data_street.lower()
                    
                    # Exact match
                    if query_street == data_street_lower:
                        score += 15
                        match_reasons.append(f"Street: {data_street}")
                    # Partial match (only for non-exact address queries)
                    elif not is_exact_address and (query_street in data_street_lower or data_street_lower in query_street):
                        score += 10
                        match_reasons.append(f"Street: {data_street}")
                    # Fuzzy match for similar names (only for non-exact address queries)
                    elif not is_exact_address and len(query_street) > 3 and len(data_street_lower) > 3:
                        # Check if they share common prefixes
                        if query_street[:4] == data_street_lower[:4]:
                            score += 8
                            match_reasons.append(f"Street: {data_street}")
            
            # Check house number match
            if components['house_number'] and props.get('address'):
                address_parts = props.get('address', '').split()
                if len(address_parts) > 1:
                    data_number = address_parts[1]
                    if components['house_number'] == data_number:
                        score += 15
                        match_reasons.append(f"House number: {data_number}")
            
            # Check postal code match
            if components['postal_code'] and props.get('postal_code'):
                if components['postal_code'].replace(' ', '') == props.get('postal_code', '').replace(' ', ''):
                    score += 20
                    match_reasons.append(f"Postal code: {props.get('postal_code')}")
            
            # Check city match
            if components['city'] and props.get('city'):
                if components['city'].lower() in props.get('city', '').lower():
                    score += 8
                    match_reasons.append(f"City: {props.get('city')}")
            
            # Check complex match
            if components['complex'] and props.get('complex'):
                if components['complex'].lower() in props.get('complex', '').lower():
                    score += 5
                    match_reasons.append(f"Complex: {props.get('complex')}")
            
            # Check bouwblok match
            if components['bouwblok'] and props.get('bouwblok'):
                if components['bouwblok'].lower() in props.get('bouwblok', '').lower():
                    score += 5
                    match_reasons.append(f"Bouwblok: {props.get('bouwblok')}")
            
            # For exact address queries, require BOTH street name AND house number match
            if is_exact_address:
                street_match = any("Street:" in reason for reason in match_reasons)
                house_match = any("House number:" in reason for reason in match_reasons)
                if street_match and house_match:
                    feature['_search_score'] = score
                    feature['_match_reasons'] = match_reasons
                    matches.append(feature)
            # For other queries, include any feature with a score > 0
            elif score > 0:
                feature['_search_score'] = score
                feature['_match_reasons'] = match_reasons
                matches.append(feature)
        
        # Sort by score (highest first)
        matches.sort(key=lambda x: x.get('_search_score', 0), reverse=True)
        
        return matches
    
    def search_by_neighborhood(self, query: str, pand_data: List[Dict]) -> List[Dict]:
        """Search PAND data by neighborhood/complex"""
        if not query or not pand_data:
            return []
        
        components = self.extract_address_components(query)
        matches = []
        
        for feature in pand_data:
            props = feature.get('properties', {})
            score = 0
            match_reasons = []
            
            # Check complex match - be more precise
            if components['complex'] and props.get('complex'):
                complex_query = components['complex'].lower()
                complex_data = props.get('complex', '').lower()
                
                # Exact match gets highest score
                if complex_query == complex_data:
                    score += 15
                    match_reasons.append(f"Complex exact: {props.get('complex')}")
                # Starts with match gets high score
                elif complex_data.startswith(complex_query):
                    score += 12
                    match_reasons.append(f"Complex starts with: {props.get('complex')}")
                # Word boundary match (complex query is a complete word in complex data)
                elif f" {complex_query} " in f" {complex_data} " or complex_data.endswith(f" {complex_query}"):
                    score += 10
                    match_reasons.append(f"Complex word match: {props.get('complex')}")
                # Contains match gets lower score (but still included)
                elif complex_query in complex_data:
                    score += 5
                    match_reasons.append(f"Complex contains: {props.get('complex')}")
            
            # Check bouwblok match - be more precise
            if components['bouwblok'] and props.get('bouwblok'):
                bouwblok_query = components['bouwblok'].lower()
                bouwblok_data = props.get('bouwblok', '').lower()
                
                # Exact match gets highest score
                if bouwblok_query == bouwblok_data:
                    score += 12
                    match_reasons.append(f"Bouwblok exact: {props.get('bouwblok')}")
                # Contains match gets medium score
                elif bouwblok_query in bouwblok_data or bouwblok_data in bouwblok_query:
                    score += 8
                    match_reasons.append(f"Bouwblok contains: {props.get('bouwblok')}")
            
            # Check neighborhood terms in query - only if we have a complex match
            query_lower = query.lower()
            if score > 0:  # Only check if we already have a complex/bouwblok match
                for term in self.all_neighborhood_terms:
                    if term in query_lower and props.get('complex'):
                        score += 3
                        match_reasons.append(f"Neighborhood term: {term}")
                        break
            
            if score > 0:
                feature['_search_score'] = score
                feature['_match_reasons'] = match_reasons
                matches.append(feature)
        
        matches.sort(key=lambda x: x.get('_search_score', 0), reverse=True)
        return matches
    
    def get_search_suggestions(self, partial_query: str, vhe_data: List[Dict], max_suggestions: int = 10) -> List[str]:
        """Get search suggestions based on partial query"""
        if not partial_query or not vhe_data:
            return []
        
        suggestions = set()
        partial_lower = partial_query.lower()
        
        for feature in vhe_data:
            props = feature.get('properties', {})
            
            # Street name suggestions
            if props.get('address'):
                address_parts = props.get('address', '').split()
                if address_parts and address_parts[0].lower().startswith(partial_lower):
                    suggestions.add(address_parts[0])
            
            # City suggestions
            if props.get('city') and props.get('city', '').lower().startswith(partial_lower):
                suggestions.add(props.get('city'))
            
            # Complex suggestions
            if props.get('complex') and props.get('complex', '').lower().startswith(partial_lower):
                suggestions.add(props.get('complex'))
            
            # Postal code suggestions
            if props.get('postal_code') and props.get('postal_code', '').startswith(partial_query):
                suggestions.add(props.get('postal_code'))
        
        return sorted(list(suggestions))[:max_suggestions]

# Global instance
address_nlp = AddressNLPSearch()
