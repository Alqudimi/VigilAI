import sqlite3

def create_camera_table():
    """Creates the cameras table in the database if it doesn't exist."""
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cameras (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL, -- 'local' or 'ip'
            source TEXT NOT NULL UNIQUE -- e.g., '0' for local, 'rtsp://...' for IP
        )
    ''')
    conn.commit()
    conn.close()

def add_camera(name, cam_type, source):
    """Adds a new camera to the database."""
    try:
        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO cameras (name, type, source) VALUES (?, ?, ?)",
                       (name, cam_type, source))
        conn.commit()
        conn.close()
        return True, "Camera added successfully."
    except sqlite3.IntegrityError:
        return False, "Error: A camera with this source already exists."
    except sqlite3.Error as e:
        return False, f"Database error: {e}"

def get_all_cameras():
    """Retrieves all cameras from the database."""
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, type, source FROM cameras")
    cameras = cursor.fetchall()
    conn.close()
    return cameras

def update_camera(cam_id, name, cam_type, source):
    """Updates an existing camera's details."""
    try:
        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        cursor.execute("UPDATE cameras SET name = ?, type = ?, source = ? WHERE id = ?",
                       (name, cam_type, source, cam_id))
        conn.commit()
        conn.close()
        return True, "Camera updated successfully."
    except sqlite3.IntegrityError:
        return False, "Error: A camera with this source already exists."
    except sqlite3.Error as e:
        return False, f"Database error: {e}"

def delete_camera(cam_id):
    """Deletes a camera from the database."""
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cameras WHERE id = ?", (cam_id,))
    conn.commit()
    conn.close()
    return True, "Camera deleted successfully."

# Ensure the table is created when this module is imported
create_camera_table()
