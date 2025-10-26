from flask import Flask, render_template, request
import psycopg2
import os
 
app = Flask(__name__)
 
# Function to connect to the PostgreSQL database
def get_db_connection():
    try:
        conn = psycopg2.connect(
            host=os.getenv("POSTGRES_HOST"),
            database=os.getenv("POSTGRES_DB"),
            user=os.getenv("POSTGRES_USER"),
            password=os.getenv("POSTGRES_PASSWORD")
        )
        print("✅ Database connection successful!")
        return conn
    except Exception as e:
        print("❌ Database connection failed:", e)
        return None
 
@app.route('/')
def feedback_form():
    return render_template('feedback.html')
 
@app.route('/submit_feedback', methods=['POST'])
def submit_feedback():
    name = request.form['name']
    department = request.form['department']
    email = request.form['email']
    rating = int(request.form['rating'])
    message = request.form['message']
 
    conn = get_db_connection()
    if not conn:
        return "Database connection error!", 500
 
    try:
        cur = conn.cursor()
        # Insert new feedback
        cur.execute(
            """
            INSERT INTO employees (name, department, email, rating, feedback)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (name, department, email, rating, message)
        )
        conn.commit()
 
        # Fetch all entries
        cur.execute("SELECT name, department, email, rating, feedback FROM employees ORDER BY id DESC")
        all_feedback = cur.fetchall()
 
        # Charts data
        cur.execute("SELECT rating, COUNT(*) FROM employees GROUP BY rating ORDER BY rating ASC")
        rating_stats = cur.fetchall()
 
        cur.execute("SELECT department, COUNT(*) FROM employees GROUP BY department")
        dept_stats = cur.fetchall()
 
        cur.close()
    finally:
        conn.close()
 
    return render_template(
        'thankyou.html',
        feedbacks=all_feedback,
        rating_stats=rating_stats,
        dept_stats=dept_stats
    )
 
@app.route('/thankyou')
def thank_you():
    conn = get_db_connection()
    all_feedback = []
    rating_stats = []
    dept_stats = []
    if conn:
        try:
            cur = conn.cursor()
            cur.execute("SELECT name, department, email, rating, feedback FROM employees ORDER BY id DESC")
            all_feedback = cur.fetchall()
 
            cur.execute("SELECT rating, COUNT(*) FROM employees GROUP BY rating ORDER BY rating ASC")
            rating_stats = cur.fetchall()
 
            cur.execute("SELECT department, COUNT(*) FROM employees GROUP BY department")
            dept_stats = cur.fetchall()
            cur.close()
        finally:
            conn.close()
    return render_template(
        'thankyou.html',
        feedbacks=all_feedback,
        rating_stats=rating_stats,
        dept_stats=dept_stats
    )
 
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
