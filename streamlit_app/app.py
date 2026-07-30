import sys
import os

# Add project root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
from src.recommender import recommend_movies
from src.loader import df, indices

# Streamlit Page Config
st.set_page_config(
    page_title="Netflix Content Recommendation System",
    page_icon="🍿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session State Theme Mode
if "theme_mode" not in st.session_state:
    st.session_state["theme_mode"] = "Dark Mode"

# Load CSS
def load_local_css(filename: str = "styles.css"):
    css_path = os.path.join(os.path.dirname(__file__), filename)
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_local_css()

# Inject Dynamic Theme Class
theme_mode = st.session_state["theme_mode"]
theme_class = ""
if theme_mode == "Light Mode":
    theme_class = "light-theme"
elif theme_mode == "System Default":
    theme_class = "system-theme"

js_code = f"""
<script>
    var appElem = window.parent.document.querySelector('.stApp');
    if (appElem) {{
        appElem.classList.remove('light-theme', 'system-theme');
        {f"appElem.classList.add('{theme_class}');" if theme_class else ""}
    }}
</script>
"""
import streamlit.components.v1 as components
components.html(js_code, height=0, width=0)

# Helper to remove newlines and leading whitespace so Streamlit Markdown doesn't parse HTML as code blocks
def render_clean_html(html_str: str):
    clean = "".join([line.strip() for line in html_str.splitlines() if line.strip()])
    st.markdown(clean, unsafe_allow_html=True)

# Helper function to get full details for a title from df
def get_title_details(title_str):
    if not isinstance(title_str, str) or not title_str.strip():
        return None
    matches = df[df["title"].str.lower() == title_str.strip().lower()]
    if not matches.empty:
        return matches.iloc[0]
    return None

# Helper to generate consistent poster gradients based on title hash
GRADIENT_PALETTES = [
    "linear-gradient(135deg, #111827 0%, #374151 100%)",
    "linear-gradient(135deg, #1e1b4b 0%, #312e81 100%)",
    "linear-gradient(135deg, #31121d 0%, #881337 100%)",
    "linear-gradient(135deg, #064e3b 0%, #022c22 100%)",
    "linear-gradient(135deg, #1e293b 0%, #0f172a 100%)",
    "linear-gradient(135deg, #4c0519 0%, #1c1917 100%)",
    "linear-gradient(135deg, #2e1065 0%, #1e1b4b 100%)",
    "linear-gradient(135deg, #14532d 0%, #052e16 100%)",
]

def get_gradient_for_title(title):
    idx = abs(hash(str(title))) % len(GRADIENT_PALETTES)
    return GRADIENT_PALETTES[idx]

# --- Top Header with Navbar & Right Three-Dots Menu ---
nav_col1, nav_col2 = st.columns([12, 1])

with nav_col1:
    render_clean_html("""
    <div class="netflix-navbar">
        <div class="netflix-logo-group">
            <span class="netflix-logo-text">NETFLIX</span>
            <ul class="netflix-nav-links">
                <li class="netflix-nav-link active">Home</li>
                <li class="netflix-nav-link">Movies & Shows</li>
                <li class="netflix-nav-link">Top Recommendations</li>
                <li class="netflix-nav-link">Trending</li>
            </ul>
        </div>
        <span class="netflix-badge-ai">🤖 AI Content Recommender</span>
    </div>
    """)

with nav_col2:
    with st.popover("⋮", help="Appearance & Settings"):
        st.markdown("### 🎨 Theme Mode")
        
        theme_options = ["Dark Mode", "Light Mode", "System Default"]
        curr_index = theme_options.index(st.session_state["theme_mode"])
        
        chosen_theme = st.radio(
            "Select Theme:",
            options=theme_options,
            index=curr_index,
            key="theme_radio"
        )
        
        if chosen_theme != st.session_state["theme_mode"]:
            st.session_state["theme_mode"] = chosen_theme
            st.rerun()

# --- Hero Featured Banner ---
import json

featured_data = [
    {
        "title": "Stranger Things",
        "type": "TV SHOW",
        "year": "2019",
        "rating": "TV-14",
        "duration": "3 Seasons",
        "genres": "TV Horror, TV Mysteries",
        "image": "https://static.tvmaze.com/uploads/images/original_untouched/70/175852.jpg"
    },
    {
        "title": "Inception",
        "type": "MOVIE",
        "year": "2010",
        "rating": "PG-13",
        "duration": "148 min",
        "genres": "Action & Adventure, Sci-Fi & Fantasy",
        "image": "https://image.tmdb.org/t/p/original/8ZTVqvKDQ8emSGUEMjsS4yHAwrp.jpg"
    },
    {
        "title": "Breaking Bad",
        "type": "TV SHOW",
        "year": "2013",
        "rating": "TV-MA",
        "duration": "5 Seasons",
        "genres": "Crime TV Shows, TV Dramas",
        "image": "https://image.tmdb.org/t/p/original/tsRy63Mu5cu8etL1X7ZLyf7UP1M.jpg"
    },
    {
        "title": "Dark",
        "type": "TV SHOW",
        "year": "2020",
        "rating": "TV-MA",
        "duration": "3 Seasons",
        "genres": "Crime TV Shows, International TV Shows",
        "image": "https://static.tvmaze.com/uploads/images/original_untouched/219/547866.jpg"
    },
    {
        "title": "Peaky Blinders",
        "type": "TV SHOW",
        "year": "2019",
        "rating": "TV-MA",
        "duration": "5 Seasons",
        "genres": "British TV Shows, Crime TV Shows",
        "image": "https://static.tvmaze.com/uploads/images/original_untouched/90/226570.jpg"
    },
    {
        "title": "The Matrix",
        "type": "MOVIE",
        "year": "1999",
        "rating": "R",
        "duration": "136 min",
        "genres": "Action & Adventure, Sci-Fi & Fantasy",
        "image": "https://image.tmdb.org/t/p/original/fQq1FWp1rC89xDrRMuyFJdFUdMd.jpg"
    },
    {
        "title": "Lucifer",
        "type": "TV SHOW",
        "year": "2021",
        "rating": "TV-14",
        "duration": "6 Seasons",
        "genres": "Crime TV Shows, TV Comedies",
        "image": "https://static.tvmaze.com/uploads/images/original_untouched/201/503921.jpg"
    }
]

featured_titles = [item["title"] for item in featured_data]
featured_json = json.dumps(featured_data)

import streamlit.components.v1 as components

hero_html = f"""
<!DOCTYPE html>
<html>
<head>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Bebas+Neue&display=swap" rel="stylesheet">
<style>
    body {{
        margin: 0;
        padding: 0;
        background: transparent;
        font-family: 'Inter', sans-serif;
    }}
    .netflix-hero {{
        position: relative;
        width: 100%;
        border-radius: 16px;
        overflow: hidden;
        background-color: #1f1c2c;
        background-size: cover !important;
        background-position: center top !important;
        transition: background-image 1s ease-in-out;
        border: 1px solid rgba(255, 255, 255, 0.08);
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.6);
        height: 380px;
        box-sizing: border-box;
    }}
    .netflix-hero-overlay {{
        padding: 48px 40px;
        background: linear-gradient(90deg, #0b0b0b 35%, rgba(11,11,11,0.85) 60%, rgba(11,11,11,0.4) 100%);
        display: flex;
        flex-direction: column;
        gap: 16px;
        max-width: 650px;
        height: 100%;
        box-sizing: border-box;
    }}
    .netflix-series-tag {{
        display: inline-flex;
        align-items: center;
        gap: 8px;
        font-size: 0.85rem;
        font-weight: 700;
        letter-spacing: 3px;
        color: #E50914;
        text-transform: uppercase;
    }}
    .netflix-hero-title {{
        font-family: 'Bebas Neue', 'Inter', sans-serif;
        font-size: 3.8rem;
        font-weight: 900;
        line-height: 1;
        margin: 0;
        color: #ffffff;
        letter-spacing: 1px;
        text-shadow: 0 4px 15px rgba(0,0,0,0.8);
        transition: opacity 0.3s ease;
    }}
    .netflix-hero-meta {{
        display: flex;
        align-items: center;
        gap: 12px;
        flex-wrap: wrap;
        font-size: 0.95rem;
        color: #ffffff;
    }}
    .match-score {{
        color: #46d369;
        font-weight: 800;
        font-size: 1.05rem;
    }}
    .meta-badge {{
        border: 1px solid rgba(255, 255, 255, 0.4);
        padding: 2px 6px;
        border-radius: 3px;
        font-size: 0.78rem;
        font-weight: 600;
        color: #e5e5e5;
    }}
    .meta-pill {{
        color: #aaaaaa;
        font-weight: 500;
    }}
    .netflix-hero-desc {{
        font-size: 1.02rem;
        line-height: 1.6;
        color: #d1d1d1;
        margin: 4px 0 12px 0;
    }}
</style>
</head>
<body>
    <div class="netflix-hero" id="hero-banner">
        <div class="netflix-hero-overlay">
            <div class="netflix-series-tag">
                <span id="hero-type">🔴 N {featured_data[0]['type']}</span>
            </div>
            <h1 class="netflix-hero-title" id="hero-title">{featured_data[0]['title']}</h1>
            <div class="netflix-hero-meta">
                <span class="match-score">98% Match</span>
                <span class="meta-badge" id="hero-rating">{featured_data[0]['rating']}</span>
                <span class="meta-pill" id="hero-year">{featured_data[0]['year']}</span>
                <span class="meta-pill" id="hero-duration">{featured_data[0]['duration']}</span>
                <span class="meta-badge">4K Ultra HD</span>
                <span class="meta-pill" id="hero-genres">• {featured_data[0]['genres']}</span>
            </div>
            <p class="netflix-hero-desc">
                Discover tailored movie and TV show recommendations powered by machine learning (TF-IDF Vectorization & Cosine Similarity algorithm). Select or type any title below to generate instant content-based matches.
            </p>
        </div>
    </div>
    <script>
        const featuredData = {featured_json};
        let currentIndex = 0;
        
        const banner = document.getElementById('hero-banner');
        const titleEl = document.getElementById('hero-title');
        const typeEl = document.getElementById('hero-type');
        const ratingEl = document.getElementById('hero-rating');
        const yearEl = document.getElementById('hero-year');
        const durationEl = document.getElementById('hero-duration');
        const genresEl = document.getElementById('hero-genres');
        
        function updateBanner(item) {{
            banner.style.backgroundImage = `url('${{item.image}}')`;
            titleEl.style.opacity = 0;
            setTimeout(() => {{
                titleEl.innerText = item.title;
                typeEl.innerText = '🔴 N ' + item.type;
                ratingEl.innerText = item.rating;
                yearEl.innerText = item.year;
                durationEl.innerText = item.duration;
                genresEl.innerText = '• ' + item.genres;
                titleEl.style.opacity = 1;
            }}, 300);
        }}

        if(banner && titleEl) {{
            featuredData.forEach(item => {{
                const img = new Image();
                img.src = item.image;
            }});
            
            // Initial render
            updateBanner(featuredData[0]);

            setInterval(() => {{
                currentIndex = (currentIndex + 1) % featuredData.length;
                updateBanner(featuredData[currentIndex]);
            }}, 6000);
        }}
    </script>
</body>
</html>
"""

components.html(hero_html, height=400, scrolling=False)

# --- Main Search & Recommendation Controls ---
render_clean_html("""
<div class="netflix-section-header">
    <div>
        <h2 class="netflix-section-title">🎬 AI Movie & Show Recommender</h2>
        <p class="netflix-section-subtitle">Search or choose from 8,800+ titles in the Netflix catalog</p>
    </div>
</div>
""")

all_titles = sorted(df["title"].dropna().unique().tolist())

# Quick Selection Chips
st.write("**🔥 Quick Selection Suggestions:**")
chip_cols = st.columns(len(featured_titles[:8]))
clicked_chip = None

for i, f_title in enumerate(featured_titles[:8]):
    if chip_cols[i].button(f"🍿 {f_title}", key=f"chip_btn_{i}"):
        clicked_chip = f_title

# Input columns: Text input search AND Dropdown catalog selector
col_input1, col_input2 = st.columns([1, 1])

with col_input1:
    text_search = st.text_input(
        "Enter Movie Title",
        value=clicked_chip if clicked_chip else "",
        placeholder="e.g. Jaws, Inception, Stranger Things, Dark...",
        help="Type any movie or show title directly"
    )

with col_input2:
    selected_dropdown = st.selectbox(
        "Or Select From Catalog List",
        options=["-- Select Title --"] + all_titles,
        index=0,
        help="Select any title from the 8,800+ titles dataset"
    )

# Determine search query target title
target_movie = ""
if clicked_chip:
    target_movie = clicked_chip
elif text_search.strip():
    target_movie = text_search.strip()
elif selected_dropdown != "-- Select Title --":
    target_movie = selected_dropdown
else:
    target_movie = "Stranger Things"

# Filters Row
col_filter1, col_filter2, col_filter3 = st.columns([2, 2, 2])

with col_filter1:
    num_recommendations = st.slider(
        "Number of Recommendations",
        min_value=1,
        max_value=20,
        value=10,
        help="Adjust how many similar titles to retrieve"
    )

with col_filter2:
    content_type_filter = st.selectbox(
        "Filter Content Type",
        options=["All Types", "Movie", "TV Show"],
        index=0,
        help="Filter recommendations by Movie or TV Show"
    )

with col_filter3:
    st.write("")
    st.write("")
    recommend_button = st.button("🔴 Get Netflix Recommendations", use_container_width=True)

# Process Recommendations
if target_movie:
    with st.spinner(f"Finding Netflix recommendations for '{target_movie}'..."):
        result = recommend_movies(target_movie, num_recommendations=num_recommendations)
    
    if isinstance(result, str):
        st.error(f"⚠️ {result}")
    else:
        render_clean_html(f"""
        <div class="netflix-section-header">
            <div>
                <h3 class="netflix-section-title">Matches Similar to "{target_movie}"</h3>
                <p class="netflix-section-subtitle">Top {len(result)} recommendations based on TF-IDF content similarity</p>
            </div>
        </div>
        """)
        
        # Apply Content Type filter if selected
        filtered_df = result.copy()
        if content_type_filter != "All Types":
            types = []
            for t in filtered_df["Title"]:
                det = get_title_details(t)
                types.append(det["type"] if det is not None and "type" in det else "Unknown")
            filtered_df["Type"] = types
            filtered_df = filtered_df[filtered_df["Type"].str.lower() == content_type_filter.lower()]
        
        if filtered_df.empty:
            st.info(f"No recommendations found matching filter '{content_type_filter}'. Try selecting 'All Types'.")
        else:
            cards_list = []
            for _, row in filtered_df.iterrows():
                rec_title = str(row["Title"])
                rec_genre = str(row.get("Genre", "Drama"))
                rec_rating = str(row.get("Rating", "TV-MA"))
                rec_score = float(row.get("Similarity Score", 0.0))
                
                rec_det = get_title_details(rec_title)
                rec_type = str(rec_det["type"]) if rec_det is not None and "type" in rec_det else "Movie"
                rec_year = str(rec_det["release_year"]) if rec_det is not None and "release_year" in rec_det else "2020"
                rec_duration = str(rec_det["duration"]) if rec_det is not None and "duration" in rec_det else ""
                
                match_pct = int(min(rec_score * 100 + 45, 99)) if rec_score < 1.0 else 99
                bg_gradient = get_gradient_for_title(rec_title)
                
                genre_items = [g.strip() for g in rec_genre.split(",")[:2]]
                genre_html = "".join([f'<span class="genre-tag">{g}</span>' for g in genre_items])
                rating_str = rec_rating if rec_rating and rec_rating != "nan" else "TV-MA"
                
                card_html = (
                    f'<div class="netflix-card">'
                    f'<div class="card-poster" style="background: {bg_gradient};">'
                    f'<span class="poster-n-badge">N</span>'
                    f'<span class="poster-similarity-badge">{match_pct}% Match</span>'
                    f'<div class="poster-title-watermark">{rec_title}</div>'
                    f'</div>'
                    f'<div class="card-body">'
                    f'<h4 class="card-title" title="{rec_title}">{rec_title}</h4>'
                    f'<div class="card-row-meta">'
                    f'<span class="rating-badge">{rating_str}</span>'
                    f'<span class="meta-pill">{rec_year}</span>'
                    f'<span class="meta-pill">{rec_type}</span>'
                    f'</div>'
                    f'<div class="card-genre-tags">{genre_html}</div>'
                    f'<div class="card-footer-info">'
                    f'<span>Score: {rec_score:.3f}</span>'
                    f'<span>{rec_duration}</span>'
                    f'</div>'
                    f'</div>'
                    f'</div>'
                )
                cards_list.append(card_html)
            
            grid_html = f'<div class="netflix-grid">{"".join(cards_list)}</div>'
            render_clean_html(grid_html)
            
            # Metadata Expander & CSV Download
            with st.expander("📊 View Detailed Metadata Table & Export Options"):
                st.dataframe(filtered_df, use_container_width=True)
                csv_data = filtered_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Recommendations CSV",
                    data=csv_data,
                    file_name=f"netflix_recommendations_{target_movie.replace(' ', '_')}.csv",
                    mime="text/csv"
                )

