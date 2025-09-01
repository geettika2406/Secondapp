import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Circle, Polygon
import math
import hashlib
from io import BytesIO
import base64

# Set page configuration
st.set_page_config(
    page_title="Mandala Art Generator",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded"
)

def word_to_seed(word):
    """Convert a word to a reproducible seed for random generation"""
    return int(hashlib.md5(word.lower().encode()).hexdigest()[:8], 16)

def get_word_properties(word):
    """Extract properties from word to influence mandala design"""
    properties = {}
    
    # Number of layers based on word length
    properties['layers'] = min(max(len(word), 3), 8)
    
    # Symmetry order based on vowel count
    vowels = sum(1 for char in word.lower() if char in 'aeiou')
    properties['symmetry'] = max(vowels * 2, 6)
    
    # Complexity based on unique characters
    unique_chars = len(set(word.lower()))
    properties['complexity'] = min(unique_chars, 10)
    
    # Pattern type based on first character
    first_char_value = ord(word[0].lower()) - ord('a')
    properties['pattern_type'] = first_char_value % 4
    
    return properties

def draw_petal_pattern(ax, center, radius, angle_offset, num_petals, color='black', linewidth=1):
    """Draw a petal pattern around a center point"""
    for i in range(num_petals):
        angle = (2 * math.pi * i / num_petals) + angle_offset
        
        # Calculate petal points
        inner_radius = radius * 0.3
        outer_radius = radius
        
        # Create petal shape
        angles = np.linspace(0, 2*math.pi, 20)
        petal_x = center[0] + outer_radius * np.cos(angle) + inner_radius * np.cos(angles + angle)
        petal_y = center[1] + outer_radius * np.sin(angle) + inner_radius * np.sin(angles + angle)
        
        # Draw petal outline
        ax.plot(petal_x, petal_y, color=color, linewidth=linewidth)

def draw_geometric_pattern(ax, center, radius, sides, angle_offset, color='black', linewidth=1):
    """Draw geometric patterns like triangles, squares, hexagons"""
    angles = np.linspace(0, 2*math.pi, sides+1) + angle_offset
    x_coords = center[0] + radius * np.cos(angles)
    y_coords = center[1] + radius * np.sin(angles)
    
    ax.plot(x_coords, y_coords, color=color, linewidth=linewidth)

def draw_star_pattern(ax, center, outer_radius, inner_radius, points, angle_offset, color='black', linewidth=1):
    """Draw star patterns"""
    angles = []
    radii = []
    
    for i in range(points * 2):
        angle = (math.pi * i / points) + angle_offset
        radius = outer_radius if i % 2 == 0 else inner_radius
        angles.append(angle)
        radii.append(radius)
    
    # Close the star
    angles.append(angles[0])
    radii.append(radii[0])
    
    x_coords = [center[0] + r * math.cos(a) for a, r in zip(angles, radii)]
    y_coords = [center[1] + r * math.sin(a) for a, r in zip(angles, radii)]
    
    ax.plot(x_coords, y_coords, color=color, linewidth=linewidth)

def draw_circle_pattern(ax, center, radius, num_circles, color='black', linewidth=1):
    """Draw concentric circles or circle patterns"""
    for i in range(num_circles):
        circle_radius = radius * (i + 1) / num_circles
        circle = Circle(center, circle_radius, fill=False, color=color, linewidth=linewidth)
        ax.add_patch(circle)

def draw_dots_pattern(ax, center, radius, num_dots, color='black', size=20):
    """Draw decorative dots around a circle"""
    for i in range(num_dots):
        angle = 2 * math.pi * i / num_dots
        x = center[0] + radius * math.cos(angle)
        y = center[1] + radius * math.sin(angle)
        ax.scatter(x, y, c=color, s=size, marker='o')

