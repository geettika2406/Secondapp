import streamlit as st
import math
import io
from PIL import Image, ImageDraw
import base64

# Set page config
st.set_page_config(
    page_title="Simple Mandala Generator",
    page_icon="🎨",
    layout="wide"
)

# Title
st.markdown("# 🎨 Simple Mandala Art Generator")
st.markdown("*Create beautiful printable mandala art from any word*")

# Sidebar inputs
st.sidebar.markdown("## 🛠️ Settings")
word = st.sidebar.text_input("✨ Inspiration Word", placeholder="e.g., peace, love, nature")
style = st.sidebar.selectbox("🎭 Style", ["Traditional", "Abstract", "Geometric"])
complexity = st.sidebar.slider("Complexity", 1, 10, 5)
size = st.sidebar.slider("Size (pixels)", 800, 2000, 1200, step=200)

def create_simple_mandala(word, style, complexity, size):
    """Create a simple mandala using PIL"""
    # Create image
    img = Image.new('RGB', (size, size), 'white')
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    max_radius = size // 2 - 50
    
    # Draw concentric circles
    for i in range(1, complexity + 1):
        radius = (max_radius // complexity) * i
        draw.ellipse([center - radius, center - radius, 
                     center + radius, center + radius], 
                    outline='black', width=2)
    
    # Draw radiating lines
    num_lines = 8 + (complexity * 2)
    for i in range(num_lines):
        angle = (2 * math.pi * i) / num_lines
        x_end = center + max_radius * math.cos(angle)
        y_end = center + max_radius * math.sin(angle)
        draw.line([center, center, x_end, y_end], fill='black', width=1)
    
    # Add decorative elements based on style
    if style == "Traditional":
        # Add geometric patterns
        for ring in range(2, complexity + 1):
            radius = (max_radius // complexity) * ring
            num_shapes = ring * 6
            for i in range(num_shapes):
                angle = (2 * math.pi * i) / num_shapes
                x_pos = center + radius * math.cos(angle)
                y_pos = center + radius * math.sin(angle)
                
                # Small circles
                draw.ellipse([x_pos - 10, y_pos - 10, x_pos + 10, y_pos + 10], 
                           outline='black', width=1)
    
    elif style == "Abstract":
        # Add flowing curves
        for i in range(complexity * 3):
            angle1 = (2 * math.pi * i) / (complexity * 3)
            angle2 = angle1 + math.pi / 4
            
            radius1 = max_radius * 0.3
            radius2 = max_radius * 0.7
            
            x1 = center + radius1 * math.cos(angle1)
            y1 = center + radius1 * math.sin(angle1)
            x2 = center + radius2 * math.cos(angle2)
            y2 = center + radius2 * math.sin(angle2)
            
            # Curved lines
            draw.arc([x1 - 20, y1 - 20, x1 + 20, y1 + 20], 
                    start=0, end=180, fill='black', width=1)
    
    else:  # Geometric
        # Add triangular patterns
        for ring in range(1, complexity + 1):
            radius = (max_radius // complexity) * ring
            num_triangles = ring * 4
            
            for i in range(num_triangles):
                angle = (2 * math.pi * i) / num_triangles
                x_center = center + radius * math.cos(angle)
                y_center = center + radius * math.sin(angle)
                
                # Small triangle
                triangle_size = 15
                points = []
                for j in range(3):
                    tri_angle = angle + (2 * math.pi * j) / 3
                    x_tri = x_center + triangle_size * math.cos(tri_angle)
                    y_tri = y_center + triangle_size * math.sin(tri_angle)
                    points.append((x_tri, y_tri))
                
                draw.polygon(points, outline='black', width=1)
    
    # Add center decoration
    center_size = 30
    draw.ellipse([center - center_size, center - center_size,
                 center + center_size, center + center_size], 
                outline='black', width=3)
    
    # Add small center pattern
    for i in range(8):
        angle = (2 * math.pi * i) / 8
        x_dot = center + 15 * math.cos(angle)
        y_dot = center + 15 * math.sin(angle)
        draw.ellipse([x_dot - 3, y_dot - 3, x_dot + 3, y_dot + 3], 
                    fill='black')
    
    return img

def image_to_bytes(img, format='PNG'):
    """Convert PIL image to bytes for download"""
    buf = io.BytesIO()
    img.save(buf, format=format, dpi=(300, 300))
    buf.seek(0)
    return buf.getvalue()

# Main app
def main():
    if not word:
        st.info("👆 Please enter an inspiration word to generate your mandala!")
        
        # Show examples
        st.markdown("### 💡 Example Words to Try:")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("**Nature**\n- Flower\n- Ocean\n- Mountain\n- Forest")
        with col2:
            st.markdown("**Emotions**\n- Peace\n- Love\n- Joy\n- Harmony")
        with col3:
            st.markdown("**Spiritual**\n- Unity\n- Balance\n- Light\n- Sacred")
        
        return
    
    # Generate button
    if st.sidebar.button("🎨 Generate Mandala", type="primary"):
        with st.spinner(f"Creating your '{word}' mandala..."):
            # Generate mandala
            mandala_img = create_simple_mandala(word, style, complexity, size)
            
            # Display mandala
            col1, col2, col3 = st.columns([1, 3, 1])
            with col2:
                st.image(mandala_img, caption=f"{style} Mandala: '{word.title()}'", use_column_width=True)
            
            # Download options
            st.markdown("### 📥 Download Your Mandala")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # PNG download
                png_bytes = image_to_bytes(mandala_img, 'PNG')
                st.download_button(
                    label="📱 Download PNG (High Quality)",
                    data=png_bytes,
                    file_name=f"mandala_{word.lower().replace(' ', '_')}.png",
                    mime="image/png"
                )
            
            with col2:
                # JPEG download (smaller file)
                jpg_bytes = image_to_bytes(mandala_img, 'JPEG')
                st.download_button(
                    label="📄 Download JPEG (Smaller File)",
                    data=jpg_bytes,
                    file_name=f"mandala_{word.lower().replace(' ', '_')}.jpg",
                    mime="image/jpeg"
                )
            
            # Success message and tips
            st.success("✅ Mandala generated successfully!")
            
            # Printing tips
            with st.expander("🖨️ Printing Tips"):
                st.markdown("""
                **For Best Results:**
                - Print at actual size (100% scale)
                - Use thick paper (160gsm or cardstock)
                - Set printer to highest quality
                - Use black and white or grayscale mode
                
                **Coloring Tips:**
                - Colored pencils work best for fine details
                - Markers for bold, vibrant colors
                - Gel pens for precise work
                - Watercolors for artistic effects
                """)

if __name__ == "__main__":
    main()

