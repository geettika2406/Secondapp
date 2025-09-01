import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib import path
import math
import io
import base64
from PIL import Image, ImageDraw
import openai
import json
import random

# Set page config
st.set_page_config(
    page_title="Mandala Art Generator", 
    page_icon="🎨", 
    layout="wide"
)

def create_mandala_from_attributes(word, attributes, size=1000):
    """Create a mandala based on word attributes"""
    fig, ax = plt.subplots(1, 1, figsize=(size/100, size/100), dpi=100)
    ax.set_xlim(-1, 1)
    ax.set_ylim(-1, 1)
    ax.set_aspect('equal')
    ax.axis('off')
    fig.patch.set_facecolor('white')
    
    # Extract attributes for mandala generation
    complexity = attributes.get('complexity', 5)
    symmetry = attributes.get('symmetry', 8)
    organic = attributes.get('organic_feel', 0.5)
    geometric = attributes.get('geometric_feel', 0.5)
    
    # Center point
    center = (0, 0)
    
    # Create concentric circles based on complexity
    num_layers = min(complexity, 8)
    
    for layer in range(num_layers):
        radius = (layer + 1) * 0.12
        
        # Main circle
        circle = patches.Circle(center, radius, fill=False, edgecolor='black', linewidth=1.5)
        ax.add_patch(circle)
        
        # Add symmetrical patterns
        for i in range(symmetry):
            angle = 2 * math.pi * i / symmetry
            
            # Petals or geometric shapes
            if organic > 0.5:
                # Create petal-like shapes
                petal_x = center[0] + radius * 0.8 * math.cos(angle)
                petal_y = center[1] + radius * 0.8 * math.sin(angle)
                
                # Create petal path
                petal_size = 0.05 + layer * 0.01
                petal_angles = np.linspace(angle - 0.3, angle + 0.3, 20)
                petal_x_coords = petal_x + petal_size * np.cos(petal_angles) * (1 + 0.5 * np.sin(3 * petal_angles))
                petal_y_coords = petal_y + petal_size * np.sin(petal_angles) * (1 + 0.5 * np.sin(3 * petal_angles))
                
                ax.plot(petal_x_coords, petal_y_coords, 'k-', linewidth=1)
            
            if geometric > 0.3:
                # Add geometric elements
                elem_x = center[0] + radius * 0.6 * math.cos(angle)
                elem_y = center[1] + radius * 0.6 * math.sin(angle)
                
                # Diamond shapes
                diamond_size = 0.03 + layer * 0.005
                diamond = patches.RegularPolygon((elem_x, elem_y), 4, radius=diamond_size, 
                                               orientation=angle, fill=False, 
                                               edgecolor='black', linewidth=1)
                ax.add_patch(diamond)
        
        # Add intricate inner patterns
        if layer > 0:
            inner_radius = radius * 0.7
            for i in range(symmetry * 2):
                inner_angle = 2 * math.pi * i / (symmetry * 2)
                start_x = center[0] + inner_radius * math.cos(inner_angle)
                start_y = center[1] + inner_radius * math.sin(inner_angle)
                end_x = center[0] + radius * 0.9 * math.cos(inner_angle)
                end_y = center[1] + radius * 0.9 * math.sin(inner_angle)
                
                ax.plot([start_x, end_x], [start_y, end_y], 'k-', linewidth=0.8, alpha=0.7)
    
    # Add central pattern
    central_symmetry = symmetry if symmetry <= 12 else 8
    central_poly = patches.RegularPolygon(center, central_symmetry, radius=0.08, 
                                        fill=False, edgecolor='black', linewidth=2)
    ax.add_patch(central_poly)
    
    # Add decorative elements around the center
    for i in range(central_symmetry):
        angle = 2 * math.pi * i / central_symmetry
        deco_x = center[0] + 0.04 * math.cos(angle)
        deco_y = center[1] + 0.04 * math.sin(angle)
        decoration = patches.Circle((deco_x, deco_y), 0.01, fill=True, color='black')
        ax.add_patch(decoration)
    
    plt.tight_layout()
    return fig

