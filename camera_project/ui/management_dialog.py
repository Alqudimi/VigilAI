from PySide6.QtWidgets import (QDialog, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout,
                               QLineEdit, QLabel, QPushButton, QComboBox, QTableWidget,
                               QTableWidgetItem, QMessageBox, QInputDialog, QGridLayout, QCheckBox)
import sqlite3
import os
import bcrypt
from .add_face_window import Add_Face_In_Training
from .unknown_faces_dialog import UnknownFacesDialog

class Management_Dialog(QDialog):
    """
    A QDialog for managing user accounts and object detection settings.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("User Management Interface")
        self.setGeometry(100, 100, 800, 600)

        self.count_ceckBox = {}
        self.db_connection = sqlite3.connect("users.db")
        self.create_tables()

        self.object_select = self.loadData()

        main_tab = QTabWidget()

        # User creation tab
        creation_widget = QWidget()
        signup_layout = QVBoxLayout()
        self.init_signup_ui(signup_layout)
        creation_widget.setLayout(signup_layout)

        # User management tab
        management_widget = QWidget()
        user_table_layout = QVBoxLayout()
        self.init_user_table_ui(user_table_layout)
        management_widget.setLayout(user_table_layout)

        # Settings tab
        settings_widget = QWidget()
        settings_layout = QVBoxLayout()
        self.init_settings_ui(settings_layout)
        settings_widget.setLayout(settings_layout)

        # Add face tab
        add_face_widget = Add_Face_In_Training(self)

        # Review unknown faces tab
        review_faces_widget = QWidget()
        review_layout = QVBoxLayout()
        self.init_review_faces_ui(review_layout)
        review_faces_widget.setLayout(review_layout)

        main_tab.addTab(creation_widget, "انشاء الحسابات")
        main_tab.addTab(management_widget, "معلومات قاعده البيانات")
        main_tab.addTab(settings_widget, "اعدادات الاكتشاف")
        main_tab.addTab(add_face_widget, "اضافه بصمه وجه")
        main_tab.addTab(review_faces_widget, "مراجعة الوجوه")

        main_layout = QVBoxLayout(self)
        main_layout.addWidget(main_tab)
        self.setLayout(main_layout)
        self.load_users()

    def init_signup_ui(self, layout):
        """Initializes the UI for the user creation tab."""
        self.signup_username_input = QLineEdit()
        self.signup_username_input.setPlaceholderText("الاسم")
        layout.addWidget(QLabel("Username"))
        layout.addWidget(self.signup_username_input)

        self.signup_password_input = QLineEdit()
        self.signup_password_input.setPlaceholderText("كلمه السر")
        self.signup_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(QLabel("Create Password"))
        layout.addWidget(self.signup_password_input)

        self.signup_confpassword_input = QLineEdit()
        self.signup_confpassword_input.setPlaceholderText("تاكيد كلمه السر")
        self.signup_confpassword_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(QLabel("Confirm password"))
        layout.addWidget(self.signup_confpassword_input)

        self.account_type_combo = QComboBox()
        self.account_type_combo.addItems(["Regular User", "Administrator"])
        layout.addWidget(self.account_type_combo)

        create_account_button = QPushButton("تفعيل الحساب")
        create_account_button.setStyleSheet("background-color: #4e6ef2; color: white; padding: 10px; font-size: 16px;")
        create_account_button.clicked.connect(self.create_account)
        layout.addWidget(create_account_button)

    def init_user_table_ui(self, layout):
        """Initializes the UI for the user management tab."""
        self.user_table = QTableWidget()
        self.user_table.setColumnCount(5)
        self.user_table.setHorizontalHeaderLabels(["ID", "Name", "Account Type", "Login Count", "Total Time Spent"])
        self.user_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.user_table)

        action_layout = QHBoxLayout()
        self.update_button = QPushButton("تعديل")
        self.update_button.clicked.connect(self.update_user)
        action_layout.addWidget(self.update_button)

        self.delete_button = QPushButton("حذف")
        self.delete_button.clicked.connect(self.delete_user)
        action_layout.addWidget(self.delete_button)

        layout.addLayout(action_layout)

    def init_settings_ui(self, layout):
        """Initializes the UI for the settings tab."""
        obj_list = self.get_full_object_list()
        layout.addWidget(QLabel('العناصر المراد اكتشافها'))
        self.object_layout = QGridLayout()
        row, col = 0, 0
        for name in obj_list:
            self.object_layout.addWidget(self.create_checkbox(name), row, col)
            row += 1
            if row > 9:
                col += 1
                row = 0
        layout.addLayout(self.object_layout)

        self.save_classname_button = QPushButton("حفظ التغيرات")
        self.save_classname_button.setStyleSheet("background-color: #4e6ef2; color: white; padding: 10px; font-size: 16px;")
        self.save_classname_button.clicked.connect(self.save_data)
        layout.addWidget(self.save_classname_button)

    def init_review_faces_ui(self, layout):
        """Initializes the UI for the unknown faces review tab."""
        layout.addWidget(QLabel("Manage faces that were not recognized by the system."))
        review_button = QPushButton("Open Unknown Faces Gallery")
        review_button.clicked.connect(self.open_unknown_faces_dialog)
        layout.addWidget(review_button)
        layout.addStretch()

    def open_unknown_faces_dialog(self):
        """Opens the dialog to review unknown faces."""
        dialog = UnknownFacesDialog(self)
        dialog.exec()

    def get_full_object_list(self):
        """Returns a list of all possible object classes."""
        return ['person', 'bicycle', 'car', 'motorbike', 'aeroplane', 'bus', 'train', 'truck', 'boat', 'traffic light',
                'fire hydrant', 'stop sign', 'parking meter', 'bench', 'bird', 'cat', 'dog', 'horse', 'sheep', 'cow', 'elephant',
                'bear', 'zebra', 'giraffe', 'backpack', 'umbrella', 'handbag', 'tie', 'suitcase', 'frisbee', 'skis', 'snowboard',
                'sports ball', 'kite', 'baseball bat', 'baseball glove', 'skateboard', 'surfboard', 'tennis racket', 'bottle',
                'wine glass', 'cup', 'fork', 'knife', 'spoon', 'bowl', 'banana', 'apple', 'sandwich', 'orange', 'broccoli', 'carrot',
                'hot dog', 'pizza', 'donut', 'cake', 'chair', 'sofa', 'pottedplant', 'bed', 'diningtable', 'toilet', 'tvmonitor', 'laptop',
                'mouse', 'remote', 'keyboard', 'cell phone', 'microwave', 'oven', 'toaster', 'sink', 'refrigerator', 'book', 'clock', 'vase',
                'scissors', 'teddy bear', 'hair drier', 'toothbrush']

    def save_data(self):
        """Saves the selected object classes to the coco.name file."""
        with open('./model/coco.names', "w", encoding='utf-8') as file:
            for name in self.object_select:
                file.write(name + '\n')
        QMessageBox.information(self, "Success", "Settings saved successfully.")
        self.accept()

    def create_checkbox(self, name):
        """Creates a QCheckBox for an object class."""
        checkbox = QCheckBox(name)
        self.count_ceckBox[name] = checkbox
        if name in self.object_select:
            checkbox.setChecked(True)
        checkbox.stateChanged.connect(lambda state, obj=checkbox: self.addItem_WithObj(obj))
        return checkbox

    def addItem_WithObj(self, obj):
        """Adds or removes an object from the selection list based on checkbox state."""
        if obj.isChecked():
            if obj.text() not in self.object_select:
                self.object_select.append(obj.text())
        else:
            if obj.text() in self.object_select:
                self.object_select.remove(obj.text())

    def create_account(self):
        """Creates a new user account."""
        name = self.signup_username_input.text()
        password = self.signup_password_input.text()
        confirm_password = self.signup_confpassword_input.text()
        account_type = self.account_type_combo.currentText()

        if not all([name, password, confirm_password]):
            QMessageBox.warning(self, "Input Error", "All fields are required.")
            return
        if password != confirm_password:
            QMessageBox.warning(self, "Input Error", "Passwords do not match.")
            return

        # Hash the password
        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt)

        cursor = self.db_connection.cursor()
        try:
            cursor.execute("INSERT INTO users (name, password, account_type) VALUES (?, ?, ?)",
                           (name, hashed_password, account_type))
            self.db_connection.commit()
            QMessageBox.information(self, "Success", "Account created successfully.")
            self.load_users()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Error", "Username already exists.")

    def create_tables(self):
        """Creates the necessary database tables if they don't exist."""
        cursor = self.db_connection.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                password BLOB NOT NULL,
                account_type TEXT NOT NULL,
                login_count INTEGER DEFAULT 0,
                total_time_spent REAL DEFAULT 0
            )
        ''')
        self.db_connection.commit()

    def loadData(self):
        """Loads the list of detectable objects from the coco.name file."""
        if os.path.exists('./model/coco.names'):
            with open('./model/coco.names', "r", encoding='utf-8') as file:
                return [line.strip() for line in file.readlines()]
        return []

    def load_users(self):
        """Loads user data from the database and populates the table."""
        cursor = self.db_connection.cursor()
        cursor.execute("SELECT id, name, account_type, login_count, total_time_spent FROM users")
        users = cursor.fetchall()

        self.user_table.setRowCount(len(users))
        for row_idx, user in enumerate(users):
            for col_idx, value in enumerate(user):
                self.user_table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

    def update_user(self):
        """Updates a selected user's name."""
        current_row = self.user_table.currentRow()
        if current_row == -1:
            QMessageBox.warning(self, "Selection Error", "Please select a user to update.")
            return

        user_id = self.user_table.item(current_row, 0).text()
        new_name, ok = QInputDialog.getText(self, "Update User", "Enter new name:")

        if ok and new_name:
            cursor = self.db_connection.cursor()
            cursor.execute("UPDATE users SET name = ? WHERE id = ?", (new_name, user_id))
            self.db_connection.commit()
            QMessageBox.information(self, "Success", "User updated successfully.")
            self.load_users()

    def delete_user(self):
        """Deletes a selected user."""
        current_row = self.user_table.currentRow()
        if current_row == -1:
            QMessageBox.warning(self, "Selection Error", "Please select a user to delete.")
            return

        user_id = self.user_table.item(current_row, 0).text()
        confirm = QMessageBox.question(self, "Confirm Deletion", "Are you sure you want to delete this user?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if confirm == QMessageBox.StandardButton.Yes:
            cursor = self.db_connection.cursor()
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            self.db_connection.commit()
            QMessageBox.information(self, "Success", "User deleted successfully.")
            self.load_users()

    def closeEvent(self, event):
        """Closes the database connection on exit."""
        self.db_connection.close()
        event.accept()
