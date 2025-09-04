#!/usr/bin/env python3
"""
Quick BIM Integration
Adds BIM viewer link to GIS Portal
"""

import os

def quick_integration():
    """Quick BIM integration"""
    print("🔗 Quick BIM Integration")
    print("=" * 30)
    
    try:
        # Read current GIS Portal
        with open("web/index.html", 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Add BIM viewer link to header
        if 'BIM Viewer' not in content:
            # Find header area and add BIM link
            header_end = content.find('</header>')
            if header_end != -1:
                bim_link = '''
        <div class="bim-link">
          <a href="/bim_viewer_standalone.html" target="_blank" class="btn-primary">
            🏗️ 3D BIM Viewer
          </a>
        </div>'''
                
                content = content[:header_end] + bim_link + content[header_end:]
                
                # Add CSS for BIM link
                style_end = content.find('</style>')
                if style_end != -1:
                    bim_css = '''
      .bim-link {
        margin-left: auto;
        margin-right: 20px;
      }
      .bim-link .btn-primary {
        background: var(--accent);
        color: white;
        padding: 8px 16px;
        border-radius: 6px;
        text-decoration: none;
        font-weight: 500;
        transition: background 0.3s;
      }
      .bim-link .btn-primary:hover {
        background: var(--accent-hover);
      }'''
                    
                    content = content[:style_end] + bim_css + content[style_end:]
                
                # Write updated content
                with open("web/index.html", 'w', encoding='utf-8') as f:
                    f.write(content)
                
                print("✅ BIM viewer link added to GIS Portal")
                print("✅ Access BIM viewer at: http://localhost:3000/bim_viewer_standalone.html")
                return True
            else:
                print("❌ Could not find header tag")
                return False
        else:
            print("✅ BIM viewer link already exists")
            return True
            
    except Exception as e:
        print(f"❌ Integration failed: {e}")
        return False

if __name__ == "__main__":
    success = quick_integration()
    if success:
        print("\n🎯 Quick integration complete!")
        print("BIM viewer available at: http://localhost:3000/bim_viewer_standalone.html")
    else:
        print("\n⚠️ Integration failed.")
