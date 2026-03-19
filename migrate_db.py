"""One-time migration script to add admin columns to existing database."""
import sqlite3

conn = sqlite3.connect('movie_recommender.db')
c = conn.cursor()

# Check existing columns in users table
c.execute('PRAGMA table_info(users)')
columns = [col[1] for col in c.fetchall()]
print('Current users columns:', columns)

# Add role column if missing
if 'role' not in columns:
    c.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'user'")
    print('Added role column')
else:
    print('role column already exists')

# Add is_banned column if missing
if 'is_banned' not in columns:
    c.execute('ALTER TABLE users ADD COLUMN is_banned INTEGER DEFAULT 0')
    print('Added is_banned column')
else:
    print('is_banned column already exists')

# Create announcements table if it doesn't exist
c.execute("""CREATE TABLE IF NOT EXISTS announcements (
    id INTEGER PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    created_by INTEGER REFERENCES users(id),
    is_active BOOLEAN DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)""")
print('Ensured announcements table exists')

conn.commit()
conn.close()
print('Migration complete!')
