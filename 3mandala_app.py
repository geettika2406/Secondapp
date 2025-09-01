import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Circle, Polygon, Wedge
import io
from PIL import Image
import openai
from openai import OpenAI
import base64
import requests
import json

# Set page config
st.set_page_config(
    page_title="Mandala Art Generator",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #4A4A4A;
        text-align: center;
        margin-bottom: 2rem;
        font-family: 'Georgia', serif;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #6A6A6A;
        text-align: center;
        margin-bottom: 1rem;
    }
    .stButton > button {
        background-color: #FF6B6B;
        color: white;
        border-radius: 20px;
        border: none;
        padding: 0.5rem 2rem;
        font-size: 1rem;
        font-weight: bold;
    }
    .stButton > button:hover {
        background-color: #FF5252;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">🎨 Mandala Art Generator</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Transform words into beautiful, printable mandala art</p>', unsafe_allow_html=True)

# Sidebar for inputs
st.sidebar.markdown("## 🛠️ Configuration")

# OpenAI API Key input
api_key = st.sidebar.text_input("Enter OpenAI API Key", type="password", help="Your OpenAI API key is needed to generate AI-inspired patterns")

# Word input
word = st.sidebar.text_input("✨ Inspiration Word", placeholder="e.g., peace, love, nature", help="Enter a word that will inspire your mandala design")

# Mandala style selection
style = st.sidebar.selectbox(
    "🎭 Mandala Style",
    ["Traditional", "Abstract", "Random"],
    help="Choose the style of mandala you want to generate"
)

# Advanced settings
st.sidebar.markdown("### ⚙️ Advanced Settings")
complexity = st.sidebar.slider("Complexity Level", 1, 10, 5, help="Higher values create more intricate patterns")
size = st.sidebar.slider("Image Size", 800, 2000, 1200, step=200, help="Higher resolution for better printing quality")

def get_ai_inspiration(word, style, api_key):
    """Get AI-generated inspiration for mandala patterns based on the word"""
    try:
        client = OpenAI(api_key=api_key)
        
        prompt = f"""
        Create a detailed description for a {style.lower()} mandala design inspired by the word "{word}".
        Include:
        1. Geometric patterns and shapes that relate to this word
        2. Symbolic elements that represent the meaning
        3. Specific design elements like petals, circles, triangles, or organic forms
        4. Color suggestions (though final will be black and white)
        5. Overall mood and energy
        
        Keep it concise but detailed enough for artistic interpretation.
        """
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an expert mandala artist and spiritual guide who creates meaningful, traditional mandala designs."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
    except Exception as e:
        st.error(f"Error getting AI inspiration: {str(e)}")
        return f"Traditional mandala with geometric patterns inspired by {word}"

def create_traditional_mandala(word, complexity, size, ai_inspiration=""):
    """Create a traditional mandala with geometric patterns"""
    fig, ax = plt.subplots(1, 1, figsize=(12, 12))
    ax.set_xlim(-6, 6)
    ax.set_ylim(-6, 6)
    ax.set_aspect('equal')
    ax.axis('off')
    
    # Set background to white
    fig.patch.set_facecolor('white')
    ax.set_facecolor('white')
    
    # Center point
    center = (0, 0)
    
    # Create concentric circles
    for i in range(1, complexity + 1):
        radius = i * 0.8
        circle = Circle(center, radius, fill=False, edgecolor='black', linewidth=1.5)
        ax.add_patch(circle)
    
    # Create radiating petals/segments
    num_segments = 8 + (complexity * 2)
    angle_step = 2 * np.pi / num_segments
    
    for i in range(num_segments):
        angle = i * angle_step
        # Main radiating lines
        x_end = 5 * np.cos(angle)
        y_end = 5 * np.sin(angle)
        ax.plot([0, x_end], [0, y_end], 'k-', linewidth=1)
        
        # Add decorative elements based on word inspiration
        for r in range(1, complexity + 1):
            radius = r * 0.8
            x_pos = radius * np.cos(angle)
            y_pos = radius * np.sin(angle)
            
            # Add small decorative circles
            small_circle = Circle((x_pos, y_pos), 0.1, fill=False, edgecolor='black', linewidth=1)
            ax.add_patch(small_circle)
            
            # Add petal shapes
            if r % 2 == 0:
                petal_angles = np.linspace(angle - 0.2, angle + 0.2, 10)
                petal_x = (radius + 0.3) * np.cos(petal_angles)
                petal_y = (radius + 0.3) * np.sin(petal_angles)
                ax.plot(petal_x, petal_y, 'k-', linewidth=1)
    
    # Add intricate center design
    center_patterns = ['flower', 'star', 'spiral']
    pattern = np.random.choice(center_patterns)
    
    if pattern == 'flower':
        for i in range(8):
            angle = i * np.pi / 4
            x_petal = 0.5 * np.cos(angle)
            y_petal = 0.5 * np.sin(angle)
            petal = Circle((x_petal, y_petal), 0.2, fill=False, edgecolor='black', linewidth=2)
            ax.add_patch(petal)
    
    elif pattern == 'star':
        star_angles = np.linspace(0, 2*np.pi, 6)
        for angle in star_angles:
            x_star = 0.4 * np.cos(angle)
            y_star = 0.4 * np.sin(angle)
            triangle = plt.Polygon([(0, 0), (x_star, y_star), (0.2*np.cos(angle+np.pi/3), 0.2*np.sin(angle+np.pi/3))], 
                                 fill=False, edgecolor='black', linewidth=1.5)
            ax.add_patch(triangle)
    
    # Add word-inspired elements
    if 'love' in word.lower() or 'heart' in word.lower():
        # Add heart-like shapes
        for i in range(4):
            angle = i * np.pi / 2
            x_heart = 2 * np.cos(angle)
            y_heart = 2 * np.sin(angle)
            heart = Circle((x_heart, y_heart), 0.3, fill=False, edgecolor='black', linewidth=1.5)
            ax.add_patch(heart)
    
    plt.title(f'Traditional Mandala: "{word.title()}"', fontsize=16, fontweight='bold', pad=20)
    return fig

def create_abstract_mandala(word, complexity, size, ai_inspiration=""):
    """Create an abstract mandala with flowing patterns"""
    fig, ax = plt.subplots(1, 1, figsize=(12, 12))
    ax.set_xlim(-6, 6)
    ax.set_ylim(-6, 6)
    ax.set_aspect('equal')
    ax.axis('off')
    
    # Set background to white
    fig.patch.set_facecolor('white')
    ax.set_facecolor('white')
    
    # Create flowing, organic shapes
    theta = np.linspace(0, 2*np.pi, 1000)
    
    for i in range(complexity):
        # Create organic, flowing shapes
        r = (3 + i * 0.5) * (1 + 0.3 * np.sin(8 * theta + i) * np.cos(6 * theta))
        x = r * np.cos(theta)
        y = r * np.sin(theta)
        ax.plot(x, y, 'k-', linewidth=1.5, alpha=0.8)
        
        # Add inner flowing patterns
        for j in range(3):
            r_inner = (1 + j * 0.5) * (1 + 0.5 * np.sin(12 * theta + i + j) * np.cos(4 * theta))
            x_inner = r_inner * np.cos(theta)
            y_inner = r_inner * np.sin(theta)
            ax.plot(x_inner, y_inner, 'k-', linewidth=1, alpha=0.6)
    
    # Add spiral elements
    spiral_theta = np.linspace(0, 6*np.pi, 300)
    for i in range(4):
        angle_offset = i * np.pi / 2
        r_spiral = spiral_theta / (2*np.pi) * 0.5
        x_spiral = r_spiral * np.cos(spiral_theta + angle_offset)
        y_spiral = r_spiral * np.sin(spiral_theta + angle_offset)
        ax.plot(x_spiral, y_spiral, 'k-', linewidth=1, alpha=0.7)
    
    # Add decorative dots and small elements
    np.random.seed(hash(word) % 1000)  # Seed based on word for consistency
    for i in range(complexity * 20):
        angle = np.random.random() * 2 * np.pi
        radius = np.random.random() * 4 + 1
        x_dot = radius * np.cos(angle)
        y_dot = radius * np.sin(angle)
        dot = Circle((x_dot, y_dot), 0.05, fill=True, color='black', alpha=0.6)
        ax.add_patch(dot)
    
    plt.title(f'Abstract Mandala: "{word.title()}"', fontsize=16, fontweight='bold', pad=20)
    return fig

def create_random_mandala(word, complexity, size, ai_inspiration=""):
    """Create a random mandala combining various elements"""
    fig, ax = plt.subplots(1, 1, figsize=(12, 12))
    ax.set_xlim(-6, 6)
    ax.set_ylim(-6, 6)
    ax.set_aspect('equal')
    ax.axis('off')
    
    # Set background to white
    fig.patch.set_facecolor('white')
    ax.set_facecolor('white')
    
    # Seed random generator based on word
    np.random.seed(hash(word) % 1000)
    
    # Random combination of elements
    elements = ['circles', 'polygons', 'spirals', 'petals', 'stars']
    selected_elements = np.random.choice(elements, size=3, replace=False)
    
    for element in selected_elements:
        if element == 'circles':
            for i in range(complexity * 2):
                radius = np.random.random() * 3 + 0.5
                angle = np.random.random() * 2 * np.pi
                x_pos = (np.random.random() * 2 + 1) * np.cos(angle)
                y_pos = (np.random.random() * 2 + 1) * np.sin(angle)
                circle = Circle((x_pos, y_pos), np.random.random() * 0.5 + 0.1, 
                              fill=False, edgecolor='black', linewidth=1.5)
                ax.add_patch(circle)
        
        elif element == 'polygons':
            for i in range(complexity):
                sides = np.random.randint(3, 8)
                angles = np.linspace(0, 2*np.pi, sides+1)
                radius = np.random.random() * 2 + 1
                center_angle = np.random.random() * 2 * np.pi
                center_radius = np.random.random() * 3
                center_x = center_radius * np.cos(center_angle)
                center_y = center_radius * np.sin(center_angle)
                
                points = []
                for angle in angles[:-1]:
                    x = center_x + radius * np.cos(angle)
                    y = center_y + radius * np.sin(angle)
                    points.append([x, y])
                
                polygon = Polygon(points, fill=False, edgecolor='black', linewidth=1.5)
                ax.add_patch(polygon)
        
        elif element == 'spirals':
            for i in range(complexity // 2):
                spiral_theta = np.linspace(0, 4*np.pi, 200)
                start_angle = np.random.random() * 2 * np.pi
                start_radius = np.random.random() * 2 + 1
                start_x = start_radius * np.cos(start_angle)
                start_y = start_radius * np.sin(start_angle)
                
                r_spiral = spiral_theta / (4*np.pi) * 2
                x_spiral = start_x + r_spiral * np.cos(spiral_theta)
                y_spiral = start_y + r_spiral * np.sin(spiral_theta)
                ax.plot(x_spiral, y_spiral, 'k-', linewidth=1, alpha=0.7)
    
    # Add central focal point
    center_circle = Circle((0, 0), 0.5, fill=False, edgecolor='black', linewidth=3)
    ax.add_patch(center_circle)
    
    plt.title(f'Random Mandala: "{word.title()}"', fontsize=16, fontweight='bold', pad=20)
    return fig

def save_high_res_image(fig, word, format='PNG'):
    """Save the mandala as high-resolution image"""
    buf = io.BytesIO()
    if format.upper() == 'PNG':
        fig.savefig(buf, format='png', dpi=300, bbox_inches='tight', 
                   facecolor='white', edgecolor='none', pad_inches=0.1)
    else:  # PDF
        fig.savefig(buf, format='pdf', dpi=300, bbox_inches='tight', 
                   facecolor='white', edgecolor='none', pad_inches=0.1)
    buf.seek(0)
    return buf

# Main app logic
def main():
    if not word:
        st.info("👆 Please enter an inspiration word in the sidebar to get started!")
        st.markdown("""
        ### How it works:
        1. **Enter your OpenAI API key** (optional, but recommended for AI-inspired patterns)
        2. **Type an inspiration word** (e.g., "peace", "love", "nature")
        3. **Choose a mandala style** (Traditional, Abstract, or Random)
        4. **Adjust complexity and size** as needed
        5. **Generate and download** your printable mandala!
        
        ### Tips for best results:
        - Use meaningful words that inspire you
        - Higher complexity creates more intricate patterns
        - Larger sizes are better for printing
        - Traditional style works best for classic coloring books
        """)
        return
    
    # Generate button
    if st.sidebar.button("🎨 Generate Mandala", type="primary"):
        with st.spinner("Creating your unique mandala..."):
            # Get AI inspiration if API key is provided
            ai_inspiration = ""
            if api_key and api_key.strip():
                try:
                    ai_inspiration = get_ai_inspiration(word, style, api_key)
                    st.success("✨ AI inspiration generated successfully!")
                except Exception as e:
                    st.warning("Could not get AI inspiration, but proceeding with word-based generation.")
            
            # Generate mandala based on style
            if style == "Traditional":
                fig = create_traditional_mandala(word, complexity, size, ai_inspiration)
            elif style == "Abstract":
                fig = create_abstract_mandala(word, complexity, size, ai_inspiration)
            else:  # Random
                fig = create_random_mandala(word, complexity, size, ai_inspiration)
            
            # Display the mandala
            col1, col2, col3 = st.columns([1, 3, 1])
            with col2:
                st.pyplot(fig, use_container_width=True)
            
            # Show AI inspiration if available
            if ai_inspiration and api_key:
                st.markdown("### 🤖 AI Design Inspiration:")
                st.info(ai_inspiration)
            
            # Download options
            st.markdown("### 📥 Download Options")
            col1, col2 = st.columns(2)
            
            with col1:
                # PNG download
                png_buf = save_high_res_image(fig, word, 'PNG')
                st.download_button(
                    label="📱 Download PNG (High Resolution)",
                    data=png_buf.getvalue(),
                    file_name=f"mandala_{word.lower().replace(' ', '_')}.png",
                    mime="image/png",
                    help="Perfect for digital use and most printers"
                )
            
            with col2:
                # PDF download
                pdf_buf = save_high_res_image(fig, word, 'PDF')
                st.download_button(
                    label="📄 Download PDF (Print Ready)",
                    data=pdf_buf.getvalue(),
                    file_name=f"mandala_{word.lower().replace(' ', '_')}.pdf",
                    mime="application/pdf",
                    help="Best for professional printing and scaling"
                )
            
            # Printing tips
            st.markdown("### 🖨️ Printing Tips:")
            st.markdown("""
            - **Paper**: Use thick paper (160gsm+) or cardstock for best results
            - **Size**: Print at actual size or scale to fit your preferred paper
            - **Settings**: Use highest quality print settings
            - **Colors**: Perfect for colored pencils, markers, or crayons
            """)
            
            plt.close(fig)  # Clean up to prevent memory issues

if __name__ == "__main__":
    main()