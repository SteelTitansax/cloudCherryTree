from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'super secret key'

# Ruta a tu base de datos SQLite
DB_PATH = os.getenv('DB_PATH', 'database.db')

# Función para crear la conexión a SQLite
def create_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Para obtener diccionarios en vez de tuplas
    return conn

@app.route('/')
def index():
    cnxn = create_connection()
    cur = cnxn.cursor()

    try:
        cur.execute('SELECT * FROM posts')
        data = cur.fetchall()

        cur.execute('SELECT DISTINCT technology FROM posts')
        uniquedata = cur.fetchall()

    except sqlite3.Error as e:
        flash(f"Database error: {e}", 'error')
        return render_template('index.html', posts=[], categories=[])

    finally:
        cur.close()
        cnxn.close()

    return render_template('index.html', posts=data, categories=uniquedata)


@app.route('/filter', methods=['GET'])
def filter_posts():
    technology = request.args.get('technology', '')
    post_keyword = request.args.get('post', '')

    cnxn = create_connection()
    cur = cnxn.cursor()

    try:
        query = 'SELECT * FROM posts WHERE 1=1'
        params = []

        if technology:
            query += ' AND technology = ?'
            params.append(technology)

        if post_keyword:
            query += ' AND post LIKE ?'
            params.append(f'%{post_keyword}%')

        cur.execute(query, params)
        data = cur.fetchall()

        cur.execute('SELECT DISTINCT technology FROM posts')
        uniquedata = cur.fetchall()

    except sqlite3.Error as e:
        flash(f"Database error: {e}", 'error')
        return render_template('index.html', posts=[], categories=[])

    finally:
        cur.close()
        cnxn.close()

    return render_template('index.html', posts=data, categories=uniquedata)


@app.route('/filter/<technology>')
def filter_technology(technology):
    cnxn = create_connection()
    cur = cnxn.cursor()

    try:
        cur.execute('SELECT * FROM posts WHERE technology = ?', (technology,))
        data = cur.fetchall()

        cur.execute('SELECT DISTINCT technology FROM posts')
        uniquedata = cur.fetchall()

    except sqlite3.Error as e:
        flash(f"Database error: {e}", 'error')
        return render_template('index.html', posts=[], categories=[])

    finally:
        cur.close()
        cnxn.close()

    return render_template('index.html', posts=data, categories=uniquedata)


@app.route('/add/<id>')
def create_post_form(id):
    cnxn = create_connection()
    cur = cnxn.cursor()

    try:
        cur.execute('SELECT * FROM posts WHERE id = ?', (id,))
        data = cur.fetchall()
        return render_template('add-post.html', post=data[0] if data else None)
    except sqlite3.Error as e:
        flash(f"Database error: {e}", 'error')
        return redirect(url_for('index'))
    finally:
        cur.close()
        cnxn.close()


@app.route('/add_post', methods=['POST'])
def add_post():
    if request.method == 'POST':
        technology = request.form['technology']
        post = request.form['post']

        cnxn = create_connection()
        cur = cnxn.cursor()

        try:
            cur.execute('INSERT INTO posts (technology, post) VALUES (?, ?)', (technology, post))
            cnxn.commit()
            flash('Post added successfully', 'success')

        except sqlite3.Error as e:
            flash(f"Database error: {e}", 'error')

        finally:
            cur.close()
            cnxn.close()

        return redirect(url_for('index'))


@app.route('/edit/<id>')
def edit_post(id):
    cnxn = create_connection()
    cur = cnxn.cursor()

    try:
        cur.execute('SELECT * FROM posts WHERE id = ?', (id,))
        data = cur.fetchall()
        return render_template('edit-post.html', post=data[0] if data else None)
    except sqlite3.Error as e:
        flash(f"Database error: {e}", 'error')
        return redirect(url_for('index'))
    finally:
        cur.close()
        cnxn.close()


@app.route('/update/<id>', methods=['POST'])
def update_post(id):
    if request.method == 'POST':
        technology = request.form['technology']
        post = request.form['post']

        cnxn = create_connection()
        cur = cnxn.cursor()

        try:
            cur.execute("""
                UPDATE posts 
                SET technology = ?, post = ?
                WHERE id = ?
            """, (technology, post, id))
            cnxn.commit()
            flash('Post updated successfully', 'success')

        except sqlite3.Error as e:
            flash(f"Database error: {e}", 'error')

        finally:
            cur.close()
            cnxn.close()

        return redirect(url_for('index'))


@app.route('/delete/<string:id>')
def delete_post(id):
    cnxn = create_connection()
    cur = cnxn.cursor()

    try:
        cur.execute('DELETE FROM posts WHERE id = ?', (id,))
        cnxn.commit()
        flash('Post deleted successfully', 'success')

    except sqlite3.Error as e:
        flash(f"Database error: {e}", 'error')

    finally:
        cur.close()
        cnxn.close()

    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000, debug=True)
