from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)
DB_NAME = "student_db.sqlite"

# --------------------------
# Database Connection
# --------------------------
def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn

# --------------------------
# Routes
# --------------------------
@app.route('/')
def index():
    search_name = request.args.get('search_name')
    conn = get_db_connection()

    # Filter students if search_name provided
    if search_name:
        students = conn.execute(
            "SELECT * FROM students WHERE name LIKE ?",
            ('%' + search_name + '%',)
        ).fetchall()
    else:
        students = conn.execute("SELECT * FROM students").fetchall()

    # Get count of students per course
    course_counts = conn.execute(
        "SELECT course, COUNT(*) as total FROM students GROUP BY course"
    ).fetchall()

    conn.close()
    return render_template('index.html', students=students, course_counts=course_counts)

@app.route('/add', methods=['POST'])
def add_student():
    name = request.form['name']
    age = request.form['age']
    course = request.form['course']

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO students (name, age, course) VALUES (?, ?, ?)",
        (name, age, course)
    )
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    conn = get_db_connection()
    student = conn.execute("SELECT * FROM students WHERE id=?", (id,)).fetchone()
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        course = request.form['course']
        conn.execute(
            "UPDATE students SET name=?, age=?, course=? WHERE id=?",
            (name, age, course, id)
        )
        conn.commit()
        conn.close()
        return redirect('/')
    conn.close()
    return render_template('edit.html', student=student)

@app.route('/delete/<int:id>')
def delete_student(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM students WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/')

# --------------------------
# Run App
# --------------------------
if __name__ == '__main__':
    app.run(debug=True)
