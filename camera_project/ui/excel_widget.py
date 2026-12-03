from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                               QTableWidget, QTableWidgetItem, QMenuBar, QFileDialog,
                               QMessageBox)
from PySide6.QtGui import QAction, QIcon
from PySide6.QtCore import QStringListModel
import pandas as pd
import os

class Excel_Widget(QWidget):
    """
    A QWidget for viewing and filtering data from CSV/Excel files.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Excel Report Viewer")
        self.resize(1200, 800)

        self.current_file = "detection_report.csv"
        self.data = None
        self.original_data = None
        self.previous_data = None

        main_layout = QVBoxLayout(self)

        self.menu_bar = QMenuBar()
        self.init_menu_bar()
        main_layout.addWidget(self.menu_bar)

        self.init_main_sections(main_layout)
        self.setLayout(main_layout)

        if os.path.exists(self.current_file):
            self.load_excel_from_path(self.current_file)
        else:
            self.file_label.setText("No report file found. A new one will be created.")

    def init_menu_bar(self):
        """Initializes the menu bar with file operations."""
        file_menu = self.menu_bar.addMenu("File")

        save_action = QAction("Save", self)
        save_action.triggered.connect(self.save_excel_file)

        undo_action = QAction("Undo", self)
        undo_action.triggered.connect(self.undo_last_action)

        new_file_action = QAction("New File", self)
        new_file_action.triggered.connect(self.create_new_file)

        load_file_action = QAction("Load File", self)
        load_file_action.triggered.connect(self.load_excel_file)

        file_menu.addAction(save_action)
        file_menu.addAction(undo_action)
        file_menu.addAction(new_file_action)
        file_menu.addAction(load_file_action)

    def init_main_sections(self, main_layout):
        """Initializes the main UI sections like the file label, table, and filter input."""
        layout = QVBoxLayout()

        self.file_label = QLabel("No file loaded")
        layout.addWidget(self.file_label)

        self.data_table = QTableWidget()
        layout.addWidget(self.data_table)

        filter_section_layout = QHBoxLayout()
        self.filter_input = QLineEdit()
        self.filter_input.setPlaceholderText("Enter filter criteria")
        self.filter_input.textChanged.connect(self.apply_filter)
        filter_section_layout.addWidget(self.filter_input)
        layout.addLayout(filter_section_layout)

        main_layout.addLayout(layout)

    def load_excel_file(self):
        """Opens a file dialog to load a CSV or Excel file."""
        file_dialog = QFileDialog(self)
        file_dialog.setFileMode(QFileDialog.FileMode.ExistingFile)
        file_dialog.setNameFilter("Data Files (*.csv *.xlsx)")
        if file_dialog.exec():
            self.current_file = file_dialog.selectedFiles()[0]
            self.load_excel_from_path(self.current_file)

    def load_excel_from_path(self, path):
        """Loads data from the given file path."""
        try:
            if path.endswith('.csv'):
                self.data = pd.read_csv(path)
            else:
                self.data = pd.read_excel(path)
            self.original_data = self.data.copy()
            self.file_label.setText(f"Loaded: {os.path.basename(path)}")
            self.populate_data_table()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load file:\n{e}")

    def save_excel_file(self):
        """Saves the current data to the loaded file."""
        if self.current_file and self.data is not None:
            try:
                if self.current_file.endswith('.csv'):
                    self.data.to_csv(self.current_file, index=False)
                else:
                    self.data.to_excel(self.current_file, index=False)
                QMessageBox.information(self, "Save", "File saved successfully.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save file:\n{e}")

    def undo_last_action(self):
        """Reverts the data to its state before the last filtering action."""
        if self.previous_data is not None:
            self.data = self.previous_data.copy()
            self.populate_data_table()
            QMessageBox.information(self, "Undo", "Last action undone.")

    def create_new_file(self):
        """Creates a new, empty data frame."""
        self.data = pd.DataFrame()
        self.original_data = self.data.copy()
        self.current_file = None
        self.populate_data_table()
        self.file_label.setText("New file created. Save to choose a location and format.")

    def populate_data_table(self):
        """Populates the QTableWidget with data from the pandas DataFrame."""
        if self.data is not None:
            self.previous_data = self.data.copy()
            self.data_table.setColumnCount(len(self.data.columns))
            self.data_table.setRowCount(len(self.data))
            self.data_table.setHorizontalHeaderLabels(self.data.columns.tolist())

            for row_idx, row_data in self.data.iterrows():
                for col_idx, value in enumerate(row_data):
                    self.data_table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

    def apply_filter(self):
        """Filters the data in the table based on the text in the filter input."""
        filter_text = self.filter_input.text().lower()

        if not filter_text:
            self.data = self.original_data.copy()
        else:
            # Filter rows where any cell contains the filter text
            self.data = self.original_data[
                self.original_data.apply(
                    lambda row: row.astype(str).str.lower().str.contains(filter_text, na=False).any(),
                    axis=1
                )
            ]
        self.populate_data_table()
