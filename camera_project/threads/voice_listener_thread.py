from PyQt6.QtCore import QThread, pyqtSignal
import pyaudio
import os
from vosk import Model, KaldiRecognizer
import json

class VoiceListenerBot(QThread):
    """
    A QThread that listens for voice commands and emits signals when text is detected.
    """
    text_detected = pyqtSignal(str)
    partial_text = pyqtSignal(str)

    def __init__(self, model_path, parent=None):
        super().__init__(parent)
        self.model_path = model_path
        self.running = True

    def run(self):
        """
        Starts the voice recognition process.
        """
        if not os.path.exists(self.model_path):
            print(f"Error: Vosk model not found at {self.model_path}")
            return

        model = Model(self.model_path)
        recognizer = KaldiRecognizer(model, 16000)

        p = pyaudio.PyAudio()
        stream = p.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=16000,
            input=True,
            frames_per_buffer=8192 # Increased buffer size
        )
        stream.start_stream()

        try:
            while self.running:
                data = stream.read(4096, exception_on_overflow=False)
                if recognizer.AcceptWaveform(data):
                    result = json.loads(recognizer.Result())
                    text = result.get("text", "")
                    if text:
                        self.text_detected.emit(text)
                else:
                    partial_result = json.loads(recognizer.PartialResult())
                    partial_text = partial_result.get("partial", "")
                    if partial_text:
                        self.partial_text.emit(partial_text)
        except Exception as e:
            print(f"An error occurred in the voice listener thread: {e}")
        finally:
            stream.stop_stream()
            stream.close()
            p.terminate()

    def stop(self):
        """
        Stops the voice listener thread.
        """
        self.running = False
        self.wait() # Wait for the thread to finish cleanly
