#!/usr/bin/env python3
"""
Update all endpoints to use the helper function for consistent ID search handling
"""

import re

def update_endpoints():
    """Update all endpoints to use the helper function"""
    
    # Read the main.py file
    with open('server/main.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Pattern to match the routing logic in each endpoint
    pattern = r'(\s+# Route to appropriate endpoint based on search type\s+)(if search_type == \'exact_address\':\s+result = real_data_loader\.search_vhe_data\(query\)\s+result\["parsed"\] = parsed\s+result\["search_type"\] = "exact_address"\s+return result\s+elif search_type == \'directional\':\s+result = real_data_loader\.search_by_direction\(query\)\s+result\["parsed"\] = parsed\s+result\["search_type"\] = "directional"\s+return result\s+elif search_type == \'street_name\':\s+result = real_data_loader\.search_by_street_name\(query\)\s+result\["parsed"\] = parsed\s+result\["search_type"\] = "street_name"\s+return result\s+elif search_type == \'postal_code\':\s+result = real_data_loader\.search_by_postal_code\(query\)\s+result\["parsed"\] = parsed\s+result\["search_type"\] = "postal_code"\s+return result\s+elif search_type == \'neighborhood\':\s+result = real_data_loader\.search_by_neighborhood\(query\)\s+result\["parsed"\] = parsed\s+result\["search_type"\] = "neighborhood"\s+return result\s+else:\s+result = real_data_loader\.search_vhe_data\(query\)\s+result\["parsed"\] = parsed\s+result\["search_type"\] = "general"\s+return result)'
    
    # Replacement with the helper function call
    replacement = r'\1return _route_search_by_type(query, parsed, search_type)'
    
    # Apply the replacement
    updated_content = re.sub(pattern, replacement, content, flags=re.MULTILINE | re.DOTALL)
    
    # Write the updated content back
    with open('server/main.py', 'w', encoding='utf-8') as f:
        f.write(updated_content)
    
    print("✅ Updated all endpoints to use the helper function")

if __name__ == "__main__":
    update_endpoints()
