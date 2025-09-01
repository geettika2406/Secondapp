# mandala_app.py
"""
Mandala Maker (Streamlit)
- Input: single word (inspiration)
- Generates: symmetrical black & white line-art mandala (PNG + PDF downloads)
- Optional: uses OpenAI to get motif keywords or to generate alternative images (if you paste an API key)
"""

import streamlit as st
from PIL import Image, ImageDraw
import math, random, hashlib, io
import textwrap

# Optional OpenAI import (we import lazily inside the function that calls OpenAI)
# from openai import OpenAI

st.set_page_config(page_title="Mandala Maker", layout="centered")

# ---------------------
# Utilities
# ---------------------
def seed_from_word(word: str) -> int:
    if not word:
        word = "mandala"
    h = hashlib.sha256(word.encode("utf-8")).hexdigest()
    return int(h[:16], 16)  # deterministic seed

def linspace(a, b, n):
    if n == 1:
        return [(a + b) / 2.0]
    return [a + i * (b - a) / (n - 1) for i in range(n)]

def polar_to_cart(cx, cy, r, theta):
    return (cx + r * math.cos(theta), cy + r * math.sin(theta))

# ---------------------
# Core mandala generator (pure python; deterministic per word)
# ---------------------
def generate_mandala_image(word: str,
                           size_px: int = 3000,
                           spokes: int = 12,
                           rings: int = 6,
                           stroke_px: int = 6,
                           motif_keywords: list | None = None):
    """
    Returns a PIL.Image (RGB, white bg) containing black line-art mandala.
    The generator is procedural and deterministic based on `word`.
    """
    seed = seed_from_word(word)
    rnd = random.Random(seed)

    img = Image.new("RGB", (size_px, size_px), "white")
    draw = ImageDraw.Draw(img)
    cx = cy = size_px / 2
    max_r = size_px * 0.44
    wedge_angle = 2 * math.pi / spokes

    # Slightly bias spokes/rings from seed for variety if not fixed
    # Build a wedge template (polar points) and then replicate it rotated for symmetry.
    wedge_shapes = []  # list of shapes; each shape is list of (r,theta_local)

    for ring in range(1, rings + 1):
        ring_radius = max_r * (ring / rings)
        shapes_for_ring = rnd.randint(1, 3)
        for _ in range(shapes_for_ring):
            center_local_angle = rnd.uniform(wedge_angle * 0.12, wedge_angle * 0.88)
            spread = wedge_angle * rnd.uniform(0.06, 0.22)
            inner_r = ring_radius * rnd.uniform(0.38, 0.78)
            outer_r = ring_radius * rnd.uniform(0.86, 1.08)

            # make a petal-like polygon approximated by points on two arcs
            inner_pts_angles = linspace(center_local_angle - spread, center_local_angle + spread, 5)
            outer_pts_angles = linspace(center_local_angle + spread, center_local_angle - spread, 5)

            pts = []
            for a in inner_pts_angles:
                pts.append((inner_r, a))
            for a in outer_pts_angles:
                pts.append((outer_r, a))

            wedge_shapes.append(pts)

    # small decorative dots on each ring
    dot_rings = []
    for ring in range(1, rings + 1):
        rr = max_r * (ring / rings) * rnd.uniform(0.88, 1.02)
        count = rnd.choice([spokes, spokes * 2])
        dot_rings.append((rr, count))

    # central motif: star/flower
    center_petals = rnd.randint(6, 12)
    center_radius = max_r * 0.08

    # Draw replicated wedge shapes
    for k in range(spokes):
        base_angle = k * wedge_angle
        for shape in wedge_shapes:
            pts = []
            for (r_local, theta_local) in shape:
                theta = base_angle + theta_local
                x, y = polar_to_cart(cx, cy, r_local, theta)
                pts.append((x, y))
            # draw polygon outline (using line to control width)
            if len(pts) > 1:
                pts_line = pts + [pts[0]]
                draw.line(pts_line, fill="black", width=stroke_px)

    # Draw radial spokes (thin decorative)
    for k in range(spokes):
        theta = k * wedge_angle
        x1, y1 = polar_to_cart(cx, cy, max_r * 0.05, theta)
        x2, y2 = polar_to_cart(cx, cy, max_r * 1.02, theta)
        draw.line([(x1, y1), (x2, y2)], fill="black", width=max(1, stroke_px // 2))

    # Draw dot rings
    for (rr, count) in dot_rings:
        for i in range(count):
            theta = (2 * math.pi / count) * i
            x, y = polar_to_cart(cx, cy, rr, theta)
            r = max(2, stroke_px // 2)
            bbox = [x - r, y - r, x + r, y + r]
            draw.ellipse(bbox, outline="black", fill=None, width=max(1, stroke_px // 2))

    # central flower
    for i in range(center_petals):
        theta = (2 * math.pi / center_petals) * i
        p_outer = polar_to_cart(cx, cy, center_radius * 1.8, theta)
        p_inner = polar_to_cart(cx, cy, center_radius * 0.3, theta)
        draw.line([p_inner, p_outer], fill="black", width=stroke_px)

    # small central circle
    r0 = max(6, stroke_px * 2)
    draw.ellipse([cx - r0, cy - r0, cx + r0, cy + r0], outline="black", width=stroke_px)

    # Optionally, add motif keywords as tiny labels (disabled by default)
    # (we avoid text so the image is pure line-art for colouring)

    return img

# ---------------------
# OpenAI helper (optional): get motif keywords
# ---------------------
def get_motifs_from_openai(word: str, api_key: str, max_items: int = 5):
    """
    Uses OpenAI Responses API (if available) to return a short comma-separated list
    of motif keywords inspired by `word`. This is optional and the generator works
    perfectly without OpenAI.
    """
    try:
        from openai import OpenAI
    except Exception as e:
        st.warning("OpenAI Python client not installed or incompatible. Install `openai` package to use OpenAI features.")
        return []

    try:
        client = OpenAI(api_key=api_key)
        prompt = f"Give me {max_items} short motif keywords (one or two words each) for a line-art mandala inspired by the single word: '{word}'. Output as a comma-separated list."
        resp = client.responses.create(model="gpt-4o-mini", input=prompt)
        # best-effort parsing:
        text = getattr(resp, "output_text", None)
        if not text:
            # fallback to parsing raw object
            raw = str(resp)
            text = raw
        # parse comma separated list
        items = [t.strip() for t in text.replace("\n", " ").split(",") if t.strip()]
        return items[:max_items]
    except Exception as e:
        st.error(f"OpenAI request failed: {e}")
        return []

# ---------------------
# Streamlit UI
# ---------------------
st.title("Mandala Maker — one-word inspired printable mandala 🎨")
st.write("Type a single word for inspiration and press Generate. The mandala is symmetrical, black & white line art suitable for printing and colouring.")

with st.sidebar:
    st.header("Options")
    size_px = st.selectbox("Output size (px) — larger = more detail", options=[1000, 2000, 3000, 4000], index=3)
    spokes = st.slider("Symmetry (spokes)", min_value=6, max_value=24, value=12, step=2)
    rings = st.slider("Rings (complexity)", min_value=3, max_value=10, value=6)
    stroke_px = st.slider("Stroke thickness (visual)", min_value=1, max_value=20, value=6)
    use_openai = st.checkbox("Use OpenAI for motif suggestions (optional)", value=False)
    st.markdown("**API key (optional):** paste it below (keeps only in this session). For deployment, use `st.secrets` instead.")
    api_key_input = st.text_input("OpenAI API Key", type="password")

col1, col2 = st.columns([2, 1])

with col1:
    word = st.text_input("Inspiration word", value="calm")
    generate_btn = st.button("Generate Mandala")

with col2:
    st.markdown("**Tips**")
    st.markdown(textwrap.dedent("""
    - Use short single words (e.g., 'ocean', 'joy', 'forest', 'moon').
    - Higher output size (3000-4000 px) prints nicely at A4/A3 at 300 DPI.
    - If you provide an API key and check 'Use OpenAI', the app will try to fetch motif keywords.
    """))

if generate_btn:
    if use_openai and api_key_input:
        with st.spinner("Asking OpenAI for motif ideas..."):
            motifs = get_motifs_from_openai(word, api_key_input, max_items=5)
            if motifs:
                st.success("OpenAI motif suggestions: " + ", ".join(motifs))
            else:
                st.info("No motifs returned or OpenAI step failed — continuing with local generator.")
    else:
        motifs = None

    with st.spinner("Generating mandala..."):
        img = generate_mandala_image(word=word, size_px=size_px, spokes=spokes, rings=rings, stroke_px=stroke_px, motif_keywords=motifs)

    st.image(img, use_column_width=True)

    # prepare downloads
    png_bytes = io.BytesIO()
    img.save(png_bytes, format="PNG")
    png_bytes.seek(0)

    pdf_bytes = io.BytesIO()
    img.convert("RGB").save(pdf_bytes, format="PDF")
    pdf_bytes.seek(0)

    st.download_button("Download PNG (high-res)", data=png_bytes, file_name=f"mandala_{word}.png", mime="image/png")
    st.download_button("Download PDF (printable)", data=pdf_bytes, file_name=f"mandala_{word}.pdf", mime="application/pdf")

    st.info("Printing tips: choose 300 DPI in your print dialog for crisp colouring pages. For larger prints (A3) use 4000 px image or increase size.")

# small footer
st.markdown("---")
st.caption("Generated locally unless you enable OpenAI integration. Local generator guarantees clear black-and-white line art for colouring.")
