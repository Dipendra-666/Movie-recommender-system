import streamlit as st
import bcrypt
import re
from database import get_session, User

def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def check_password(password, hashed):
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def seed_admin():
    """Create the default admin account if it doesn't exist."""
    session = get_session()
    admin = session.query(User).filter_by(username='admin').first()
    if not admin:
        hashed_pw = hash_password('admin123')
        admin = User(username='admin', password=hashed_pw, email='admin@moviemagic.pro', role='admin')
        session.add(admin)
        session.commit()
    else:
        # Ensure existing admin user has admin role
        if admin.role != 'admin':
            admin.role = 'admin'
            session.commit()
    session.close()

def login_user(username, password):
    session = get_session()
    user = session.query(User).filter_by(username=username).first()
    session.close()
    if user and check_password(password, user.password):
        return user
    return None

def is_valid_gmail(email):
    """Enforce real gmail.com address only (6-30 characters)."""
    # Gmail usernames must be 6-30 characters long.
    pattern = r'^[a-z0-9](\.?[a-z0-9]){5,29}@gmail\.com$'
    return re.match(pattern, email, re.I) is not None

def register_user(username, password, email):
    if not is_valid_gmail(email):
        return False, "Only real Gmail accounts (@gmail.com) are restricted for entry."
        
    session = get_session()
    if session.query(User).filter_by(username=username).first():
        session.close()
        return False, "Username already exists"
    
    hashed_pw = hash_password(password)
    new_user = User(username=username, password=hashed_pw, email=email, role='user')
    try:
        session.add(new_user)
        session.commit()
        return True, "Registration successful"
    except Exception as e:
        session.rollback()
        return False, str(e)
    finally:
        session.close()

def show_login_page():
    """Renders a dedicated, full-page login/signup screen."""
    st.markdown("<br><br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 2, 1])
    
    with c2:
        st.markdown("""
            <div style='text-align: center; padding: 2rem; background: rgba(255, 255, 255, 0.05); border-radius: 20px; border: 1px solid rgba(255, 255, 255, 0.1);'>
                <h1 style='color: #FF4B4B; margin-bottom: 0.5rem;'>🎬 MovieMagic Pro</h1>
                <p style='color: #888;'>Sign in to unlock personalized movie magic</p>
            </div>
        """, unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["Login", "Create Account"])
        
        with tab1:
            u = st.text_input("Username", key="login_u")
            p = st.text_input("Password", type="password", key="login_p")
            if st.button("Sign In", use_container_width=True):
                user = login_user(u, p)
                if user:
                    # Check if user is banned
                    if user.is_banned:
                        st.error("🚫 Account Suspended — Contact admin for assistance.")
                        return
                    st.session_state.user = {
                        "id": user.id, 
                        "username": user.username,
                        "role": user.role or "user"
                    }
                    if user.role == 'admin':
                        st.success("🔐 Welcome back, Commander!")
                    else:
                        st.success("Welcome back!")
                    st.rerun()
                else:
                    st.error("Invalid username or password")
        
        with tab2:
            nu = st.text_input("Choose Username", key="reg_u")
            ne = st.text_input("Email Address (@gmail.com)", key="reg_e")
            np = st.text_input("Choose Password", type="password", key="reg_p")
            if st.button("Register & Get Started", use_container_width=True):
                if nu and np and ne:
                    succ, msg = register_user(nu, np, ne)
                    if succ:
                        st.success(msg + ". You can now login!")
                    else:
                        st.error(msg)
                else:
                    st.warning("Please fill in all fields")

def render_sidebar():
    """Renders the sidebar with enhanced AI insights and logout at the bottom."""
    from database import get_session, Review, Watchlist
    import pandas as pd
    
    is_admin = st.session_state.user.get('role') == 'admin'
    
    with st.sidebar:
        if is_admin:
            st.markdown("""
                <div style='text-align: center; padding: 0.5rem; background: linear-gradient(135deg, rgba(255, 215, 0, 0.2), rgba(255, 140, 0, 0.2)); border-radius: 12px; border: 1px solid rgba(255, 215, 0, 0.4); margin-bottom: 0.5rem;'>
                    <span style='font-size: 1.5rem;'>👑</span>
                    <h3 style='color: #FFD700 !important; margin: 0; font-size: 1.1rem;'>ADMIN</h3>
                    <p style='color: #FFD700; font-size: 0.75rem; margin: 0;'>{}</p>
                </div>
            """.format(st.session_state.user['username']), unsafe_allow_html=True)
            st.markdown("<p style='color: #FFD700; font-size: 0.8rem; text-align: center;'>🔐 Full System Access Granted</p>", unsafe_allow_html=True)
        else:
            st.markdown(f"### 👤 {st.session_state.user['username']}")
            st.markdown("<p style='color: #888; font-size: 0.8rem;'>System Access: Authorized</p>", unsafe_allow_html=True)
        
        st.markdown("---")
        
        # --- Advanced "AI Engine Insights" ---
        st.markdown("#### 🧠 Engine Intelligence")
        
        sess = get_session()
        total_reviews = sess.query(Review).count()
        user_reviews = sess.query(Review).filter_by(user_id=st.session_state.user['id']).count()
        watchlist_count = sess.query(Watchlist).filter_by(user_id=st.session_state.user['id']).count()
        sess.close()
        
        # Technical Metric 1: Personal Interest Coverage
        coverage = min(100, (user_reviews * 15) + (watchlist_count * 5))
        st.write(f"**Personal Interest Mapping**")
        st.progress(coverage / 100)
        st.caption(f"Engine has mapped {coverage}% of your cinematic DNA.")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Technical Metric 2: Recommendation Nodes
        st.write("**Active Neural Nodes**")
        st.info(f"Nodes: {total_reviews * 128 if total_reviews > 0 else 1024} active")
        st.caption("Cross-referencing similarity vectors in real-time.")
        
        # Sidebar Technical Toggle
        st.markdown("---")
        st.session_state.csit_mode = st.toggle("🔍 Advanced Debug Mode", 
                                             value=st.session_state.get('csit_mode', False),
                                             help="Unlocks technical similarity data on recommendation cards.")
        
        # Spacer to push logout to bottom
        st.markdown("<div style='height: 15vh;'></div>", unsafe_allow_html=True)
            
        if st.button("🚪 Logout", key="logout_btn", use_container_width=True):
            st.session_state.user = None
            st.rerun()
