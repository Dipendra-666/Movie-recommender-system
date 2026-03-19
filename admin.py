import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from database import get_session, User, Review, Watchlist, Announcement
from datetime import datetime, timedelta
import os
import io


def show_admin_panel(mode, movies_df):
    """Route to the correct admin feature based on selected mode."""
    if mode == "Command Center":
        show_command_center()
    elif mode == "User Management":
        show_user_management()
    elif mode == "Review Moderation":
        show_review_moderation(movies_df)
    elif mode == "God-Mode Analytics":
        show_godmode_analytics(movies_df)
    elif mode == "Announcements":
        show_announcements()


def show_active_announcements():
    """Show active announcements as banners for ALL users (called from app.py)."""
    sess = get_session()
    active = sess.query(Announcement).filter_by(is_active=True).order_by(Announcement.created_at.desc()).all()
    sess.close()
    
    for ann in active:
        st.markdown(f"""
            <div style='
                background: linear-gradient(90deg, rgba(255, 140, 0, 0.15), rgba(255, 215, 0, 0.15), rgba(255, 140, 0, 0.15));
                border: 1px solid rgba(255, 215, 0, 0.3);
                border-radius: 12px;
                padding: 0.8rem 1.2rem;
                margin-bottom: 0.5rem;
                animation: shimmer 3s ease-in-out infinite;
            '>
                <span style='font-size: 0.9rem;'>📢</span>
                <strong style='color: #FFD700; font-size: 0.95rem;'> {ann.title}</strong>
                <p style='color: #ccc; font-size: 0.85rem; margin: 0.3rem 0 0 1.5rem;'>{ann.content}</p>
            </div>
        """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
# FEATURE 1: SYSTEM COMMAND CENTER
# ═══════════════════════════════════════════════════════════════
def show_command_center():
    st.markdown("""
        <h1 style='text-align: center; color: #FFD700;'>🏠 System Command Center</h1>
        <p style='text-align: center; color: #aaa;'>Real-time platform health & intelligence overview</p>
    """, unsafe_allow_html=True)
    st.markdown("---")

    sess = get_session()
    total_users = sess.query(User).filter(User.role != 'admin').count()
    total_reviews = sess.query(Review).count()
    total_watchlist = sess.query(Watchlist).count()
    total_announcements = sess.query(Announcement).filter_by(is_active=True).count()
    banned_users = sess.query(User).filter_by(is_banned=True).count()
    
    # Big glowing metric cards
    c1, c2, c3, c4, c5 = st.columns(5)
    
    card_style = """
        <div style='
            background: linear-gradient(135deg, {bg1}, {bg2});
            border-radius: 16px;
            padding: 1.2rem;
            text-align: center;
            border: 1px solid {border};
            box-shadow: 0 4px 20px {shadow};
        '>
            <p style='font-size: 2.5rem; margin: 0;'>{icon}</p>
            <h2 style='color: {color}; margin: 0.3rem 0; font-size: 2rem;'>{value}</h2>
            <p style='color: #aaa; font-size: 0.8rem; margin: 0;'>{label}</p>
        </div>
    """
    
    with c1:
        st.markdown(card_style.format(
            bg1="rgba(0, 200, 150, 0.1)", bg2="rgba(0, 200, 150, 0.05)",
            border="rgba(0, 200, 150, 0.3)", shadow="rgba(0, 200, 150, 0.1)",
            icon="👥", color="#00C896", value=total_users, label="Total Users"
        ), unsafe_allow_html=True)
    with c2:
        st.markdown(card_style.format(
            bg1="rgba(255, 75, 75, 0.1)", bg2="rgba(255, 75, 75, 0.05)",
            border="rgba(255, 75, 75, 0.3)", shadow="rgba(255, 75, 75, 0.1)",
            icon="📝", color="#FF4B4B", value=total_reviews, label="Total Reviews"
        ), unsafe_allow_html=True)
    with c3:
        st.markdown(card_style.format(
            bg1="rgba(100, 100, 255, 0.1)", bg2="rgba(100, 100, 255, 0.05)",
            border="rgba(100, 100, 255, 0.3)", shadow="rgba(100, 100, 255, 0.1)",
            icon="🍿", color="#6464FF", value=total_watchlist, label="Watchlisted"
        ), unsafe_allow_html=True)
    with c4:
        st.markdown(card_style.format(
            bg1="rgba(255, 215, 0, 0.1)", bg2="rgba(255, 215, 0, 0.05)",
            border="rgba(255, 215, 0, 0.3)", shadow="rgba(255, 215, 0, 0.1)",
            icon="📢", color="#FFD700", value=total_announcements, label="Active Alerts"
        ), unsafe_allow_html=True)
    with c5:
        st.markdown(card_style.format(
            bg1="rgba(255, 50, 50, 0.1)", bg2="rgba(255, 50, 50, 0.05)",
            border="rgba(255, 50, 50, 0.3)", shadow="rgba(255, 50, 50, 0.1)",
            icon="🚫", color="#FF3232", value=banned_users, label="Banned"
        ), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Activity chart — reviews per day over last 30 days
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.markdown("### 📈 Review Activity (Last 30 Days)")
        reviews = sess.query(Review).filter(
            Review.created_at >= datetime.utcnow() - timedelta(days=30)
        ).all()
        
        if reviews:
            df_rev = pd.DataFrame([{'date': r.created_at.date()} for r in reviews])
            daily = df_rev.groupby('date').size().reset_index(name='Reviews')
            fig = px.area(daily, x='date', y='Reviews', color_discrete_sequence=['#FF4B4B'])
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                font_color='#aaa', xaxis_title='', yaxis_title='Reviews',
                margin=dict(t=10, b=10, l=10, r=10)
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No review activity in the last 30 days.")
    
    with col_b:
        st.markdown("### 👥 User Growth Over Time")
        users = sess.query(User).filter(User.role != 'admin').order_by(User.created_at).all()
        if users:
            df_users = pd.DataFrame([{'date': u.created_at.date() if u.created_at else datetime.utcnow().date()} for u in users])
            daily_users = df_users.groupby('date').size().cumsum().reset_index(name='Total Users')
            daily_users.columns = ['date', 'Total Users']
            fig2 = px.line(daily_users, x='date', y='Total Users', color_discrete_sequence=['#00C896'],
                          markers=True)
            fig2.update_layout(
                plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                font_color='#aaa', xaxis_title='', yaxis_title='Users',
                margin=dict(t=10, b=10, l=10, r=10)
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No user data available yet.")
    
    # System info
    st.markdown("---")
    st.markdown("### ⚙️ System Information")
    sc1, sc2, sc3 = st.columns(3)
    
    db_size = os.path.getsize('movie_recommender.db') if os.path.exists('movie_recommender.db') else 0
    with sc1:
        st.metric("Database Size", f"{db_size / 1024:.1f} KB")
    with sc2:
        st.metric("System Status", "🟢 Online")
    with sc3:
        st.metric("Engine Version", "v2.0-admin")
    
    sess.close()


# ═══════════════════════════════════════════════════════════════
# FEATURE 2: USER MANAGEMENT CONSOLE
# ═══════════════════════════════════════════════════════════════
def show_user_management():
    st.markdown("""
        <h1 style='text-align: center; color: #FFD700;'>👥 User Management Console</h1>
        <p style='text-align: center; color: #aaa;'>Full control over all registered platform users</p>
    """, unsafe_allow_html=True)
    st.markdown("---")

    sess = get_session()
    users = sess.query(User).all()
    
    # Build user data table
    user_data = []
    for u in users:
        review_count = sess.query(Review).filter_by(user_id=u.id).count()
        watchlist_count = sess.query(Watchlist).filter_by(user_id=u.id).count()
        
        if u.role == 'admin':
            status = "👑 Admin"
        elif u.is_banned:
            status = "🚫 Banned"
        else:
            status = "✅ Active"
        
        user_data.append({
            'ID': u.id,
            'Username': u.username,
            'Email': u.email or 'N/A',
            'Role': u.role or 'user',
            'Status': status,
            'Reviews': review_count,
            'Watchlist': watchlist_count,
            'Joined': u.created_at.strftime('%Y-%m-%d') if u.created_at else 'N/A'
        })
    
    sess.close()
    
    df = pd.DataFrame(user_data)
    
    # Search filter
    search = st.text_input("🔍 Search users by username or email...", key="user_search")
    if search:
        df = df[df['Username'].str.contains(search, case=False) | df['Email'].str.contains(search, case=False)]
    
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    st.markdown("### ⚡ User Actions")
    
    # Get non-admin users for actions
    sess = get_session()
    non_admin_users = sess.query(User).filter(User.username != 'admin').all()
    sess.close()
    
    if not non_admin_users:
        st.info("No non-admin users registered yet.")
        return
    
    user_options = {f"{u.username} (ID: {u.id})": u.id for u in non_admin_users}
    selected_user_label = st.selectbox("Select User", list(user_options.keys()), key="action_user")
    selected_user_id = user_options[selected_user_label]
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("🚫 Ban / Unban", use_container_width=True, key="ban_btn"):
            sess = get_session()
            user = sess.query(User).filter_by(id=selected_user_id).first()
            if user:
                user.is_banned = not user.is_banned
                action = "banned" if user.is_banned else "unbanned"
                sess.commit()
                st.success(f"User '{user.username}' has been {action}!")
            sess.close()
            st.rerun()
    
    with col2:
        if st.button("👑 Promote to Admin", use_container_width=True, key="promote_btn"):
            sess = get_session()
            user = sess.query(User).filter_by(id=selected_user_id).first()
            if user:
                user.role = 'admin'
                sess.commit()
                st.success(f"User '{user.username}' promoted to Admin!")
            sess.close()
            st.rerun()
    
    with col3:
        if st.button("👤 Demote to User", use_container_width=True, key="demote_btn"):
            sess = get_session()
            user = sess.query(User).filter_by(id=selected_user_id).first()
            if user:
                user.role = 'user'
                sess.commit()
                st.success(f"User '{user.username}' demoted to regular user.")
            sess.close()
            st.rerun()
    
    with col4:
        if st.button("🗑️ Delete Account", use_container_width=True, type="primary", key="delete_btn"):
            st.session_state.confirm_delete = selected_user_id
    
    # Confirm deletion
    if 'confirm_delete' in st.session_state and st.session_state.confirm_delete:
        st.warning("⚠️ This will permanently delete the user and ALL their data (reviews, watchlist). This cannot be undone!")
        c1, c2 = st.columns(2)
        with c1:
            if st.button("✅ Yes, Delete Permanently", use_container_width=True, key="confirm_yes"):
                sess = get_session()
                uid = st.session_state.confirm_delete
                sess.query(Review).filter_by(user_id=uid).delete()
                sess.query(Watchlist).filter_by(user_id=uid).delete()
                sess.query(User).filter_by(id=uid).delete()
                sess.commit()
                sess.close()
                st.session_state.confirm_delete = None
                st.success("User and all associated data deleted!")
                st.rerun()
        with c2:
            if st.button("❌ Cancel", use_container_width=True, key="confirm_no"):
                st.session_state.confirm_delete = None
                st.rerun()


# ═══════════════════════════════════════════════════════════════
# FEATURE 3: GLOBAL REVIEW MODERATION
# ═══════════════════════════════════════════════════════════════
def show_review_moderation(movies_df):
    st.markdown("""
        <h1 style='text-align: center; color: #FFD700;'>📝 Global Review Moderation</h1>
        <p style='text-align: center; color: #aaa;'>Monitor, filter, and moderate all user reviews across the platform</p>
    """, unsafe_allow_html=True)
    st.markdown("---")

    sess = get_session()
    reviews = sess.query(Review).order_by(Review.created_at.desc()).all()
    
    if not reviews:
        st.info("No reviews on the platform yet.")
        sess.close()
        return
    
    # Build review data
    review_data = []
    for r in reviews:
        user = sess.query(User).filter_by(id=r.user_id).first()
        movie_rows = movies_df[movies_df['movie_id'] == r.movie_id]
        movie_title = movie_rows.iloc[0].title if not movie_rows.empty else f"Unknown ({r.movie_id})"
        
        review_data.append({
            'Review ID': r.id,
            'User': user.username if user else 'Deleted User',
            'Movie': movie_title,
            'Rating': f"⭐ {r.rating}/10",
            'Comment': r.content[:80] + '...' if r.content and len(r.content) > 80 else (r.content or 'No comment'),
            'Sentiment': r.sentiment,
            'Date': r.created_at.strftime('%Y-%m-%d %H:%M') if r.created_at else 'N/A'
        })
    
    sess.close()
    
    df = pd.DataFrame(review_data)
    
    # Sentiment overview
    st.markdown("### 🎭 Platform Sentiment Overview")
    sent_counts = df['Sentiment'].value_counts()
    sc1, sc2, sc3 = st.columns(3)
    with sc1:
        pos = sent_counts.get('Positive', 0)
        st.metric("😊 Positive", pos)
    with sc2:
        neu = sent_counts.get('Neutral', 0)
        st.metric("😐 Neutral", neu)
    with sc3:
        neg = sent_counts.get('Negative', 0)
        st.metric("😠 Negative", neg)
    
    st.markdown("---")
    
    # Filters
    st.markdown("### 🔍 Filter Reviews")
    fc1, fc2 = st.columns(2)
    with fc1:
        sentiment_filter = st.selectbox("Filter by Sentiment", ["All", "Positive", "Neutral", "Negative"], key="sent_filter")
    with fc2:
        user_filter = st.text_input("Filter by Username", key="user_filter_rev")
    
    filtered_df = df.copy()
    if sentiment_filter != "All":
        filtered_df = filtered_df[filtered_df['Sentiment'] == sentiment_filter]
    if user_filter:
        filtered_df = filtered_df[filtered_df['User'].str.contains(user_filter, case=False)]
    
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)
    
    # Export to CSV
    csv = filtered_df.to_csv(index=False)
    st.download_button("📥 Export Reviews to CSV", csv, "reviews_export.csv", "text/csv", use_container_width=True)
    
    # Delete review
    st.markdown("---")
    st.markdown("### 🗑️ Delete a Review")
    review_ids = [r['Review ID'] for r in review_data]
    if review_ids:
        del_id = st.selectbox("Select Review ID to delete", review_ids, key="del_review_id")
        if st.button("🗑️ Delete this Review", use_container_width=True, key="del_review_btn"):
            sess = get_session()
            sess.query(Review).filter_by(id=del_id).delete()
            sess.commit()
            sess.close()
            st.success(f"Review #{del_id} deleted!")
            st.rerun()


# ═══════════════════════════════════════════════════════════════
# FEATURE 4: PLATFORM ANALYTICS GOD-MODE
# ═══════════════════════════════════════════════════════════════
def show_godmode_analytics(movies_df):
    st.markdown("""
        <h1 style='text-align: center; color: #FFD700;'>📊 Platform Analytics God-Mode</h1>
        <p style='text-align: center; color: #aaa;'>Cross-user intelligence only accessible to administrators</p>
    """, unsafe_allow_html=True)
    st.markdown("---")
    
    sess = get_session()
    reviews = sess.query(Review).all()
    watchlists = sess.query(Watchlist).all()
    users = sess.query(User).filter(User.role != 'admin').all()
    
    if not reviews and not watchlists:
        st.info("Not enough data for analytics yet. Users need to start reviewing and adding to their watchlists.")
        sess.close()
        return
    
    # Platform engagement score
    total_actions = len(reviews) + len(watchlists)
    engagement = min(100, int((total_actions / max(len(users), 1)) * 10))
    st.markdown(f"""
        <div style='text-align: center; padding: 1rem; background: linear-gradient(135deg, rgba(255, 75, 75, 0.1), rgba(255, 215, 0, 0.1)); border-radius: 16px; border: 1px solid rgba(255, 215, 0, 0.3); margin-bottom: 1rem;'>
            <p style='color: #aaa; margin: 0; font-size: 0.9rem;'>Platform Engagement Score</p>
            <h1 style='color: #FFD700; margin: 0; font-size: 3rem;'>{engagement}%</h1>
            <p style='color: #888; margin: 0; font-size: 0.8rem;'>{total_actions} total actions from {len(users)} users</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    # Most Active Users
    with col1:
        st.markdown("### 🏆 Most Active Users")
        if reviews:
            df_rev = pd.DataFrame([{'user_id': r.user_id} for r in reviews])
            user_activity = df_rev.groupby('user_id').size().reset_index(name='Reviews')
            # Map user IDs to names
            user_map = {u.id: u.username for u in sess.query(User).all()}
            user_activity['Username'] = user_activity['user_id'].map(user_map)
            user_activity = user_activity.sort_values('Reviews', ascending=True).tail(10)
            
            fig = px.bar(user_activity, x='Reviews', y='Username', orientation='h',
                        color_discrete_sequence=['#FF4B4B'])
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                font_color='#aaa', margin=dict(t=10, b=10, l=10, r=10),
                yaxis_title='', xaxis_title='Reviews'
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No review data yet.")
    
    # Most Watchlisted Movies
    with col2:
        st.markdown("### 🔥 Most Watchlisted Movies")
        if watchlists:
            df_wl = pd.DataFrame([{'movie_id': w.movie_id} for w in watchlists])
            top_wl = df_wl.groupby('movie_id').size().reset_index(name='Saves')
            top_wl = top_wl.sort_values('Saves', ascending=True).tail(10)
            # Map movie IDs to titles
            top_wl['Movie'] = top_wl['movie_id'].apply(
                lambda mid: movies_df[movies_df['movie_id'] == mid].iloc[0].title 
                if not movies_df[movies_df['movie_id'] == mid].empty else f"ID: {mid}"
            )
            
            fig2 = px.bar(top_wl, x='Saves', y='Movie', orientation='h',
                         color_discrete_sequence=['#6464FF'])
            fig2.update_layout(
                plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                font_color='#aaa', margin=dict(t=10, b=10, l=10, r=10),
                yaxis_title='', xaxis_title='Times Saved'
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No watchlist data yet.")
    
    st.markdown("---")
    
    col3, col4 = st.columns(2)
    
    # Most Reviewed Movies
    with col3:
        st.markdown("### 📝 Most Reviewed Movies")
        if reviews:
            df_mr = pd.DataFrame([{'movie_id': r.movie_id, 'rating': r.rating} for r in reviews])
            top_mr = df_mr.groupby('movie_id').agg(
                Reviews=('movie_id', 'count'),
                AvgRating=('rating', 'mean')
            ).reset_index()
            top_mr = top_mr.sort_values('Reviews', ascending=True).tail(10)
            top_mr['Movie'] = top_mr['movie_id'].apply(
                lambda mid: movies_df[movies_df['movie_id'] == mid].iloc[0].title 
                if not movies_df[movies_df['movie_id'] == mid].empty else f"ID: {mid}"
            )
            
            fig3 = px.bar(top_mr, x='Reviews', y='Movie', orientation='h',
                         color='AvgRating', color_continuous_scale='RdYlGn',
                         hover_data=['AvgRating'])
            fig3.update_layout(
                plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                font_color='#aaa', margin=dict(t=10, b=10, l=10, r=10),
                yaxis_title='', xaxis_title='Reviews', coloraxis_colorbar_title='Avg Rating'
            )
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.info("No review data yet.")
    
    # Sentiment Trends Over Time
    with col4:
        st.markdown("### 📉 Sentiment Trends Over Time")
        if reviews:
            df_sent = pd.DataFrame([{
                'date': r.created_at.date() if r.created_at else datetime.utcnow().date(),
                'sentiment': r.sentiment
            } for r in reviews])
            
            sent_time = df_sent.groupby(['date', 'sentiment']).size().reset_index(name='Count')
            
            fig4 = px.area(sent_time, x='date', y='Count', color='sentiment',
                          color_discrete_map={'Positive': '#00CC96', 'Negative': '#EF553B', 'Neutral': '#636EFA'})
            fig4.update_layout(
                plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                font_color='#aaa', margin=dict(t=10, b=10, l=10, r=10),
                xaxis_title='', yaxis_title='Reviews', legend_title='Sentiment'
            )
            st.plotly_chart(fig4, use_container_width=True)
        else:
            st.info("No review data yet.")
    
    # Rating Distribution
    st.markdown("---")
    st.markdown("### ⭐ Global Rating Distribution")
    if reviews:
        df_ratings = pd.DataFrame([{'rating': r.rating} for r in reviews])
        fig5 = px.histogram(df_ratings, x='rating', nbins=10,
                           color_discrete_sequence=['#FF8008'],
                           labels={'rating': 'Rating', 'count': 'Frequency'})
        fig5.update_layout(
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
            font_color='#aaa', bargap=0.1, yaxis_title='Frequency',
            margin=dict(t=10, b=10, l=10, r=10)
        )
        st.plotly_chart(fig5, use_container_width=True)
    
    sess.close()


# ═══════════════════════════════════════════════════════════════
# FEATURE 5: SYSTEM ANNOUNCEMENT BROADCAST
# ═══════════════════════════════════════════════════════════════
def show_announcements():
    st.markdown("""
        <h1 style='text-align: center; color: #FFD700;'>📢 System Announcement Broadcast</h1>
        <p style='text-align: center; color: #aaa;'>Create announcements visible to every user on the platform</p>
    """, unsafe_allow_html=True)
    st.markdown("---")

    # Create new announcement
    st.markdown("### ✍️ Create New Announcement")
    with st.form("announcement_form", clear_on_submit=True):
        ann_title = st.text_input("Announcement Title", placeholder="e.g., System Maintenance Tonight")
        ann_content = st.text_area("Announcement Content", placeholder="Describe the announcement...")
        submitted = st.form_submit_button("🚀 Broadcast Announcement", use_container_width=True)
        
        if submitted:
            if ann_title and ann_content:
                sess = get_session()
                new_ann = Announcement(
                    title=ann_title,
                    content=ann_content,
                    created_by=st.session_state.user['id'],
                    is_active=True
                )
                sess.add(new_ann)
                sess.commit()
                sess.close()
                st.success("📢 Announcement broadcasted to all users!")
                st.rerun()
            else:
                st.warning("Please fill in both the title and content.")
    
    st.markdown("---")
    
    # Manage existing announcements
    st.markdown("### 📋 Announcement History")
    sess = get_session()
    announcements = sess.query(Announcement).order_by(Announcement.created_at.desc()).all()
    sess.close()
    
    if not announcements:
        st.info("No announcements created yet. Create your first one above!")
        return
    
    for ann in announcements:
        status_color = "#00CC96" if ann.is_active else "#888"
        status_text = "🟢 LIVE" if ann.is_active else "⚫ Inactive"
        
        st.markdown(f"""
            <div style='
                background: rgba(255, 255, 255, 0.03);
                border-radius: 12px;
                padding: 1rem;
                margin-bottom: 0.5rem;
                border-left: 4px solid {status_color};
            '>
                <div style='display: flex; justify-content: space-between; align-items: center;'>
                    <div>
                        <strong style='color: #FFD700; font-size: 1.05rem;'>{ann.title}</strong>
                        <span style='color: {status_color}; font-size: 0.75rem; margin-left: 0.5rem;'>{status_text}</span>
                    </div>
                    <span style='color: #666; font-size: 0.75rem;'>{ann.created_at.strftime('%Y-%m-%d %H:%M') if ann.created_at else 'N/A'}</span>
                </div>
                <p style='color: #bbb; font-size: 0.9rem; margin: 0.4rem 0 0 0;'>{ann.content}</p>
            </div>
        """, unsafe_allow_html=True)
        
        ac1, ac2 = st.columns(2)
        with ac1:
            toggle_label = "⏸️ Deactivate" if ann.is_active else "▶️ Activate"
            if st.button(toggle_label, key=f"toggle_ann_{ann.id}", use_container_width=True):
                sess = get_session()
                a = sess.query(Announcement).filter_by(id=ann.id).first()
                if a:
                    a.is_active = not a.is_active
                    sess.commit()
                sess.close()
                st.rerun()
        with ac2:
            if st.button("🗑️ Delete", key=f"delete_ann_{ann.id}", use_container_width=True):
                sess = get_session()
                sess.query(Announcement).filter_by(id=ann.id).delete()
                sess.commit()
                sess.close()
                st.rerun()