def get_word_attributes(word, api_key):
    """Get creative attributes for a word using OpenAI API"""
    try:
        client = openai.OpenAI(api_key=api_key)
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": """You are a creative assistant that analyzes words to create artistic mandala designs. 
                For any given word, provide attributes that would influence a mandala design.
                
                Return ONLY a JSON object with these exact keys:
                - complexity: integer 3-8 (how complex the mandala should be)
                - symmetry: integer 4-16 (number of symmetrical sections)
                - organic_feel: float 0.0-1.0 (how organic vs geometric, 1.0 = very organic)
                - geometric_feel: float 0.0-1.0 (how geometric, 1.0 = very geometric)
                - energy_level: float 0.0-1.0 (calm to energetic)
                - description: string (brief description of why these attributes fit the word)
                
                Example: {"complexity": 6, "symmetry": 8, "organic_feel": 0.7, "geometric_feel": 0.4, "energy_level": 0.6, "description": "Nature-inspired with flowing elements"}"""},
                {"role": "user", "content": f"Analyze the word: {word}"}
            ],
            max_tokens=200,
            temperature=0.7
        )
        
        # Parse the JSON response
        content = response.choices[0].message.content.strip()
        # Remove any markdown formatting if present
        if content.startswith('```json'):
            content = content[7:]
        if content.endswith('```'):
            content = content[:-3]
        
        attributes = json.loads(content)
        return attributes
        
    except Exception as e:
        # Fallback attributes if API fails
        st.warning(f"Using default attributes due to API error: {str(e)}")
        return {
            'complexity': random.randint(4, 7),
            'symmetry': random.choice([6, 8, 10, 12]),
            'organic_feel': random.uniform(0.3, 0.8),
            'geometric_feel': random.uniform(0.3, 0.8),
            'energy_level': random.uniform(0.4, 0.8),
            'description': f"Default artistic interpretation of '{word}'"
        }

def fig_to_base64(fig):
    """Convert matplotlib figure to base64 string"""
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=300, bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    buf.seek(0)
    img_str = base64.b64encode(buf.read()).decode()
    buf.close()
    plt.close(fig)
    return img_str

def create_download_link(fig, filename):
    """Create download link for the mandala"""
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    buf.seek(0)
    
    st.download_button(
        label="📥 Download High-Resolution PNG",
        data=buf,
        file_name=f"{filename}_mandala.png",
        mime="image/png",
        help="Download your mandala as a high-resolution PNG for printing"
    )

# Main App Interface
st.title("🎨 AI-Powered Mandala Art Generator")
st.markdown("### Transform any word into beautiful, printable mandala art!")

# Sidebar for settings
with st.sidebar:
    st.header("🔑 API Configuration")
    api_key = st.text_input(
        "Enter your OpenAI API Key:", 
        type="password",
        help="Your API key is used securely and not stored. Get one from https://platform.openai.com"
    )
    
    st.header("🎨 Generation Settings")
    image_size = st.selectbox(
        "Image Quality:",
        options=[800, 1000, 1200, 1500],
        index=1,
        help="Higher values = better quality for printing"
    )
    
    st.header("ℹ️ About")
    st.info("""
    This app uses AI to analyze your word and create a unique mandala design based on its meaning, emotion, and cultural associations.
    
    **Perfect for:**
    - Meditation & mindfulness
    - Art therapy
    - Educational activities
    - Decorative prints
    - Personalized gifts
    """)

# Main interface
col1, col2 = st.columns([1, 1])

with col1:
    st.header("✨ Create Your Mandala")
    
    # Word input
    inspiration_word = st.text_input(
        "Enter your inspiration word:",
        placeholder="e.g., love, peace, ocean, strength...",
        help="Any word that inspires you - the AI will create a mandala reflecting its essence"
    )
    
    # Generate button
    if st.button("🎨 Generate Mandala", type="primary", disabled=not (inspiration_word and api_key)):
        if not api_key:
            st.error("Please enter your OpenAI API key in the sidebar.")
        elif not inspiration_word:
            st.error("Please enter an inspiration word.")
        else:
            with st.spinner("🤖 Analyzing your word with AI..."):
                # Get AI-generated attributes
                attributes = get_word_attributes(inspiration_word, api_key)
                
                # Store in session state
                st.session_state.word = inspiration_word
                st.session_state.attributes = attributes
                st.session_state.mandala_generated = True
    
    # Display word analysis if available
    if hasattr(st.session_state, 'attributes') and st.session_state.attributes:
        st.subheader(f"🧠 AI Analysis of '{st.session_state.word}'")
        attr = st.session_state.attributes
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Complexity", f"{attr['complexity']}/8")
            st.metric("Symmetry", f"{attr['symmetry']}-fold")
        with col_b:
            st.metric("Organic Feel", f"{attr['organic_feel']:.1f}")
            st.metric("Energy Level", f"{attr['energy_level']:.1f}")
        
        st.write(f"**Design Rationale:** {attr['description']}")

with col2:
    st.header("🖼️ Your Mandala")
    
    # Generate and display mandala
    if hasattr(st.session_state, 'mandala_generated') and st.session_state.mandala_generated:
        with st.spinner("🎨 Creating your mandala..."):
            # Generate the mandala
            mandala_fig = create_mandala_from_attributes(
                st.session_state.word, 
                st.session_state.attributes, 
                image_size
            )
            
            # Display the mandala
            st.pyplot(mandala_fig, use_container_width=True)
            
            # Download options
            st.subheader("📥 Download Options")
            
            col_d1, col_d2 = st.columns(2)
            with col_d1:
                create_download_link(mandala_fig, st.session_state.word)
            
            with col_d2:
                st.button("🔄 Generate New Variation", 
                         help="Generate a new mandala with the same word but different random elements",
                         on_click=lambda: setattr(st.session_state, 'mandala_generated', True))
    
    else:
        st.info("👈 Enter a word and your API key, then click 'Generate Mandala' to create your artwork!")
        
        # Example gallery
        st.subheader("🎨 Example Mandalas")
        st.write("*Here's what you can create:*")
        
        # You could add some example images here
        example_words = ["Love", "Ocean", "Strength", "Peace", "Joy"]
        selected_example = st.selectbox("Preview examples:", ["Select an example..."] + example_words)
        
        if selected_example != "Select an example...":
            st.info(f"💡 Try generating a mandala with the word '{selected_example}' to see the magic!")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray;'>
    <p>🎨 Created with love for art and mindfulness | 
    <a href='https://platform.openai.com' target='_blank'>Get OpenAI API Key</a> | 
    Made with Streamlit & Python</p>
</div>
""", unsafe_allow_html=True)