# --- Sidebar Information ---
st.sidebar.markdown("""
<div style="text-align: center; padding: 10px 0;">
    <h2 style="font-family: 'Bebas Neue', sans-serif; font-size: 2.2rem; color: #E50914; margin:0;">NETFLIX AI</h2>
    <p style="color: #888; font-size: 0.85rem; margin-top:0;">Content Recommendation Engine</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📌 Project Information")
st.sidebar.info("""
**Machine Learning Internship Project**
- **Model**: Content-Based Filtering
- **Vectorization**: TF-IDF Vectorizer
- **Similarity Measure**: Cosine Similarity
- **Dataset Size**: 8,807 Netflix Movies & TV Shows
""")

st.sidebar.markdown("### ⚙️ How It Works")
st.sidebar.write("""
1. Extracts text features from genres, cast, director, country, and plot descriptions (`content_soup`).
2. Vectorizes features into high-dimensional space using **TF-IDF**.
3. Computes **Cosine Similarity** matrix across all titles.
4. Ranks and returns top matching content in real-time.
""")

st.sidebar.markdown("---")
st.sidebar.caption("Built with Python, Streamlit, and Scikit-Learn.")

# --- Footer ---
render_clean_html("""
<div class="netflix-footer">
    <div class="footer-links">
        <a href="#" class="footer-link">Questions? Contact Support</a>
        <a href="#" class="footer-link">Help Center</a>
        <a href="#" class="footer-link">Machine Learning Model</a>
        <a href="#" class="footer-link">Terms of Use</a>
        <a href="#" class="footer-link">Privacy Statement</a>
        <a href="#" class="footer-link">Cookie Preferences</a>
    </div>
    <div class="footer-copy">
        © Netflix Content Recommendation System | Machine Learning Internship Project
    </div>
</div>
""")