def generate_mandala(word, size=(12, 12)):
    """Generate a mandala based on the input word"""
    # Set up the plot
    fig, ax = plt.subplots(figsize=size)
    ax.set_xlim(-6, 6)
    ax.set_ylim(-6, 6)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_facecolor('white')
    
    # Set random seed based on word
    np.random.seed(word_to_seed(word))
    
    # Get word properties
    props = get_word_properties(word)
    center = (0, 0)
    
    # Draw layers from outside to inside
    max_radius = 5.5
    
    for layer in range(props['layers']):
        radius = max_radius * (props['layers'] - layer) / props['layers']
        angle_offset = np.random.random() * 2 * math.pi
        
        # Choose pattern type based on layer and word properties
        pattern_choice = (props['pattern_type'] + layer) % 5
        
        if pattern_choice == 0:
            # Petal patterns
            num_petals = props['symmetry'] + np.random.randint(-2, 3)
            draw_petal_pattern(ax, center, radius, angle_offset, max(num_petals, 4))
            
        elif pattern_choice == 1:
            # Geometric patterns
            sides = props['symmetry'] // 2 + np.random.randint(1, 4)
            draw_geometric_pattern(ax, center, radius, max(sides, 3), angle_offset)
            
        elif pattern_choice == 2:
            # Star patterns
            points = props['symmetry'] // 2 + np.random.randint(1, 3)
            inner_radius = radius * (0.4 + np.random.random() * 0.3)
            draw_star_pattern(ax, center, radius, inner_radius, max(points, 3), angle_offset)
            
        elif pattern_choice == 3:
            # Circle patterns
            num_circles = min(props['complexity'] // 2 + 1, 5)
            draw_circle_pattern(ax, center, radius, num_circles)
            
        else:
            # Dot patterns
            num_dots = props['symmetry'] * 2 + np.random.randint(0, 6)
            dot_size = max(10, 30 - layer * 3)
            draw_dots_pattern(ax, center, radius, num_dots, size=dot_size)
    
    # Add center element
    center_pattern = props['pattern_type'] % 3
    if center_pattern == 0:
        # Center circle
        center_circle = Circle(center, 0.3, fill=False, color='black', linewidth=2)
        ax.add_patch(center_circle)
    elif center_pattern == 1:
        # Center star
        draw_star_pattern(ax, center, 0.4, 0.2, 8, 0, linewidth=2)
    else:
        # Center flower
        draw_petal_pattern(ax, center, 0.3, 0, 8, linewidth=2)
    
    # Add outer border
    outer_circle = Circle(center, max_radius, fill=False, color='black', linewidth=3)
    ax.add_patch(outer_circle)
    
    plt.tight_layout()
    return fig

def fig_to_base64(fig):
    """Convert matplotlib figure to base64 string"""
    buffer = BytesIO()
    fig.savefig(buffer, format='png', dpi=300, bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.getvalue()).decode()
    buffer.close()
    return image_base64

def main():
    # Title and description
    st.title("🌸 Mandala Art Generator")
    st.markdown("""
    Create beautiful, printable mandala art based on any word! 
    Each word generates a unique, symmetrical design perfect for coloring.
    """)
    
    # Sidebar for controls
    with st.sidebar:
        st.header("🎨 Design Controls")
        
        # Word input
        inspiration_word = st.text_input(
            "Enter your inspiration word:",
            value="harmony",
            help="Any word will work! Try names, emotions, or concepts."
        )
        
        # Size options
        size_option = st.selectbox(
            "Choose print size:",
            ["Small (8x8 inches)", "Medium (10x10 inches)", "Large (12x12 inches)"],
            index=1
        )
        
        size_map = {
            "Small (8x8 inches)": (8, 8),
            "Medium (10x10 inches)": (10, 10),
            "Large (12x12 inches)": (12, 12)
        }
        
        # Generate button
        generate_btn = st.button("🎨 Generate Mandala", type="primary")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if inspiration_word and (generate_btn or 'current_word' not in st.session_state or st.session_state.current_word != inspiration_word):
            st.session_state.current_word = inspiration_word
            
            with st.spinner(f"Creating mandala inspired by '{inspiration_word}'..."):
                # Generate the mandala
                fig = generate_mandala(inspiration_word, size_map[size_option])
                st.session_state.current_fig = fig
                
                # Display the mandala
                st.pyplot(fig)
                
                # Prepare download
                image_base64 = fig_to_base64(fig)
                
                # Download button
                st.download_button(
                    label="📥 Download High-Res PNG",
                    data=base64.b64decode(image_base64),
                    file_name=f"mandala_{inspiration_word}_{size_option.split()[0].lower()}.png",
                    mime="image/png"
                )
        
        elif 'current_fig' in st.session_state:
            st.pyplot(st.session_state.current_fig)
            
            # Re-create download button
            image_base64 = fig_to_base64(st.session_state.current_fig)
            st.download_button(
                label="📥 Download High-Res PNG",
                data=base64.b64decode(image_base64),
                file_name=f"mandala_{st.session_state.current_word}_{size_option.split()[0].lower()}.png",
                mime="image/png"
            )
        
        else:
            st.info("👈 Enter a word and click 'Generate Mandala' to create your artwork!")
    
    with col2:
        st.subheader("ℹ️ How it works")
        st.markdown("""
        **Word Analysis:**
        - Word length → Number of layers
        - Vowels → Symmetry patterns
        - Unique letters → Complexity
        - First letter → Pattern style
        
        **Perfect for:**
        - Meditation & relaxation
        - Art therapy
        - Gifts & decorations
        - Creative projects
        
        **Tips:**
        - Try meaningful words like names or emotions
        - Each word creates a unique design
        - High-resolution downloads perfect for printing
        - Black & white design ideal for coloring
        """)
        
        if 'current_word' in st.session_state:
            props = get_word_properties(st.session_state.current_word)
            st.subheader(f"✨ '{st.session_state.current_word}' Properties")
            st.write(f"**Layers:** {props['layers']}")
            st.write(f"**Symmetry:** {props['symmetry']}-fold")
            st.write(f"**Complexity:** {props['complexity']}/10")

if __name__ == "__main__":
    main()