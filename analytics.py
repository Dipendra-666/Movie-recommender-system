import streamlit as st
import plotly.express as px
import pandas as pd
from database import get_session, Review

def show_analytics():
    # Set the dashboard header with a sub-caption
    st.markdown("<h1 style='color: #FF4B4B;'>📊 Premium Analytics Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #888;'>Understand your movie tastes through data-driven insights.</p>", unsafe_allow_html=True)
    st.write("---")
    
    session = get_session()
    reviews = session.query(Review).all()
    session.close()
    
    if not reviews:
        st.info("No reviews available for analytics yet. Start rating movies to see the magic here!")
        return

    df = pd.DataFrame([{
        'rating': r.rating,
        'sentiment': r.sentiment,
        'date': r.created_at
    } for r in reviews])

    # 1. Top-level Metrics
    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric("Total Reviews", len(df), delta=f"+{len(df[df['date'] > (pd.Timestamp.now() - pd.Timedelta(days=7))])} this week")
    with m2:
        avg_rating = df['rating'].mean()
        st.metric("Avg Rating Given", f"{avg_rating:.1f}/10")
    with m3:
        pos_perc = (len(df[df['sentiment'] == 'Positive']) / len(df)) * 100
        st.metric("Positive Sentiment", f"{pos_perc:.0f}%", help="Percentage of reviews that are positive.")

    st.write("---")

    # 2. Key Visualizations
    col1, col2 = st.columns([4, 6])

    with col1:
        st.markdown("### 🎭 Sentiment Mix")
        fig_sent = px.pie(df, names='sentiment', color='sentiment',
                         hole=0.4,
                         color_discrete_map={'Positive':'#00CC96', 'Negative':'#EF553B', 'Neutral':'#636EFA'})
        fig_sent.update_layout(margin=dict(t=0, b=0, l=0, r=0), showlegend=True)
        st.plotly_chart(fig_sent, use_container_width=True)

    with col2:
        st.markdown("### 📈 Engagement Over Time")
        df['date_only'] = df['date'].dt.date
        time_df = df.groupby('date_only').size().reset_index(name='Review Count')
        fig_time = px.area(time_df, x='date_only', y='Review Count', 
                          color_discrete_sequence=['#FF4B4B'])
        fig_time.update_layout(xaxis_title="", yaxis_title="Reviews", margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_time, use_container_width=True)

    st.write("---")
    
    # 3. Rating Distribution
    st.markdown("### ⭐ Rating Distribution")
    fig_rating = px.histogram(df, x="rating", nbins=10, 
                             color_discrete_sequence=['#FF8008'],
                             labels={'rating': 'User Rating', 'count': 'Number of Movies'})
    fig_rating.update_layout(bargap=0.1, yaxis_title="Frequency")
    st.plotly_chart(fig_rating, use_container_width=True)
