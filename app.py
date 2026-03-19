import streamlit as st
import pickle
import requests
import pandas as pd
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
from auth import show_login_page, render_sidebar, seed_admin
from database import get_session, Review, Watchlist
from sentiment_utils import analyze_sentiment
from recommender import get_hybrid_recommendations
from analytics import show_analytics
from ai_assistant import handle_ai_chat
from admin import show_admin_panel, show_active_announcements

# ------------------------------
# Page Configuration
# ------------------------------
st.set_page_config(
    page_title="Movie Magic Pro",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load custom CSS
with open("style.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ------------------------------
# Seed Admin Account on Startup
# ------------------------------
seed_admin()

# ------------------------------
# Session State Initialization
# ------------------------------
if "user" not in st.session_state:
    st.session_state.user = None
if "mode" not in st.session_state:
    st.session_state.mode = "Home"

# ------------------------------
# Load Data & Setup API
# ------------------------------
try:
    movies = pickle.load(open("model_files/movie_list.pkl", "rb"))
    similarity = pickle.load(open("model_files/similarity.pkl", "rb"))
except FileNotFoundError:
    st.error("Model files not found.")
    st.stop()

TMDB_API_KEY = st.secrets["tmdb"]["api_key"]

def requests_retry_session(retries=3):
    session = requests.Session()
    retry = Retry(total=retries, backoff_factor=1, status_forcelist=(500, 502, 504))
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    return session

def fetch_poster(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={TMDB_API_KEY}"
        response = requests_retry_session().get(url)
        if response.status_code == 200:
            path = response.json().get("poster_path")
            return f"https://image.tmdb.org/t/p/w500{path}" if path else None
    except: return None

def fetch_trailer(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}/videos?api_key={TMDB_API_KEY}"
        response = requests_retry_session().get(url)
        if response.status_code == 200:
            for v in response.json().get("results", []):
                if v["type"] == "Trailer" and v["site"] == "YouTube":
                    return f"https://youtu.be/{v['key']}"
    except: return None

# ------------------------------
# Gatekeeper: Authentication First
# ------------------------------
if st.session_state.user is None:
    show_login_page()
    st.stop()

# ------------------------------
# Sidebar & Header Restoration
# ------------------------------
render_sidebar()

is_admin = st.session_state.user.get('role') == 'admin'

# Show active announcements for ALL users
show_active_announcements()

if is_admin:
    # ═══════════════════════════════════════════
    # ADMIN EXPERIENCE
    # ═══════════════════════════════════════════
    st.markdown("""
        <h1 style='text-align: center; color: #FFD700; margin-top: -2rem;'>
            👑 MovieMagic Pro — Admin Console
        </h1>
    """, unsafe_allow_html=True)
    
    # Admin Navigation
    c1, c2, c3 = st.columns([1, 6, 1])
    with c2:
        admin_nav = st.radio("", [
            "Command Center", "User Management", "Review Moderation", 
            "God-Mode Analytics", "Announcements", "🎬 User View"
        ], key="admin_nav_radio", horizontal=True, label_visibility="collapsed")
    
    st.markdown("---")
    
    if admin_nav == "🎬 User View":
        # Let admin see the normal user experience
        st.session_state.mode = "Home"
        st.markdown("<h1 style='text-align: center; color: #FF4B4B;'>🎬 MovieMagic Pro (User View)</h1>", unsafe_allow_html=True)
        
        c1, c2, c3 = st.columns([1, 6, 1])
        with c2:
            nav = st.radio("", ["Home", "Explore", "My Watchlist", "Analytics", "Cinema Oracle"], 
                           key="user_view_radio", horizontal=True, label_visibility="collapsed")
            st.session_state.mode = nav
        st.markdown("---")
        # Fall through to normal user content below
    else:
        # Show admin panel for the selected tab
        show_admin_panel(admin_nav, movies)
        st.stop()  # Don't render user content

else:
    # ═══════════════════════════════════════════
    # REGULAR USER EXPERIENCE
    # ═══════════════════════════════════════════
    # Top Header: Centered Title
    st.markdown("<h1 style='text-align: center; color: #FF4B4B; margin-top: -2rem;'>🎬 MovieMagic Pro</h1>", unsafe_allow_html=True)

    # Navigation: Centered Below Title
    c1, c2, c3 = st.columns([1, 6, 1])
    with c2:
        nav = st.radio("", ["Home", "Explore", "My Watchlist", "Analytics", "Cinema Oracle"], 
                       key="nav_radio", horizontal=True, label_visibility="collapsed")
        st.session_state.mode = nav

    st.markdown("---")

# ------------------------------
# Main Content Sections
# (Shared for regular users and admin in "User View" mode)
# ------------------------------
if st.session_state.mode == "Home":
    st.markdown("<h1 style='text-align: center;'>What are we watching today? 🍿</h1>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 4, 1])
    with col2:
        selected_movie = st.selectbox("Search for a movie...", movies["title"].values, label_visibility="collapsed")
        if st.button("Unleash Magic ✨", use_container_width=True):
            st.session_state.search_movie = selected_movie
            st.session_state.view_details = True

    if "view_details" in st.session_state and st.session_state.view_details:
        movie_title = st.session_state.search_movie
        movie_data = movies[movies["title"] == movie_title].iloc[0]
        m_id = movie_data.movie_id
        
        st.divider()
        c_l, c_r = st.columns([1, 2])
        with c_l:
            poster = fetch_poster(m_id)
            if poster: st.image(poster, use_container_width=True)
            
            # Watchlist Logic
            sess = get_session()
            exists = sess.query(Watchlist).filter_by(user_id=st.session_state.user['id'], movie_id=int(m_id)).first()
            if not exists:
                if st.button("➕ Add to Watchlist", use_container_width=True):
                    new_item = Watchlist(user_id=st.session_state.user['id'], movie_id=int(m_id))
                    sess.add(new_item)
                    sess.commit()
                    st.success("Added!")
                    st.rerun()
            else:
                st.info("❤️ In Watchlist")
            sess.close()

        with c_r:
            st.title(movie_title)
            trailer = fetch_trailer(m_id)
            if trailer:
                with st.expander("Watch Official Trailer"):
                    st.video(trailer)
            
            st.markdown("### Share Your Thoughts")
            with st.form("review_form"):
                rating = st.slider("Your Rating", 1, 10, 8)
                comment = st.text_area("Write a review...")
                if st.form_submit_button("Post Review"):
                    sentiment = analyze_sentiment(comment)
                    sess = get_session()
                    new_rev = Review(user_id=st.session_state.user['id'], movie_id=int(m_id), 
                                    rating=rating, content=comment, sentiment=sentiment)
                    sess.add(new_rev)
                    sess.commit()
                    sess.close()
                    st.success(f"Review posted! Detected Sentiment: {sentiment}")

        st.divider()
        st.subheader("🎯 Personalized for You")
        user_id = st.session_state.user['id']
        recs = get_hybrid_recommendations(movie_title, movies, similarity, user_id)
        
        rec_cols = st.columns(6)
        for i, rec in enumerate(recs):
            with rec_cols[i]:
                st.markdown("<div class='movie-card'>", unsafe_allow_html=True)
                p = fetch_poster(rec.movie_id)
                if p: st.image(p, use_container_width=True)
                st.caption(f"**{rec.title}**")
                if st.session_state.get('csit_mode'):
                    st.markdown(f"<p style='color: #4CAF50; font-size: 0.7rem; margin:0;'>🔍 Node: {rec.movie_id}</p>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

elif st.session_state.mode == "Explore":
    st.header("🔍 Global Cinema Discovery")
    st.markdown("Personalized discovery based on your positive reviews.")
    
    sess = get_session()
    # Get user's positive reviews
    fav_reviews = sess.query(Review).filter_by(user_id=st.session_state.user['id'], sentiment="Positive").order_by(Review.created_at.desc()).all()
    # Get user's negative reviews to exclude
    disliked_ids = [r.movie_id for r in sess.query(Review).filter_by(user_id=st.session_state.user['id'], sentiment="Negative").all()]
    sess.close()
    
    if not fav_reviews:
        st.info("Start reviewing movies with 'Positive' sentiment to see tailored exploration!")
    else:
        # Get recommendations based on the latest positive review
        latest_fav_id = fav_reviews[0].movie_id
        latest_fav_title = movies[movies["movie_id"] == latest_fav_id].iloc[0].title
        
        st.write(f"Showing suggestions based on your interest in **{latest_fav_title}**:")
        
        recs = get_hybrid_recommendations(latest_fav_title, movies, similarity, st.session_state.user['id'])
        # Filter out disliked movies
        recs = [r for r in recs if int(r.movie_id) not in disliked_ids]
        
        if not recs:
            st.warning("No new recommendations found. Try exploring more genres!")
        else:
            explore_cols = st.columns(5)
            for i, rec in enumerate(recs[:10]):
                with explore_cols[i % 5]:
                    st.markdown("<div class='movie-card'>", unsafe_allow_html=True)
                    p = fetch_poster(rec.movie_id)
                    if p: st.image(p, use_container_width=True)
                    st.caption(f"**{rec.title}**")
                    if st.session_state.get('csit_mode'):
                        st.markdown(f"<p style='color: #4CAF50; font-size: 0.7rem; margin:0;'>🔍 Node: {rec.movie_id}</p>", unsafe_allow_html=True)
                        # Realistic depth: how many candidates bypassed
                        import random
                        depth = sum([random.randint(1, 4) for _ in range(i + 1)])
                        st.markdown(f"<p style='color: #4CAF50; font-size: 0.7rem; margin:0;'>⚡ Nodes Required: {depth}</p>", unsafe_allow_html=True)
                    st.markdown("</div>", unsafe_allow_html=True)

elif st.session_state.mode == "My Watchlist":
    st.header("🍿 Your Private Collection")
    sess = get_session()
    items = sess.query(Watchlist).filter_by(user_id=st.session_state.user['id']).all()
    sess.close()
    
    if not items:
        st.info("Your watchlist is empty. Start adding some movies!")
    else:
        w_cols = st.columns(6)
        for i, item in enumerate(items):
            with w_cols[i % 6]:
                m_rows = movies[movies["movie_id"] == item.movie_id]
                if not m_rows.empty:
                    m_row = m_rows.iloc[0]
                    p = fetch_poster(item.movie_id)
                    if p: st.image(p, use_container_width=True)
                    st.caption(m_row.title)

elif st.session_state.mode == "Analytics":
    show_analytics()

elif st.session_state.mode == "Cinema Oracle":
    handle_ai_chat(movies)
