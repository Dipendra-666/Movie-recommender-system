# 🎬 MovieMagic Pro — Premium Recommender System

Welcome to **MovieMagic Pro**, a high-performance, full-stack movie recommendation platform with a dual-experience interface tailored for both cinephiles and platform administrators. Built with Streamlit, SQLAlchemy, and machine learning, this system offers intelligent discovery and a "God-Mode" administration suite.

---

## ✨ Features Overview

### 👤 Cinematic User Experience
*   **🎯 Hybrid Recommendation Engine**: A sophisticated blending of content-based TF-IDF with personalized user interest vectors for better results.
*   **🤖 Cinema Oracle AI**: A natural language assistant that finds movies based on your plot descriptions, even if you forgot the title.
*   **🔍 Global Discovery**: A personalized explore feed that evolves as you rate movies—the more you watch, the smarter it gets.
*   **❤️ Private Watchlist**: Save your cinematic journey with real-time sync across your account.
*   **🎭 Sentiment-Aware Reviews**: Automated sentiment analysis on user comments (Positive/Negative/Neutral) to build better feedback loops.

### 👑 Advanced Admin Console (The "Crazy Update")
*   **🏠 System Command Center**: Real-time platform health monitoring with live metrics, activity charts, and user growth trends.
*   **👥 User Management**: Full control over user accounts—Ban/Unban, Promote to Admin/Demote to User, or permanently Delete.
*   **📝 Global Review Moderation**: A central dashboard to monitor and moderate all reviews across the platform with sentiment-based filtering.
*   **📊 Platform Analytics God-Mode**: Deep intelligence into platform engagement, most active users, most watchlisted movies, and global rating spreads.
*   **📢 System Broadcasts**: Create system-wide announcements with title and content, visible as premium banners to every user on the platform.

---

## 🛠️ Tech Stack & Algorithms

*   **Frontend**: [Streamlit](https://streamlit.io/) with Custom Premium CSS (glassmorphism, shimmer alerts, dual-themed)
*   **Data Processing**: Pandas, NumPy
*   **ML & NLP**:
    *   **Scikit-Learn**: TF-IDF Vectorization & Cosine Similarity for recommendations.
    *   **TextBlob**: Sentiment analysis for movie reviews.
*   **Database**: SQLite with **SQLAlchemy ORM** for persistent state management.
*   **Storage**: **Git LFS** for large ML model files (~184MB similarity matrix).

---

## 📦 Installation & Quick Start

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/Dipendra-666/Movie-recommender-system.git
    cd Movie-recommender-system
    ```

2.  **Install Git LFS** (Critical for model files):
    ```bash
    git lfs install
    git lfs pull
    ```

3.  **Environment Setup**:
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    pip install -r requirements.txt
    ```

4.  **TMDB API Configuration**:
    Create a file at `.streamlit/secrets.toml` with your TMDB API Key:
    ```toml
    [tmdb]
    api_key = "YOUR_API_KEY_HERE"
    ```

5.  **Initialize Database**:
    ```bash
    python migrate_db.py
    ```

6.  **Run the Platform**:
    ```bash
    streamlit run app.py
    ```

---

## 🔐 Credentials & Security

*   **Super-Admin Access**:
    *   **Username**: `admin`
    *   **Password**: `admin123` (simple for demo purposes; seed updated during first run).
*   **User Registration**:
    *   Users can sign up using a valid `@gmail.com` address.
    *   Banned users are automatically blocked from logging in.

---

## 📂 Project Structure

*   `app.py`: Main entry point and routing.
*   `admin.py`: Comprehensive 5-feature admin panel.
*   `auth.py`: Secure login/signup and session management.
*   `recommender.py`: Core hybrid recommendation logic.
*   `ai_assistant.py`: TF-IDF powered natural language search.
*   `database.py`: SQLAlchemy models (User, Review, Watchlist, Announcement).
*   `model_files/`: Pickled similarity matrix and movie list (Git LFS tracked).
*   `Dataset/`: Raw CSV datasets for the recommendation engine.

---

Developed with ❤️ by [Dipendra](https://github.com/Dipendra-666)
