from PySide6.QtWidgets import QMessageBox

class MessagesDialog:
    """
    A mixin class to provide standardized message dialogs (Error, Information, Warning).
    """
    def Window_Error(self, error_message):
        """
        Displays a critical error message box.
        """
        msg_box = QMessageBox()
        msg_box.setWindowTitle("خطاء")
        msg_box.setText(str(error_message))
        msg_box.setIcon(QMessageBox.Icon.Critical)
        msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg_box.exec()

    def Window_Information(self, info_message, title="معلومة"):
        """
        Displays an informational message box.
        """
        msg_box = QMessageBox()
        msg_box.setWindowTitle(title)
        msg_box.setText(str(info_message))
        msg_box.setIcon(QMessageBox.Icon.Information)
        msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg_box.exec()

    def Window_Warning(self, warning_message):
        """
        Displays a warning message box.
        """
        msg_box = QMessageBox()
        msg_box.setWindowTitle("تحذير")
        msg_box.setText(str(warning_message))
        msg_box.setIcon(QMessageBox.Icon.Warning)
        msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg_box.exec()
