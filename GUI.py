import sys
import os
import subprocess
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QFormLayout, QGroupBox, QLabel, 
                             QLineEdit, QPushButton, QComboBox, QCheckBox, 
                             QFileDialog, QDoubleSpinBox, QTextEdit, QTabWidget)
from PyQt5.QtCore import QThread, pyqtSignal, QSettings

# Voice list
VOICES_RAW = [
    "af_alloy", "af_aoede", "af_bella", "af_heart", "af_jessica", "af_kore", "af_nicole", 
    "af_nova", "af_river", "af_sarah", "af_sky", "am_adam", "am_echo", "am_eric", 
    "am_fenrir", "am_liam", "am_michael", "am_onyx", "am_puck", "am_santa", "bf_alice", 
    "bf_emma", "bf_isabella", "bf_lily", "bm_daniel", "bm_fable", "bm_george", "bm_lewis", 
    "ef_dora", "em_alex", "em_santa", "ff_siwis", "hf_alpha", "hf_beta", "hm_omega", 
    "hm_psi", "if_sara", "im_nicola", "jf_alpha", "jf_gongitsune", "jf_nezumi", 
    "jf_tebukuro", "jm_kumo", "pf_dora", "pm_alex", "pm_santa", "zf_xiaobei", 
    "zf_xiaoni", "zf_xiaoxiao", "zf_xiaoyi"
]

VOICE_MAP = {f"{i+1}. {v}": v for i, v in enumerate(VOICES_RAW)}
LANGUAGES = ["en-us", "cmn", "en-gb", "fr-fr", "it", "ja"]

class TTSWorker(QThread):
    output_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(int)

    def __init__(self, command_args):
        super().__init__()
        self.command_args = command_args

    def run(self):
        command = ["kokoro-tts"] + self.command_args
        return_code = -1
        try:
            startupinfo = None
            if os.name == 'nt':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding='utf-8',
                errors='replace',
                startupinfo=startupinfo,
                bufsize=1
            )

            for line in iter(process.stdout.readline, ''):
                if line:
                    self.output_signal.emit(line.strip())
            
            process.stdout.close()
            return_code = process.wait()
            self.output_signal.emit(f"\n[Finished with exit code {return_code}]")

        except FileNotFoundError:
            self.output_signal.emit("Error: 'kokoro-tts' command not found.")
            self.output_signal.emit("Please ensure it is installed and in your system's PATH.")
        except Exception as e:
            self.output_signal.emit(f"An unexpected error occurred: {str(e)}")
        finally:
            self.finished_signal.emit(return_code)


class KokoroGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kokoro TTS GUI")
        self.resize(850, 850)
        self.settings = QSettings("MyKokoroApp", "KokoroGUI")
        self.setup_ui()
        self.apply_dark_mode()
        self.load_settings()
        self.final_output_dir = None

    def setup_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)

        # 1. Core Models
        core_group = QGroupBox("Core Paths (Model & Voices)")
        core_layout = QFormLayout()

        self.model_path = QLineEdit()
        btn_browse_model = QPushButton("Browse...")
        btn_browse_model.clicked.connect(lambda: self.browse_file(self.model_path, "Select Model File", "ONNX (*.onnx)"))
        model_hbox = QHBoxLayout()
        model_hbox.addWidget(self.model_path)
        model_hbox.addWidget(btn_browse_model)
        core_layout.addRow("Model (.onnx):", model_hbox)

        self.voices_path = QLineEdit()
        btn_browse_voices = QPushButton("Browse...")
        btn_browse_voices.clicked.connect(lambda: self.browse_file(self.voices_path, "Select Voices File", "BIN (*.bin)"))
        voices_hbox = QHBoxLayout()
        voices_hbox.addWidget(self.voices_path)
        voices_hbox.addWidget(btn_browse_voices)
        core_layout.addRow("Voices (.bin):", voices_hbox)

        core_group.setLayout(core_layout)
        main_layout.addWidget(core_group)

        # 2. Input & Output
        file_group = QGroupBox("Input & Output")
        file_layout = QVBoxLayout()

        self.input_tabs = QTabWidget()
        
        file_input_widget = QWidget()
        file_input_layout = QFormLayout(file_input_widget)
        file_input_layout.setContentsMargins(0, 10, 0, 0)
        
        self.input_path = QLineEdit()
        btn_browse_input = QPushButton("Browse...")
        btn_browse_input.clicked.connect(lambda: self.browse_file(self.input_path, "Select Input File", "Text/Books (*.txt *.epub *.pdf)"))
        input_hbox = QHBoxLayout()
        input_hbox.addWidget(self.input_path)
        input_hbox.addWidget(btn_browse_input)
        file_input_layout.addRow("Input File:", input_hbox)
        
        text_input_widget = QWidget()
        text_input_layout = QVBoxLayout(text_input_widget)
        text_input_layout.setContentsMargins(0, 10, 0, 0)
        
        self.text_input_area = QTextEdit()
        self.text_input_area.setPlaceholderText("Enter your text here...")
        text_input_layout.addWidget(self.text_input_area)

        self.input_tabs.addTab(file_input_widget, "From File")
        self.input_tabs.addTab(text_input_widget, "From Text")
        
        file_layout.addWidget(self.input_tabs)
        
        output_form_layout = QFormLayout()
        
        self.output_path = QLineEdit()
        btn_browse_output = QPushButton("Browse...")
        btn_browse_output.clicked.connect(lambda: self.browse_save_file(self.output_path, "Select Output File", "Audio (*.wav *.mp3)"))
        output_hbox = QHBoxLayout()
        output_hbox.addWidget(self.output_path)
        output_hbox.addWidget(btn_browse_output)
        output_form_layout.addRow("Audio Output:", output_hbox)

        self.split_path = QLineEdit()
        btn_browse_split = QPushButton("Browse...")
        btn_browse_split.clicked.connect(self.browse_split)
        split_hbox = QHBoxLayout()
        split_hbox.addWidget(self.split_path)
        split_hbox.addWidget(btn_browse_split)
        output_form_layout.addRow("Split Directory:", split_hbox)

        file_layout.addLayout(output_form_layout)
        file_group.setLayout(file_layout)
        main_layout.addWidget(file_group)

        # 3. Settings
        settings_group = QGroupBox("Voice & Language Settings")
        settings_layout = QFormLayout()

        self.combo_lang = QComboBox()
        self.combo_lang.addItems(LANGUAGES)
        settings_layout.addRow("Language:", self.combo_lang)

        self.combo_voice = QComboBox()
        self.combo_voice.setEditable(True)
        self.combo_voice.addItems(list(VOICE_MAP.keys()))
        settings_layout.addRow("Voice:", self.combo_voice)

        self.spin_speed = QDoubleSpinBox()
        self.spin_speed.setRange(0.1, 5.0)
        self.spin_speed.setSingleStep(0.1)
        self.spin_speed.setValue(1.0)
        settings_layout.addRow("Speed:", self.spin_speed)

        self.combo_format = QComboBox()
        self.combo_format.addItems(["wav", "mp3"])
        settings_layout.addRow("Format:", self.combo_format)

        settings_group.setLayout(settings_layout)
        main_layout.addWidget(settings_group)

        # 4. Options
        options_group = QGroupBox("Advanced Options")
        options_layout = QHBoxLayout()
        
        self.chk_stream = QCheckBox("Stream (Live Playback)")
        self.chk_debug = QCheckBox("Show Debug Logs")
        self.chk_merge = QCheckBox("Merge Chunks")
        self.chk_auto_rename = QCheckBox("Auto Rename Output")
        self.chk_open_folder = QCheckBox("Open Folder on Finish")

        options_layout.addWidget(self.chk_stream)
        options_layout.addWidget(self.chk_debug)
        options_layout.addWidget(self.chk_merge)
        options_layout.addWidget(self.chk_auto_rename)
        options_layout.addWidget(self.chk_open_folder)
        
        options_group.setLayout(options_layout)
        main_layout.addWidget(options_group)

        # 5. Action Buttons
        btn_layout = QHBoxLayout()
        self.btn_run = QPushButton("Generate Audio")
        self.btn_run.setMinimumHeight(45)
        self.btn_run.clicked.connect(self.run_tts)
        
        btn_layout.addWidget(self.btn_run)
        main_layout.addLayout(btn_layout)

        # 6. Output Log
        main_layout.addWidget(QLabel("System Log:"))
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        main_layout.addWidget(self.log_output)

    def apply_dark_mode(self):
        self.setStyleSheet("""
            QWidget { background-color: #1e1e1e; color: #d4d4d4; font-family: 'Segoe UI', Arial; font-size: 13px; }
            QGroupBox { font-weight: bold; border: 1px solid #3a3a3a; border-radius: 6px; margin-top: 10px; padding-top: 15px; }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; color: #4daafc; }
            QPushButton { background-color: #0e639c; color: white; border: none; border-radius: 4px; padding: 6px 12px; font-weight: bold; }
            QPushButton:hover { background-color: #1177bb; }
            QPushButton:disabled { background-color: #4d4d4d; color: #888888; }
            QLineEdit, QComboBox, QDoubleSpinBox, QTextEdit { 
                border: 1px solid #3c3c3c; 
                border-radius: 4px; 
                padding: 5px; 
                background-color: #2d2d2d; 
                color: #d4d4d4; 
            }
            QTabWidget::pane { border: 1px solid #3a3a3a; }
            QTabBar::tab { background: #2d2d2d; padding: 8px 15px; border-top-left-radius: 4px; border-top-right-radius: 4px; border: 1px solid #3a3a3a; border-bottom: none; }
            QTabBar::tab:selected { background: #1e1e1e; font-weight: bold; }
            QTextEdit#log_output { background-color: #000000; color: #4af626; font-family: Consolas, monospace; border: 1px solid #3a3a3a; }
        """)
        self.log_output.setObjectName("log_output")

    def load_settings(self):
        self.model_path.setText(self.settings.value("model_path", ""))
        self.voices_path.setText(self.settings.value("voices_path", ""))
        self.input_path.setText(self.settings.value("input_path", ""))
        self.output_path.setText(self.settings.value("output_path", ""))
        self.split_path.setText(self.settings.value("split_path", ""))
        self.combo_lang.setCurrentText(self.settings.value("combo_lang", "en-us"))
        self.combo_voice.setCurrentText(self.settings.value("combo_voice", "1. af_alloy"))
        self.spin_speed.setValue(float(self.settings.value("spin_speed", 1.0)))
        self.combo_format.setCurrentText(self.settings.value("combo_format", "wav"))
        
        self.chk_stream.setChecked(self.settings.value("chk_stream", False, type=bool))
        self.chk_debug.setChecked(self.settings.value("chk_debug", False, type=bool))
        self.chk_merge.setChecked(self.settings.value("chk_merge", False, type=bool))
        self.chk_auto_rename.setChecked(self.settings.value("chk_auto_rename", False, type=bool))
        self.chk_open_folder.setChecked(self.settings.value("chk_open_folder", False, type=bool))
        
        self.input_tabs.setCurrentIndex(self.settings.value("input_tab_index", 0, type=int))
        self.text_input_area.setPlainText(self.settings.value("text_input_content", ""))

    def closeEvent(self, event):
        self.settings.setValue("model_path", self.model_path.text())
        self.settings.setValue("voices_path", self.voices_path.text())
        self.settings.setValue("input_path", self.input_path.text())
        self.settings.setValue("output_path", self.output_path.text())
        self.settings.setValue("split_path", self.split_path.text())
        self.settings.setValue("combo_lang", self.combo_lang.currentText())
        self.settings.setValue("combo_voice", self.combo_voice.currentText())
        self.settings.setValue("spin_speed", self.spin_speed.value())
        self.settings.setValue("combo_format", self.combo_format.currentText())
        self.settings.setValue("chk_stream", self.chk_stream.isChecked())
        self.settings.setValue("chk_debug", self.chk_debug.isChecked())
        self.settings.setValue("chk_merge", self.chk_merge.isChecked())
        self.settings.setValue("chk_auto_rename", self.chk_auto_rename.isChecked())
        self.settings.setValue("chk_open_folder", self.chk_open_folder.isChecked())
        
        self.settings.setValue("input_tab_index", self.input_tabs.currentIndex())
        self.settings.setValue("text_input_content", self.text_input_area.toPlainText())

        event.accept()

    def get_base_path(self):
        if getattr(sys, 'frozen', False):
            return os.path.dirname(sys.executable)
        else:
            return os.path.dirname(os.path.abspath(__file__))

    def browse_file(self, line_edit, title, filter_str):
        file, _ = QFileDialog.getOpenFileName(self, title, "", filter_str)
        if file: line_edit.setText(file)

    def browse_save_file(self, line_edit, title, filter_str):
        file, _ = QFileDialog.getSaveFileName(self, title, "", filter_str)
        if file: line_edit.setText(file)

    def browse_split(self):
        dir_path = QFileDialog.getExistingDirectory(self, "Select Split Directory")
        if dir_path: self.split_path.setText(dir_path)

    def normalize_voice_token(self, token):
        token = token.strip()
        if ". " in token:
            token = token.split(". ", 1)[1].strip()
        return token

    def parse_voice_input(self, voice_text):
        voice_text = voice_text.strip()
        if not voice_text:
            raise ValueError("Voice input is empty")

        parts = [p.strip() for p in voice_text.split(",")]
        parsed_parts = []

        for part in parts:
            part = self.normalize_voice_token(part)

            if ":" in part:
                voice_part, weight = part.split(":", 1)
                voice_part = self.normalize_voice_token(voice_part.strip())
                weight = weight.strip()

                if voice_part.isdigit():
                    idx = int(voice_part) - 1
                    if 0 <= idx < len(VOICES_RAW):
                        voice_name = VOICES_RAW[idx]
                    else:
                        raise ValueError(f"Voice number out of range: {voice_part}")
                else:
                    if voice_part in VOICES_RAW:
                        voice_name = voice_part
                    else:
                        raise ValueError(f"Unsupported voice: {voice_part}")

                parsed_parts.append(f"{voice_name}:{weight}")

            else:
                if part.isdigit():
                    idx = int(part) - 1
                    if 0 <= idx < len(VOICES_RAW):
                        parsed_parts.append(VOICES_RAW[idx])
                    else:
                        raise ValueError(f"Voice number out of range: {part}")
                else:
                    if part in VOICES_RAW:
                        parsed_parts.append(part)
                    else:
                        raise ValueError(f"Unsupported voice: {part}")

        return ",".join(parsed_parts)

    def run_tts(self):
        self.log_output.clear()
        args = []
        input_file_path = ""
        self.final_output_dir = None

        if not self.model_path.text():
            self.log_output.append("Error: Model path is required.")
            return
        if not self.voices_path.text():
            self.log_output.append("Error: Voices path is required.")
            return
            
        if self.input_tabs.currentIndex() == 0: 
            if not self.input_path.text():
                self.log_output.append("Error: Input file path is required when using 'From File' mode.")
                return
            input_file_path = self.input_path.text()
        else: 
            text_content = self.text_input_area.toPlainText().strip()
            if not text_content:
                self.log_output.append("Error: Text input is empty.")
                return
            
            try:
                base_path = self.get_base_path()
                temp_file_name = "_gui_input.txt"
                input_file_path = os.path.join(base_path, temp_file_name)
                
                with open(input_file_path, 'w', encoding='utf-8') as f:
                    f.write(text_content)
                self.log_output.append(f"Generated temporary input file: {input_file_path}")
            except Exception as e:
                self.log_output.append(f"Error creating temporary input file: {e}")
                return

        args.extend([input_file_path])

        if not self.chk_stream.isChecked():
            output_path = self.output_path.text()
            if not output_path:
                base_path = self.get_base_path()
                default_filename = f"output.{self.combo_format.currentText()}"
                output_path = os.path.join(base_path, default_filename)
                self.log_output.append(f"Output path is empty. Using default: {output_path}")

            # Auto-rename logic
            old_path = output_path
            if self.chk_auto_rename.isChecked() and os.path.exists(output_path):
                base, ext = os.path.splitext(output_path)
                counter = 1
                new_path = f"{base}_{counter}{ext}"
                while os.path.exists(new_path):
                    counter += 1
                    new_path = f"{base}_{counter}{ext}"
                output_path = new_path
                self.output_path.setText(output_path)
                self.log_output.append(f"Output file already exists. Auto-renamed to: {output_path}")
            
            self.final_output_dir = os.path.dirname(os.path.abspath(output_path))
            args.extend([output_path])

        args.extend(["--model", self.model_path.text()])
        args.extend(["--voices", self.voices_path.text()])
        
        selected_voice_display = self.combo_voice.currentText()
        try:
            voice_arg = self.parse_voice_input(selected_voice_display)
        except ValueError as e:
            self.log_output.append(f"Error: {e}")
            self.btn_run.setEnabled(True)
            return

        args.extend(["--voice", voice_arg])
        args.extend(["--lang", self.combo_lang.currentText()])
        args.extend(["--speed", str(self.spin_speed.value())])
        args.extend(["--format", self.combo_format.currentText()])
        
        if self.split_path.text():
            args.extend(["--split", self.split_path.text()])
            self.final_output_dir = os.path.abspath(self.split_path.text())
            
        if self.chk_stream.isChecked():
            args.append("--stream")
        if self.chk_debug.isChecked():
            args.append("--debug")
        if self.chk_merge.isChecked():
            args.append("--merge")

        self.log_output.append("Starting TTS process with command:")
        self.log_output.append(f"kokoro-tts {' '.join(args)}\n")
        
        self.btn_run.setEnabled(False)
        self.worker = TTSWorker(args)
        self.worker.output_signal.connect(self.update_log)
        self.worker.finished_signal.connect(self.on_tts_finished)
        self.worker.start()

        output_path = old_path
        self.output_path.setText(output_path)

    def update_log(self, message):
        self.log_output.append(message)
        self.log_output.verticalScrollBar().setValue(self.log_output.verticalScrollBar().maximum())

    def on_tts_finished(self, return_code):
        self.update_log(f"\nProcess finished.")
        self.btn_run.setEnabled(True)
        
        # Open folder logic
        if return_code == 0 and self.chk_open_folder.isChecked() and self.final_output_dir:
            if os.path.exists(self.final_output_dir):
                try:
                    if sys.platform == 'win32':
                        os.startfile(self.final_output_dir)
                    elif sys.platform == 'darwin':
                        subprocess.call(["open", self.final_output_dir])
                    else:
                        subprocess.call(["xdg-open", self.final_output_dir])
                except Exception as e:
                    self.update_log(f"Error opening folder: {e}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = KokoroGUI()
    window.show()
    sys.exit(app.exec_())
