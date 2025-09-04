#!/usr/bin/env python3
"""
Debug script for browser rendering issue
"""

import requests
import json

def debug_browser_rendering():
    print("🔍 Debugging Browser Rendering Issue")
    print("=" * 50)
    
    # Login and get model data
    login_response = requests.post('http://localhost:3000/login', 
                                 json={'username': 'admin', 'password': 'admin123'})
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.status_code}")
        return
    
    token = login_response.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    
    # Get model data
    model_response = requests.get('http://localhost:3000/api/bim/models/complex_1132', headers=headers)
    
    if model_response.status_code != 200:
        print(f"❌ Model API failed: {model_response.status_code}")
        return
    
    model_data = model_response.json()
    
    if not model_data.get('success') or 'model' not in model_data:
        print("❌ Invalid model data structure")
        return
    
    model = model_data['model']
    web_model = model.get('web_model', {})
    geometry = web_model.get('geometry', {})
    
    print("📊 Geometry Analysis:")
    print(f"   - Vertices count: {len(geometry.get('vertices', []))}")
    print(f"   - Faces count: {len(geometry.get('faces', []))}")
    print(f"   - Materials count: {len(geometry.get('materials', []))}")
    
    # Analyze vertices
    vertices = geometry.get('vertices', [])
    if vertices:
        print(f"\n📍 Vertex Analysis:")
        print(f"   - First vertex: {vertices[0]}")
        print(f"   - Last vertex: {vertices[-1]}")
        
        # Check if vertices are all at origin
        all_at_origin = all(v == [0, 0, 0] for v in vertices)
        print(f"   - All vertices at origin: {all_at_origin}")
        
        # Check vertex range
        x_coords = [v[0] for v in vertices]
        y_coords = [v[1] for v in vertices]
        z_coords = [v[2] for v in vertices]
        
        print(f"   - X range: {min(x_coords)} to {max(x_coords)}")
        print(f"   - Y range: {min(y_coords)} to {max(y_coords)}")
        print(f"   - Z range: {min(z_coords)} to {max(z_coords)}")
    
    # Analyze faces
    faces = geometry.get('faces', [])
    if faces:
        print(f"\n🔺 Face Analysis:")
        print(f"   - First face: {faces[0]}")
        print(f"   - Last face: {faces[-1]}")
        
        # Check face types
        quad_faces = [f for f in faces if len(f) == 4]
        tri_faces = [f for f in faces if len(f) == 3]
        print(f"   - Quad faces: {len(quad_faces)}")
        print(f"   - Triangle faces: {len(tri_faces)}")
    
    # Test the triangulation logic
    print(f"\n🔧 Testing Triangulation Logic:")
    positions = []
    
    for face in faces:
        if len(face) == 4:  # Quad face
            # Triangle 1: vertices 0, 1, 2
            for i in [0, 1, 2]:
                vertex_index = face[i]
                vertex = vertices[vertex_index]
                positions.extend(vertex)
            
            # Triangle 2: vertices 0, 2, 3
            for i in [0, 2, 3]:
                vertex_index = face[i]
                vertex = vertices[vertex_index]
                positions.extend(vertex)
    
    print(f"   - Total positions generated: {len(positions)}")
    print(f"   - Expected positions (6 faces * 2 triangles * 3 vertices * 3 coords): {6 * 2 * 3 * 3}")
    
    # Check if positions are valid
    if positions:
        unique_positions = set()
        for i in range(0, len(positions), 3):
            pos = tuple(positions[i:i+3])
            unique_positions.add(pos)
        
        print(f"   - Unique positions: {len(unique_positions)}")
        
        # Check if positions are all zero
        all_zero = all(p == 0 for p in positions)
        print(f"   - All positions zero: {all_zero}")
        
        if not all_zero:
            print(f"   - Position range: {min(positions)} to {max(positions)}")
    
    # Create a simple test HTML file to debug rendering
    create_test_html(vertices, faces, positions)
    
    print(f"\n🔧 DIAGNOSIS:")
    if all_at_origin:
        print("❌ All vertices are at origin (0,0,0) - this would make the building invisible!")
        print("💡 SOLUTION: The geometry data needs to be properly positioned")
    elif all_zero:
        print("❌ All positions are zero - triangulation is not working!")
        print("💡 SOLUTION: Check the triangulation logic")
    else:
        print("✅ Geometry data looks valid")
        print("💡 The issue might be in the Three.js rendering or camera positioning")

