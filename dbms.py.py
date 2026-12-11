
import os
from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "template"),
    static_folder=os.path.join(BASE_DIR, "static")
)

app.secret_key = "microblog-local-secret-key"

# MySQL database configuration
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "root@123",
    "database": "MicrobloggingDB"
}


# Connect to MySQL
def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


# Home page: display users and posts
@app.route("/", methods=["GET", "POST"])
def home():
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # Create a new post
        if request.method == "POST":
            user_id = request.form.get("user_id", type=int)
            content = request.form.get("content", "").strip()

            if not user_id:
                flash("Please select a user.", "error")

            elif not content:
                flash("Post content cannot be empty.", "error")

            elif len(content) > 280:
                flash("Post must not exceed 280 characters.", "error")

            else:
                # Check whether the selected user exists
                cursor.execute(
                    "SELECT user_id FROM Users WHERE user_id = %s",
                    (user_id,)
                )

                if cursor.fetchone() is None:
                    flash("Selected user does not exist.", "error")
                else:
                    cursor.execute(
                        """
                        INSERT INTO Posts (user_id, content)
                        VALUES (%s, %s)
                        """,
                        (user_id, content)
                    )

                    connection.commit()
                    flash("Post published successfully!", "success")

            return redirect(url_for("home"))

        # Fetch posts and their authors
        cursor.execute("""
            SELECT
                p.post_id,
                p.content,
                p.created_at,
                u.user_id,
                u.username
            FROM Posts AS p
            JOIN Users AS u ON p.user_id = u.user_id
            ORDER BY p.created_at DESC, p.post_id DESC
        """)

        posts = cursor.fetchall()

        # Fetch users for the dropdown
        cursor.execute("""
            SELECT user_id, username
            FROM Users
            ORDER BY username
        """)

        users = cursor.fetchall()

        return render_template(
            "index.html",
            posts=posts,
            users=users
        )

    except Error as e:
        if connection and connection.is_connected():
            connection.rollback()

        print("MySQL Error:", e)
        return "Database connection or query failed. Check the VS Code terminal.", 500

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


# Run the Flask application
if __name__ == "__main__":
    app.run(debug=True)