def create_test_html(vertices, faces, positions):
    """Create a simple test HTML file to debug the rendering"""
    
    html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>3D Geometry Test</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <style>
        body {{ margin: 0; }}
        canvas {{ display: block; }}
        #info {{ position: absolute; top: 10px; left: 10px; color: white; font-family: monospace; }}
    </style>
</head>
<body>
    <div id="info">
        <h3>3D Geometry Test</h3>
        <p>Vertices: {len(vertices)}</p>
        <p>Faces: {len(faces)}</p>
        <p>Positions: {len(positions)}</p>
        <p>Camera: <span id="camera-pos">Loading...</span></p>
    </div>
    
    <script>
        // Scene setup
        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0x1a1a1a);
        
        const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
        camera.position.set(10, 10, 10);
        
        const renderer = new THREE.WebGLRenderer();
        renderer.setSize(window.innerWidth, window.innerHeight);
        document.body.appendChild(renderer.domElement);
        
        // Add grid and axes
        const gridHelper = new THREE.GridHelper(20, 20, 0x444444, 0x222222);
        scene.add(gridHelper);
        
        const axesHelper = new THREE.AxesHelper(5);
        scene.add(axesHelper);
        
        // Add lighting
        const ambientLight = new THREE.AmbientLight(0x404040, 0.6);
        scene.add(ambientLight);
        
        const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8);
        directionalLight.position.set(10, 10, 5);
        scene.add(directionalLight);
        
        // Create geometry from the data
        const vertices = {json.dumps(vertices)};
        const faces = {json.dumps(faces)};
        const positions = {json.dumps(positions)};
        
        console.log('Vertices:', vertices);
        console.log('Faces:', faces);
        console.log('Positions:', positions);
        
        if (positions.length > 0) {{
            // Create geometry
            const geometry = new THREE.BufferGeometry();
            geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
            geometry.computeVertexNormals();
            
            // Create material
            const material = new THREE.MeshLambertMaterial({{ 
                color: 0x808080,
                transparent: true,
                opacity: 0.8
            }});
            
            // Create mesh
            const mesh = new THREE.Mesh(geometry, material);
            scene.add(mesh);
            
            console.log('Mesh created:', mesh);
            console.log('Mesh position:', mesh.position);
            console.log('Mesh geometry:', mesh.geometry);
            
            // Center the mesh
            geometry.computeBoundingBox();
            const center = new THREE.Vector3();
            geometry.boundingBox.getCenter(center);
            mesh.position.sub(center);
            
            console.log('Centered mesh position:', mesh.position);
            console.log('Bounding box:', geometry.boundingBox);
        }}
        
        // Animation
        function animate() {{
            requestAnimationFrame(animate);
            
            // Update camera info
            document.getElementById('camera-pos').textContent = 
                `${{camera.position.x.toFixed(1)}}, ${{camera.position.y.toFixed(1)}}, ${{camera.position.z.toFixed(1)}}`;
            
            renderer.render(scene, camera);
        }}
        
        animate();
        
        // Handle window resize
        window.addEventListener('resize', () => {{
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        }});
        
        // Add mouse controls
        let isMouseDown = false;
        let mouseX = 0;
        let mouseY = 0;
        
        document.addEventListener('mousedown', (e) => {{
            isMouseDown = true;
            mouseX = e.clientX;
            mouseY = e.clientY;
        }});
        
        document.addEventListener('mouseup', () => {{
            isMouseDown = false;
        }});
        
        document.addEventListener('mousemove', (e) => {{
            if (isMouseDown) {{
                const deltaX = e.clientX - mouseX;
                const deltaY = e.clientY - mouseY;
                
                camera.position.x += deltaX * 0.01;
                camera.position.y -= deltaY * 0.01;
                camera.lookAt(0, 0, 0);
                
                mouseX = e.clientX;
                mouseY = e.clientY;
            }}
        }});
        
        // Add zoom
        document.addEventListener('wheel', (e) => {{
            camera.position.multiplyScalar(e.deltaY > 0 ? 1.1 : 0.9);
        }});
    </script>
</body>
</html>
"""
    
    with open('debug_3d_test.html', 'w') as f:
        f.write(html_content)
    
    print(f"\n📄 Created debug_3d_test.html")
    print(f"🌐 Open this file in your browser to test the geometry rendering")
    print(f"🔍 Check the browser console for detailed logs")

if __name__ == "__main__":
    debug_browser_rendering()
