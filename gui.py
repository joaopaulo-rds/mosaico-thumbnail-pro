import os
import sys
from PySide6.QtCore import Qt, QSize, Slot, QThread, Signal, QTimer, QPoint, QSettings
from PySide6.QtGui import QIcon, QDragEnterEvent, QDropEvent, QFont, QColor, QAction, QActionGroup
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QLabel, QComboBox,
    QCheckBox, QFileDialog, QProgressBar, QGroupBox, QFrame, QMessageBox,
    QAbstractItemView, QProgressDialog, QTabWidget, QSpinBox, QButtonGroup,
    QMenu, QApplication, QDialog, QPlainTextEdit, QStyle, QToolButton, QTextBrowser, QSizePolicy
)

from utils import (
    check_ffmpeg_installed, download_and_extract_ffmpeg,
    format_bytes, format_seconds, SUPPORTED_EXTENSIONS, get_resource_path,
    detect_hardware_encoders, get_hardware_encoder_display_name,
    execute_system_post_action, get_nvidia_gpu_stats
)
from processor import WorkerThread, probe_video
from i18n import (
    t, LANGUAGES, get_language, set_language,
    load_saved_language, ensure_flag_icons
)

DARK_STYLESHEET = """
QMainWindow {
    background-color: #181825;
}
QWidget {
    background-color: #181825;
    color: #CDD6F4;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}
QFrame#card {
    background-color: #1E1E2E;
    border: 1px solid #313244;
    border-radius: 8px;
}
QGroupBox {
    font-weight: bold;
    border: 1px solid #45475A;
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 10px;
    background-color: #1E1E2E;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 8px;
    color: #89B4FA;
}
QPushButton {
    background-color: #313244;
    color: #CDD6F4;
    border: 1px solid #45475A;
    border-radius: 6px;
    padding: 6px 8px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #45475A;
    border-color: #585B70;
}
QPushButton:pressed {
    background-color: #585B70;
}
QPushButton#primaryBtn {
    background-color: #89B4FA;
    color: #11111B;
    border: none;
}
QPushButton#primaryBtn:hover {
    background-color: #B4BEFE;
}
QPushButton#dangerBtn {
    background-color: #F38BA8;
    color: #11111B;
    border: none;
}
QPushButton#dangerBtn:hover {
    background-color: #EBA0AC;
}
QPushButton#skipBtn {
    background-color: #FAB387;
    color: #11111B;
    border: none;
}
QPushButton#skipBtn:hover {
    background-color: #F9E2AF;
}
QPushButton:disabled {
    background-color: #181825;
    color: #6C7086;
    border-color: #313244;
}
QTableWidget {
    background-color: #181825;
    border: 1px solid #313244;
    gridline-color: #313244;
    border-radius: 6px;
    selection-background-color: #313244;
    selection-color: #CDD6F4;
}
QTableWidget::item {
    padding: 6px;
}
QHeaderView::section {
    background-color: #1E1E2E;
    color: #A6ADC8;
    padding: 8px;
    border: 1px solid #313244;
    font-weight: bold;
}
QComboBox, QLineEdit {
    background-color: #313244;
    border: 1px solid #45475A;
    border-radius: 6px;
    padding: 5px 8px;
    color: #CDD6F4;
}
QComboBox:hover {
    border-color: #89B4FA;
}
QComboBox::drop-down {
    border: none;
}
QSpinBox {
    background-color: #313244;
    border: 1px solid #45475A;
    border-radius: 6px;
    padding: 5px 8px;
    color: #CDD6F4;
    font-weight: bold;
}
QSpinBox:hover {
    border-color: #89B4FA;
}
QSpinBox::up-button {
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 22px;
    background-color: #313244;
    border-left: 1px solid #45475A;
    border-bottom: 1px solid #45475A;
    border-top-right-radius: 6px;
}
QSpinBox::up-button:hover {
    background-color: #45475A;
}
QSpinBox::up-button:pressed {
    background-color: #585B70;
}
QSpinBox::up-arrow {
    image: url("__ARROW_UP__");
    width: 10px;
    height: 10px;
}
QSpinBox::down-button {
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 22px;
    background-color: #313244;
    border-left: 1px solid #45475A;
    border-bottom-right-radius: 6px;
}
QSpinBox::down-button:hover {
    background-color: #45475A;
}
QSpinBox::down-button:pressed {
    background-color: #585B70;
}
QSpinBox::down-arrow {
    image: url("__ARROW_DOWN__");
    width: 10px;
    height: 10px;
}
QCheckBox {
    spacing: 8px;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 1px solid #45475A;
    background-color: #313244;
}
QCheckBox::indicator:checked {
    background-color: #89B4FA;
    border-color: #89B4FA;
}
QProgressBar {
    border: 1px solid #45475A;
    border-radius: 6px;
    text-align: center;
    background-color: #313244;
    color: #11111B;
    font-weight: bold;
}
QProgressBar::chunk {
    background-color: #A6E3A1;
    border-radius: 5px;
}
QTabWidget::pane {
    border: 1px solid #313244;
    background-color: #181825;
    border-radius: 8px;
    top: -1px;
}
QTabBar::tab {
    background-color: #1E1E2E;
    color: #A6ADC8;
    border: 1px solid #313244;
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 10px 22px;
    font-size: 13px;
    font-weight: bold;
    margin-right: 4px;
}
QTabBar::tab:selected {
    background-color: #181825;
    color: #89B4FA;
    border-color: #45475A;
    border-bottom: 2px solid #89B4FA;
}
QTabBar::tab:hover:!selected {
    background-color: #313244;
    color: #CDD6F4;
}
"""

def ensure_arrow_icons():
    """Garante a existência dos ícones de seta azul claro para os botões dos SpinBoxes."""
    arrow_up_path = get_resource_path(os.path.join("assets", "arrow_up.png"))
    arrow_down_path = get_resource_path(os.path.join("assets", "arrow_down.png"))
    if not os.path.exists(arrow_up_path) or not os.path.exists(arrow_down_path):
        try:
            from PIL import Image, ImageDraw
            os.makedirs(os.path.dirname(arrow_up_path), exist_ok=True)
            if not os.path.exists(arrow_up_path):
                img_up = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
                d = ImageDraw.Draw(img_up)
                d.polygon([(8, 3), (13, 11), (3, 11)], fill=(137, 180, 250, 255))
                img_up.save(arrow_up_path)
            if not os.path.exists(arrow_down_path):
                img_down = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
                d = ImageDraw.Draw(img_down)
                d.polygon([(8, 12), (13, 4), (3, 4)], fill=(137, 180, 250, 255))
                img_down.save(arrow_down_path)
        except Exception as e:
            print(f"Aviso ao gerar ícones de setas: {e}")
    return (
        arrow_up_path.replace("\\", "/"),
        arrow_down_path.replace("\\", "/")
    )

def get_app_stylesheet():
    """Retorna a folha de estilos com os caminhos corretos e dinâmicos para as setas dos SpinBoxes."""
    up_url, down_url = ensure_arrow_icons()
    return DARK_STYLESHEET.replace("__ARROW_UP__", up_url).replace("__ARROW_DOWN__", down_url)


def ask_yes_no(parent, title, text, yes_text=None, no_text=None, icon=QMessageBox.Question):
    """Exibe diálogo de confirmação Sim/Não totalmente traduzido (padrão seguro: Não)."""
    box = QMessageBox(parent)
    box.setIcon(icon)
    box.setWindowTitle(title)
    box.setText(text)
    yes_btn = box.addButton(yes_text or t("btn_yes"), QMessageBox.YesRole)
    no_btn = box.addButton(no_text or t("btn_no"), QMessageBox.NoRole)
    box.setDefaultButton(no_btn)
    box.setEscapeButton(no_btn)
    box.exec()
    return box.clickedButton() == yes_btn


def show_dismissible_warning(parent, pref_key, title, text):
    """Exibe aviso com opção 'Não mostrar novamente' salva em QSettings."""
    settings = QSettings("MosaicoThumbnailPro", "MosaicoThumbnailPro")
    setting_name = f"hide_warning_{pref_key}"
    if settings.value(setting_name, False, type=bool):
        return

    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Warning)
    box.setWindowTitle(title)
    box.setText(text)
    cb = QCheckBox(t("cb_dont_show_again"))
    box.setCheckBox(cb)
    ok_btn = box.addButton(t("btn_ok"), QMessageBox.AcceptRole)
    box.setDefaultButton(ok_btn)
    box.exec()

    if cb.isChecked():
        settings.setValue(setting_name, True)
        settings.sync()


class GpuDetectorThread(QThread):
    detected_signal = Signal(object)

    def run(self):
        encoders = detect_hardware_encoders()
        self.detected_signal.emit(encoders)


class GpuMonitorThread(QThread):
    """Monitora temperatura e uso do encoder da GPU NVIDIA em segundo plano."""
    stats_signal = Signal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._running = True

    def stop(self):
        self._running = False

    def run(self):
        while self._running:
            stats = get_nvidia_gpu_stats()
            if not self._running:
                break
            self.stats_signal.emit(stats)
            for _ in range(30):
                if not self._running:
                    break
                self.msleep(100)


class QueueSummaryDialog(QDialog):
    """Diálogo de resumo da fila com tamanho limitado e área rolável para erros/pulados."""

    def __init__(self, parent, summary_text, error_list=None):
        super().__init__(parent)
        self.setWindowTitle(t("summary_title"))
        self.setModal(True)

        screen = QApplication.primaryScreen()
        avail_h = screen.availableGeometry().height() if screen else 800
        max_dialog_h = min(680, max(380, int(avail_h * 0.80)))

        self.setMinimumWidth(560)
        self.setMaximumWidth(760)
        self.setMaximumHeight(max_dialog_h)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 18, 20, 18)
        main_layout.setSpacing(12)

        # Cabeçalho com ícone informativo + resumo numérico
        top_layout = QHBoxLayout()
        top_layout.setSpacing(14)

        icon_label = QLabel()
        info_icon = self.style().standardIcon(QStyle.SP_MessageBoxInformation)
        icon_label.setPixmap(info_icon.pixmap(40, 40))
        icon_label.setAlignment(Qt.AlignTop | Qt.AlignHCenter)
        top_layout.addWidget(icon_label)

        summary_label = QLabel(summary_text.strip())
        summary_label.setWordWrap(True)
        summary_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        summary_label.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        top_layout.addWidget(summary_label, 1)

        main_layout.addLayout(top_layout)

        # Área rolável para itens com erro ou pulados
        if error_list:
            err_title = QLabel(t("summary_errors_header", count=len(error_list)))
            err_title.setStyleSheet("color: #FAB387; font-weight: bold; margin-top: 4px;")
            main_layout.addWidget(err_title)

            self.error_box = QPlainTextEdit()
            self.error_box.setReadOnly(True)
            self.error_box.setLineWrapMode(QPlainTextEdit.WidgetWidth)
            self.error_box.setMinimumHeight(140)
            self.error_box.setMaximumHeight(min(300, max(160, max_dialog_h - 300)))
            self.error_box.setStyleSheet(
                "QPlainTextEdit {"
                "  background-color: #1E1E2E;"
                "  color: #CDD6F4;"
                "  border: 1px solid #45475A;"
                "  border-radius: 6px;"
                "  padding: 8px;"
                "  font-family: 'Segoe UI', Arial, sans-serif;"
                "  font-size: 12px;"
                "}"
            )
            lines = []
            for err_file, err_reason in error_list:
                lines.append(f"• {err_file}: {err_reason}")
            self.error_box.setPlainText("\n\n".join(lines))
            main_layout.addWidget(self.error_box, 1)

        # Botões no rodapé (Copiar Erros quando houver falhas + OK sempre visível)
        btn_layout = QHBoxLayout()
        if error_list:
            self.copy_errors_btn = QPushButton(t("btn_copy_errors"))
            self.copy_errors_btn.setToolTip(t("tip_copy_errors"))
            self.copy_errors_btn.clicked.connect(self.copy_errors_to_clipboard)
            btn_layout.addWidget(self.copy_errors_btn)
        btn_layout.addStretch()
        self.ok_btn = QPushButton(t("btn_ok"))
        self.ok_btn.setObjectName("primaryBtn")
        self.ok_btn.setMinimumWidth(110)
        self.ok_btn.setDefault(True)
        self.ok_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.ok_btn)
        main_layout.addLayout(btn_layout)

        self.adjustSize()
        if self.height() > max_dialog_h:
            self.resize(self.width(), max_dialog_h)

    def copy_errors_to_clipboard(self):
        if hasattr(self, "error_box"):
            QApplication.clipboard().setText(self.error_box.toPlainText())
            self.copy_errors_btn.setText(t("btn_copied"))
            QTimer.singleShot(2000, lambda: self.copy_errors_btn.setText(t("btn_copy_errors")))


class ConversionGuideDialog(QDialog):
    """Janela explicativa rolável sobre Compressão, Codec, Resolução, Velocidade e GPU."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(t("guide_title"))
        self.setModal(True)

        screen = QApplication.primaryScreen()
        avail_h = screen.availableGeometry().height() if screen else 800
        max_dialog_h = min(720, max(420, int(avail_h * 0.82)))

        self.setMinimumWidth(620)
        self.setMaximumWidth(780)
        self.setMaximumHeight(max_dialog_h)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        self.browser = QTextBrowser()
        self.browser.setOpenExternalLinks(False)
        self.browser.setStyleSheet(
            "QTextBrowser {"
            "  background-color: #1E1E2E;"
            "  color: #CDD6F4;"
            "  border: 1px solid #45475A;"
            "  border-radius: 8px;"
            "  padding: 14px;"
            "  font-family: 'Segoe UI', Arial, sans-serif;"
            "  font-size: 13px;"
            "}"
        )
        self.browser.setHtml(t("guide_html"))
        layout.addWidget(self.browser, 1)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.ok_btn = QPushButton(t("btn_ok"))
        self.ok_btn.setObjectName("primaryBtn")
        self.ok_btn.setMinimumWidth(110)
        self.ok_btn.setDefault(True)
        self.ok_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.ok_btn)
        layout.addLayout(btn_layout)

        self.resize(660, min(640, max_dialog_h))


class PostActionCountdownDialog(QDialog):
    """Contagem regressiva de 30s antes de desligar/suspender/hibernar/bloquear/fechar."""

    def __init__(self, parent, action_label, countdown_seconds=30):
        super().__init__(parent)
        self.action_label = action_label
        self.total_seconds = max(1, int(countdown_seconds))
        self.remaining = self.total_seconds

        self.setWindowTitle(t("countdown_title"))
        self.setModal(True)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.setMinimumWidth(440)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(14)

        self.msg_label = QLabel()
        self.msg_label.setWordWrap(True)
        self.msg_label.setStyleSheet("font-size: 13px; color: #CDD6F4;")
        layout.addWidget(self.msg_label)

        self.progress = QProgressBar()
        self.progress.setRange(0, self.total_seconds)
        self.progress.setValue(self.remaining)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(14)
        layout.addWidget(self.progress)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        self.run_now_btn = QPushButton(t("btn_run_now"))
        self.run_now_btn.clicked.connect(self._on_run_now)
        btn_layout.addWidget(self.run_now_btn)

        btn_layout.addStretch()

        self.cancel_btn = QPushButton(t("btn_cancel"))
        self.cancel_btn.setObjectName("dangerBtn")
        self.cancel_btn.setMinimumWidth(120)
        self.cancel_btn.setDefault(True)
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._tick)
        self._update_text()
        self._timer.start()

    def _update_text(self):
        self.msg_label.setText(t("countdown_msg", action=self.action_label, secs=self.remaining))
        self.progress.setValue(max(0, self.remaining))

    def _tick(self):
        self.remaining -= 1
        if self.remaining <= 0:
            self._timer.stop()
            self.accept()
            return
        self._update_text()

    def _on_run_now(self):
        self._timer.stop()
        self.accept()

    def reject(self):
        self._timer.stop()
        super().reject()

    def closeEvent(self, event):
        self._timer.stop()
        super().closeEvent(event)

class FFmpegDownloaderThread(QThread):
    progress_signal = Signal(int, str)
    finished_signal = Signal(bool, str)

    def run(self):
        try:
            def cb(pct, msg):
                self.progress_signal.emit(pct, msg)

            success = download_and_extract_ffmpeg(progress_callback=cb)
            if success:
                self.finished_signal.emit(True, t("dl_done"))
            else:
                self.finished_signal.emit(False, t("msg_ffmpeg_extract_fail"))
        except Exception as e:
            self.finished_signal.emit(False, str(e))


GRID_PRESETS = [
    (9, 7, True),
    (12, 10, False),
    (11, 7, False),
    (7, 5, False),
    (6, 5, False),
    (6, 4, False),
    (5, 4, False),
    (8, 6, False),
    (10, 8, False),
    (12, 8, False),
    (10, 10, False),
    (15, 10, False),
]

_STATUS_TEXT_KEY = {
    "pending": "status_pending",
    "processing": "status_processing",
    "done": "status_done",
    "skipped": "status_skipped",
    "error": "status_error",
    "cancelled": "status_cancelled",
}


class QueueTabWidget(QWidget):
    """Aba individual com fila própria e ciclo de processamento independente."""
    def __init__(self, mode="mp4", main_window=None, parent=None):
        super().__init__(parent)
        self.mode = mode # "mp4", "mkv", or "mosaic_only"
        self.main_window = main_window
        self.queue = []
        self.worker = None
        self.is_paused = False
        self.custom_mosaic_dir = None
        self._status_state = ("idle", {})
        self.active_progress = {}
        self._last_queue_eta_str = "00:00"
        self._total_run_items = 0
        
        self.setAcceptDrops(True)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # 1. Configurações Específicas do Modo
        self.settings_group = QGroupBox()
        self._tab_settings = QSettings("MosaicoThumbnailPro", "MosaicoThumbnailPro")

        # Controles de Grade
        self.grid_lbl = QLabel()
        self.grid_combo = QComboBox()
        for r, c, is_def in GRID_PRESETS:
            self.grid_combo.addItem("", (r, c))
        self.grid_combo.addItem("", "custom")
        self.grid_combo.currentTextChanged.connect(self.on_grid_preset_changed)

        grid_hbox = QHBoxLayout()
        grid_hbox.addWidget(self.grid_lbl)
        grid_hbox.addWidget(self.grid_combo)

        # Botão de Pasta de Saída
        self.output_dir_btn = QPushButton()
        self.output_dir_btn.clicked.connect(self.select_output_directory)

        # Se for o modo de apenas mosaico, organiza em 2 linhas compactas (sem cortes em ~960px)
        if self.mode == "mosaic_only":
            settings_vbox = QVBoxLayout(self.settings_group)
            settings_vbox.setContentsMargins(12, 12, 12, 10)
            settings_vbox.setSpacing(8)

            m_row1 = QHBoxLayout()
            m_row1.setSpacing(12)
            m_row1.addLayout(grid_hbox)

            self.col_lbl = QLabel()
            self.cols_spin = QSpinBox()
            self.cols_spin.setRange(1, 15)
            self.cols_spin.setValue(10)
            self.cols_spin.valueChanged.connect(self.on_spin_changed)

            self.row_lbl = QLabel()
            self.rows_spin = QSpinBox()
            self.rows_spin.setRange(1, 25)
            self.rows_spin.setValue(12)
            self.rows_spin.valueChanged.connect(self.on_spin_changed)

            spin_hbox = QHBoxLayout()
            spin_hbox.addWidget(self.col_lbl)
            spin_hbox.addWidget(self.cols_spin)
            spin_hbox.addWidget(self.row_lbl)
            spin_hbox.addWidget(self.rows_spin)
            m_row1.addLayout(spin_hbox)
            m_row1.addStretch()
            settings_vbox.addLayout(m_row1)

            m_row2 = QHBoxLayout()
            m_row2.setSpacing(14)

            # Formato da imagem (JPEG / PNG em Checkboxes mutuamente exclusivas)
            self.fmt_group = QButtonGroup(self)
            self.fmt_group.setExclusive(True)

            self.fmt_jpg_cb = QCheckBox()
            self.fmt_jpg_cb.setChecked(True)
            self.fmt_group.addButton(self.fmt_jpg_cb)
            m_row2.addWidget(self.fmt_jpg_cb)

            self.fmt_png_cb = QCheckBox()
            self.fmt_png_cb.setChecked(False)
            self.fmt_group.addButton(self.fmt_png_cb)
            m_row2.addWidget(self.fmt_png_cb)

            # Opção de conflito de arquivo (Sobrescrever / Numerar em Checkboxes mutuamente exclusivas)
            self.conflict_group = QButtonGroup(self)
            self.conflict_group.setExclusive(True)

            self.conflict_overwrite_cb = QCheckBox()
            self.conflict_overwrite_cb.setChecked(True)
            self.conflict_group.addButton(self.conflict_overwrite_cb)
            m_row2.addWidget(self.conflict_overwrite_cb)

            self.conflict_number_cb = QCheckBox()
            self.conflict_number_cb.setChecked(False)
            self.conflict_group.addButton(self.conflict_number_cb)
            m_row2.addWidget(self.conflict_number_cb)

            m_row2.addWidget(self.output_dir_btn)
            m_row2.addStretch()
            settings_vbox.addLayout(m_row2)

            # Define padrão de grade 12 x 10 na aba Apenas Imagem Mosaico
            self._set_grid_combo_by_dims(12, 10)
        else:
            # Layout equilibrado em 2 linhas para MP4 e MKV (zero cortes em meia tela ~960px)
            settings_vbox = QVBoxLayout(self.settings_group)
            settings_vbox.setContentsMargins(12, 12, 12, 10)
            settings_vbox.setSpacing(8)

            row1 = QHBoxLayout()
            row1.setSpacing(10)
            row1.addLayout(grid_hbox)

            # Padrão nas abas de conversão (MP4 e MKV) é 9 x 7 (63 miniaturas)
            self._set_grid_combo_by_dims(9, 7)

            # Nível de Compressão
            saved_comp = str(self._tab_settings.value(f"{self.mode}_compression", "balanced") or "balanced").lower()
            if saved_comp not in ("off", "balanced", "strong", "max"):
                saved_comp = "balanced"
            self.compression_level = saved_comp

            self.compression_lbl = QLabel()
            self.compression_combo = QComboBox()
            self.compression_combo.setSizeAdjustPolicy(QComboBox.AdjustToContents)
            self.compression_combo.addItem("", "off")
            self.compression_combo.addItem("", "balanced")
            self.compression_combo.addItem("", "strong")
            self.compression_combo.addItem("", "max")
            comp_idx = self.compression_combo.findData(saved_comp)
            self.compression_combo.setCurrentIndex(comp_idx if comp_idx >= 0 else 1)
            self.compression_combo.currentIndexChanged.connect(self.on_compression_changed)

            comp_hbox = QHBoxLayout()
            comp_hbox.setSpacing(6)
            comp_hbox.addWidget(self.compression_lbl)
            comp_hbox.addWidget(self.compression_combo)
            row1.addLayout(comp_hbox)

            # Codec (H.264 / H.265)
            saved_codec = str(self._tab_settings.value(f"{self.mode}_codec", "h264") or "h264").lower()
            if saved_codec not in ("h264", "h265"):
                saved_codec = "h264"
            self.video_codec = saved_codec

            self.codec_lbl = QLabel()
            self.codec_combo = QComboBox()
            self.codec_combo.setSizeAdjustPolicy(QComboBox.AdjustToContents)
            self.codec_combo.addItem("", "h264")
            self.codec_combo.addItem("", "h265")
            codec_idx = self.codec_combo.findData(saved_codec)
            self.codec_combo.setCurrentIndex(codec_idx if codec_idx >= 0 else 0)
            self.codec_combo.currentIndexChanged.connect(self.on_codec_changed)

            codec_hbox = QHBoxLayout()
            codec_hbox.setSpacing(6)
            codec_hbox.addWidget(self.codec_lbl)
            codec_hbox.addWidget(self.codec_combo)
            row1.addLayout(codec_hbox)
            row1.addStretch()
            settings_vbox.addLayout(row1)

            # Linha 2: Resolução + Salvar imagem mosaico + Pasta do Mosaico + Guia das Opções
            row2 = QHBoxLayout()
            row2.setSpacing(10)

            # Resolução máxima
            saved_res = str(self._tab_settings.value(f"{self.mode}_resolution", "original") or "original").lower()
            if saved_res not in ("original", "1080p", "720p"):
                saved_res = "original"
            self.max_resolution = saved_res

            self.resolution_lbl = QLabel()
            self.resolution_combo = QComboBox()
            self.resolution_combo.setSizeAdjustPolicy(QComboBox.AdjustToContents)
            self.resolution_combo.addItem("", "original")
            self.resolution_combo.addItem("", "1080p")
            self.resolution_combo.addItem("", "720p")
            res_idx = self.resolution_combo.findData(saved_res)
            self.resolution_combo.setCurrentIndex(res_idx if res_idx >= 0 else 0)
            self.resolution_combo.currentIndexChanged.connect(self.on_resolution_changed)

            res_hbox = QHBoxLayout()
            res_hbox.setSpacing(6)
            res_hbox.addWidget(self.resolution_lbl)
            res_hbox.addWidget(self.resolution_combo)
            row2.addLayout(res_hbox)

            self.save_jpg_cb = QCheckBox()
            self.save_jpg_cb.setChecked(False)
            row2.addWidget(self.save_jpg_cb)
            row2.addWidget(self.output_dir_btn)
            row2.addStretch()

            self.guide_btn = QPushButton()
            self.guide_btn.clicked.connect(self.show_options_guide)
            row2.addWidget(self.guide_btn)

            settings_vbox.addLayout(row2)

        layout.addWidget(self.settings_group)

        # 2. Barra de Botões de Ação (compacta para não cortar em meia tela ~960px)
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(4)

        self.add_files_btn = QPushButton()
        self.add_files_btn.clicked.connect(self.add_files_dialog)
        
        self.add_folder_btn = QPushButton()
        self.add_folder_btn.clicked.connect(self.add_folder_dialog)

        self.start_btn = QPushButton()
        self.start_btn.setObjectName("primaryBtn")
        self.start_btn.clicked.connect(self.start_queue)

        self.pause_btn = QPushButton()
        self.pause_btn.setEnabled(False)
        self.pause_btn.clicked.connect(self.toggle_pause)

        self.skip_btn = QPushButton()
        self.skip_btn.setObjectName("skipBtn")
        self.skip_btn.setEnabled(False)
        self.skip_btn.clicked.connect(self.skip_current_video)

        self.cancel_btn = QPushButton()
        self.cancel_btn.setObjectName("dangerBtn")
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.clicked.connect(self.cancel_queue)

        self.remove_btn = QPushButton()
        self.remove_btn.clicked.connect(self.remove_selected_videos)

        self.clear_btn = QPushButton()
        self.clear_btn.clicked.connect(self.clear_queue)

        btn_layout.addWidget(self.add_files_btn)
        btn_layout.addWidget(self.add_folder_btn)
        btn_layout.addSpacing(4)
        btn_layout.addWidget(self.start_btn)
        btn_layout.addWidget(self.pause_btn)
        btn_layout.addWidget(self.skip_btn)
        btn_layout.addWidget(self.cancel_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(self.remove_btn)
        btn_layout.addWidget(self.clear_btn)

        layout.addLayout(btn_layout)

        # 3. Tabela de Vídeos da Fila
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.Fixed)
        self.table.setColumnWidth(5, 180)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        self.table.keyPressEvent = self.table_key_press_event
        
        layout.addWidget(self.table)

        # 4. Cartão Inferior com Barra de Status e Progresso Geral
        bottom_card = QFrame()
        bottom_card.setObjectName("card")
        bottom_layout = QVBoxLayout(bottom_card)
        bottom_layout.setContentsMargins(12, 10, 12, 10)
        bottom_layout.setSpacing(4)

        self.status_label = QLabel()
        self.status_label.setStyleSheet("color: #CDD6F4; font-weight: 600;")

        self.active_slot_labels = []
        for _ in range(2):
            lbl = QLabel()
            lbl.setStyleSheet("color: #89B4FA; font-size: 12px;")
            lbl.setVisible(False)
            self.active_slot_labels.append(lbl)

        self.overall_progress = QProgressBar()
        self.overall_progress.setValue(0)
        self.overall_progress.setFixedHeight(14)
        self.overall_progress.setTextVisible(False)

        bottom_layout.addWidget(self.status_label)
        for lbl in self.active_slot_labels:
            bottom_layout.addWidget(lbl)
        bottom_layout.addWidget(self.overall_progress)
        layout.addWidget(bottom_card)

        self.retranslate_ui()

    def _set_grid_combo_by_dims(self, rows, cols):
        for i in range(self.grid_combo.count()):
            if self.grid_combo.itemData(i) == (rows, cols):
                self.grid_combo.setCurrentIndex(i)
                return

    def _update_output_dir_btn_text(self):
        if self.custom_mosaic_dir:
            disp = self.custom_mosaic_dir if len(self.custom_mosaic_dir) <= 35 else "..." + self.custom_mosaic_dir[-32:]
            self.output_dir_btn.setText(t("btn_dir_custom", path=disp))
        else:
            key = "btn_dir_image_same" if self.mode == "mosaic_only" else "btn_dir_mosaic_same"
            self.output_dir_btn.setText(t(key))

    def _set_status(self, state, **kwargs):
        self._status_state = (state, kwargs)
        if state == "idle":
            self.status_label.setText(t("msg_idle"))
        elif state == "added_one":
            self.status_label.setText(t("msg_added_one"))
        elif state == "added_many":
            self.status_label.setText(t("msg_added_many", **kwargs))
        elif state == "removed":
            self.status_label.setText(t("msg_removed", **kwargs))
        elif state == "processing_bg":
            self.status_label.setText(t("msg_queue_processing"))
        elif state == "resumed":
            self.status_label.setText(t("msg_resumed"))
        elif state == "paused":
            self.status_label.setText(t("msg_paused"))
        elif state == "skipping":
            self.status_label.setText(t("msg_skipping"))
        elif state == "cancelling":
            self.status_label.setText(t("msg_cancelling"))
        elif state == "cleared":
            self.status_label.setText(t("msg_cleared"))
        elif state == "done_mosaic":
            self.status_label.setText(t("msg_done_mosaic", **kwargs))
        elif state == "done_convert":
            self.status_label.setText(t("msg_done_convert", **kwargs))
        elif state == "progress":
            self.status_label.setText(t("msg_progress_line", **kwargs))
        elif state == "progress_multi":
            self._refresh_active_status_ui()

    def _clear_active_slot_labels(self):
        self.active_progress.clear()
        for lbl in self.active_slot_labels:
            lbl.clear()
            lbl.setVisible(False)

    def _refresh_active_status_ui(self):
        total = len(self.queue) if self.queue else self._total_run_items
        done_count = sum(1 for i in self.queue if i["status"] in ("done", "error", "cancelled", "skipped"))
        active_list = sorted(self.active_progress.values(), key=lambda a: a.get("num", 0))
        pct_overall = ((done_count + sum(a.get("pct", 0) / 100.0 for a in active_list)) / total * 100.0) if total > 0 else 0.0
        pct_overall = min(100.0, max(0.0, pct_overall))

        self._status_state = ("progress_multi", {})
        self.status_label.setText(
            t(
                "msg_queue_summary_bar",
                done=done_count,
                total=total,
                pct=(done_count / total * 100.0) if total > 0 else 0.0,
                active=len(active_list),
                queue_eta=self._last_queue_eta_str,
            )
        )
        for i, lbl in enumerate(self.active_slot_labels):
            if i < len(active_list):
                info = active_list[i]
                lbl.setText(
                    t(
                        "msg_active_video_line",
                        num=info["num"],
                        name=info["name"],
                        status=info["status"],
                        item_eta=info["eta"],
                    )
                )
                lbl.setVisible(True)
            else:
                lbl.clear()
                lbl.setVisible(False)

        if total > 0:
            self.overall_progress.setValue(int(pct_overall))

    def retranslate_ui(self):
        if self.mode == "mp4":
            self.settings_group.setTitle(t("group_mp4"))
            self.start_btn.setText(t("btn_start_mp4"))
        elif self.mode == "mkv":
            self.settings_group.setTitle(t("group_mkv"))
            self.start_btn.setText(t("btn_start_mkv"))
        else:
            self.settings_group.setTitle(t("group_mosaic"))
            self.start_btn.setText(t("btn_start_mosaic"))

        self.grid_lbl.setText(t("lbl_grid"))

        current_idx = self.grid_combo.currentIndex()
        self.grid_combo.blockSignals(True)
        for i in range(self.grid_combo.count()):
            data = self.grid_combo.itemData(i)
            if isinstance(data, tuple):
                r, c = data
                is_def = any(pr == r and pc == c and pd for pr, pc, pd in GRID_PRESETS)
                key = "grid_item_default" if is_def else "grid_item"
                self.grid_combo.setItemText(i, t(key, r=r, c=c, n=r * c))
            elif data == "custom":
                self.grid_combo.setItemText(i, t("grid_custom"))
        if 0 <= current_idx < self.grid_combo.count():
            self.grid_combo.setCurrentIndex(current_idx)
        self.grid_combo.blockSignals(False)

        if self.mode == "mosaic_only":
            self.col_lbl.setText(t("lbl_cols"))
            self.cols_spin.setToolTip(t("tip_cols"))
            self.row_lbl.setText(t("lbl_rows"))
            self.rows_spin.setToolTip(t("tip_rows"))
            self.fmt_jpg_cb.setText(t("cb_jpg"))
            self.fmt_jpg_cb.setToolTip(t("tip_jpg"))
            self.fmt_png_cb.setText(t("cb_png"))
            self.fmt_png_cb.setToolTip(t("tip_png"))
            self.conflict_overwrite_cb.setText(t("cb_overwrite"))
            self.conflict_overwrite_cb.setToolTip(t("tip_overwrite"))
            self.conflict_number_cb.setText(t("cb_number"))
            self.conflict_number_cb.setToolTip(t("tip_number"))
        else:
            self.compression_lbl.setText(t("lbl_compression"))
            self.compression_combo.setToolTip(t("tip_compression"))
            c_idx = self.compression_combo.currentIndex()
            self.compression_combo.blockSignals(True)
            for i in range(self.compression_combo.count()):
                d = self.compression_combo.itemData(i)
                self.compression_combo.setItemText(i, t(f"comp_{d}"))
            if 0 <= c_idx < self.compression_combo.count():
                self.compression_combo.setCurrentIndex(c_idx)
            self.compression_combo.blockSignals(False)

            self.codec_lbl.setText(t("lbl_codec"))
            self.codec_combo.setToolTip(t("tip_codec"))
            cd_idx = self.codec_combo.currentIndex()
            self.codec_combo.blockSignals(True)
            for i in range(self.codec_combo.count()):
                d = self.codec_combo.itemData(i)
                self.codec_combo.setItemText(i, t(f"codec_{d}"))
            if 0 <= cd_idx < self.codec_combo.count():
                self.codec_combo.setCurrentIndex(cd_idx)
            self.codec_combo.blockSignals(False)

            self.resolution_lbl.setText(t("lbl_resolution"))
            self.resolution_combo.setToolTip(t("tip_resolution"))
            r_idx = self.resolution_combo.currentIndex()
            self.resolution_combo.blockSignals(True)
            for i in range(self.resolution_combo.count()):
                d = self.resolution_combo.itemData(i)
                self.resolution_combo.setItemText(i, t(f"res_{d}"))
            if 0 <= r_idx < self.resolution_combo.count():
                self.resolution_combo.setCurrentIndex(r_idx)
            self.resolution_combo.blockSignals(False)

            self.save_jpg_cb.setText(t("cb_save_jpg"))
            self.save_jpg_cb.setToolTip(t("tip_save_jpg"))
            self.guide_btn.setText(t("btn_options_guide"))
            self.guide_btn.setToolTip(t("tip_options_guide"))

        self._update_output_dir_btn_text()

        self.add_files_btn.setText(t("btn_add_files"))
        self.add_folder_btn.setText(t("btn_add_folder"))
        self.pause_btn.setText(t("btn_resume") if self.is_paused else t("btn_pause"))
        self.skip_btn.setText(t("btn_skip"))
        self.skip_btn.setToolTip(t("tip_skip"))
        self.cancel_btn.setText(t("btn_cancel"))
        self.remove_btn.setText(t("btn_remove"))
        self.remove_btn.setToolTip(t("tip_remove"))
        self.clear_btn.setText(t("btn_clear"))

        self.table.setHorizontalHeaderLabels([
            t("col_status"), t("col_filename"), t("col_duration"),
            t("col_resolution"), t("col_size"), t("col_progress")
        ])

        for item in self.queue:
            row = item.get("row", -1)
            if 0 <= row < self.table.rowCount():
                status_item = self.table.item(row, 0)
                if status_item:
                    st = item.get("status", "pending")
                    if st == "processing" and item.get("eta"):
                        status_item.setText(t("status_processing_eta", eta=item["eta"]))
                    else:
                        status_item.setText(t(_STATUS_TEXT_KEY.get(st, "status_pending")))
                    if st == "skipped":
                        status_item.setToolTip(t("tip_skipped"))

        state, kw = self._status_state
        if state == "progress_multi" and self.active_progress:
            self._refresh_active_status_ui()
        else:
            self._set_status(state, **kw)

    def show_options_guide(self):
        dlg = ConversionGuideDialog(self)
        dlg.exec()

    def on_compression_changed(self, _index):
        prev_val = getattr(self, "compression_level", "balanced")
        new_val = self.compression_combo.currentData() or "balanced"
        self.compression_level = new_val
        self._tab_settings.setValue(f"{self.mode}_compression", new_val)
        self._tab_settings.sync()
        if new_val in ("strong", "max") and prev_val not in ("strong", "max"):
            show_dismissible_warning(self, "compression_high", t("warn_comp_title"), t("warn_comp_body"))

    def on_codec_changed(self, _index):
        prev_val = getattr(self, "video_codec", "h264")
        new_val = self.codec_combo.currentData() or "h264"
        self.video_codec = new_val
        self._tab_settings.setValue(f"{self.mode}_codec", new_val)
        self._tab_settings.sync()
        if new_val == "h265" and prev_val != "h265":
            show_dismissible_warning(self, "codec_h265", t("warn_h265_title"), t("warn_h265_body"))

    def on_resolution_changed(self, _index):
        prev_val = getattr(self, "max_resolution", "original")
        new_val = self.resolution_combo.currentData() or "original"
        self.max_resolution = new_val
        self._tab_settings.setValue(f"{self.mode}_resolution", new_val)
        self._tab_settings.sync()
        if new_val in ("1080p", "720p") and prev_val == "original":
            show_dismissible_warning(self, "resolution_downscale", t("warn_res_title"), t("warn_res_body"))

    def on_grid_preset_changed(self, _text):
        data = self.grid_combo.currentData()
        if isinstance(data, tuple) and hasattr(self, 'rows_spin') and hasattr(self, 'cols_spin'):
            r, c = data
            self.rows_spin.blockSignals(True)
            self.cols_spin.blockSignals(True)
            self.rows_spin.setValue(r)
            self.cols_spin.setValue(c)
            self.rows_spin.blockSignals(False)
            self.cols_spin.blockSignals(False)

    def on_spin_changed(self):
        if hasattr(self, 'rows_spin') and hasattr(self, 'cols_spin'):
            r = self.rows_spin.value()
            c = self.cols_spin.value()
            found = False
            for i in range(self.grid_combo.count()):
                if self.grid_combo.itemData(i) == (r, c):
                    self.grid_combo.blockSignals(True)
                    self.grid_combo.setCurrentIndex(i)
                    self.grid_combo.blockSignals(False)
                    found = True
                    break
            if not found:
                for i in range(self.grid_combo.count()):
                    if self.grid_combo.itemData(i) == "custom":
                        self.grid_combo.blockSignals(True)
                        self.grid_combo.setCurrentIndex(i)
                        self.grid_combo.blockSignals(False)
                        break

    def get_grid_dimensions(self):
        if self.mode == "mosaic_only" and hasattr(self, 'rows_spin') and hasattr(self, 'cols_spin'):
            return self.rows_spin.value(), self.cols_spin.value()
        data = self.grid_combo.currentData()
        if isinstance(data, tuple):
            return data
        text = self.grid_combo.currentText()
        try:
            grid_part = text.split("(")[0].strip()
            parts = grid_part.split("x")
            rows = int(parts[0].strip())
            cols = int(parts[1].strip())
            return rows, cols
        except Exception:
            return 6, 4

    def select_output_directory(self):
        dir_selected = QFileDialog.getExistingDirectory(self, t("dlg_select_output_dir"))
        if dir_selected:
            self.custom_mosaic_dir = dir_selected
        else:
            self.custom_mosaic_dir = None
        self._update_output_dir_btn_text()

    def remove_selected_videos(self):
        selected_indexes = self.table.selectedIndexes()
        if not selected_indexes:
            return

        selected_rows = sorted(list(set(idx.row() for idx in selected_indexes)), reverse=True)
        is_running = self.worker and self.worker.isRunning()
        removed_count = 0

        for row in selected_rows:
            if row < self.table.rowCount():
                name_item = self.table.item(row, 1)
                file_path = name_item.toolTip() if name_item else None
                
                target_item = None
                for q_item in self.queue:
                    if q_item.get("path") == file_path or q_item.get("row") == row:
                        target_item = q_item
                        break
                        
                if is_running and target_item and target_item.get("status") == "processing":
                    continue
                    
                if target_item:
                    self.queue.remove(target_item)
                self.table.removeRow(row)
                removed_count += 1

        # Reindexa as linhas remanescentes para manter sincronismo com a tabela
        for r in range(self.table.rowCount()):
            name_item = self.table.item(r, 1)
            if name_item:
                p = name_item.toolTip()
                for q_item in self.queue:
                    if q_item["path"] == p:
                        q_item["row"] = r
                        break

        if removed_count > 0:
            self._set_status("removed", count=removed_count)
            total = len(self.queue)
            completed_count = sum(1 for i in self.queue if i["status"] in ("done", "error", "cancelled", "skipped"))
            if total > 0:
                self.overall_progress.setValue(int((completed_count / total) * 100))
            else:
                self.overall_progress.setValue(0)

    def table_key_press_event(self, event):
        if event.key() == Qt.Key_Delete:
            self.remove_selected_videos()
        else:
            QTableWidget.keyPressEvent(self.table, event)

    def show_context_menu(self, pos):
        selected_rows = list(set(idx.row() for idx in self.table.selectedIndexes()))
        if not selected_rows:
            return

        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #1E1E2E;
                color: #CDD6F4;
                border: 1px solid #45475A;
                border-radius: 6px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 18px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #89B4FA;
                color: #11111B;
                font-weight: bold;
            }
        """)

        remove_action = menu.addAction(t("ctx_remove"))
        remove_action.triggered.connect(self.remove_selected_videos)

        if len(selected_rows) == 1:
            row = selected_rows[0]
            name_item = self.table.item(row, 1)
            if name_item:
                file_path = name_item.toolTip()
                if file_path and os.path.exists(file_path):
                    open_folder_action = menu.addAction(t("ctx_open_folder"))
                    def _open():
                        try:
                            folder = os.path.dirname(os.path.abspath(file_path))
                            os.startfile(folder)
                        except Exception as e:
                            print(f"Erro ao abrir pasta: {e}")
                    open_folder_action.triggered.connect(_open)

        menu.exec(self.table.viewport().mapToGlobal(pos))

    def add_video_files(self, file_paths):
        existing_paths = {item["path"] for item in self.queue}
        new_paths = []
        for p in file_paths:
            abs_p = os.path.abspath(p)
            if abs_p not in existing_paths and abs_p not in new_paths:
                if abs_p.lower().endswith(SUPPORTED_EXTENSIONS) and os.path.isfile(abs_p):
                    new_paths.append(abs_p)

        if not new_paths:
            return

        total_files = len(new_paths)
        if total_files == 1:
            self.add_video_file(new_paths[0])
            self._set_status("added_one")
            return

        progress = QProgressDialog(
            t("dlg_loading_init"),
            t("btn_cancel_plain"),
            0,
            total_files,
            self
        )
        progress.setWindowTitle(t("dlg_loading_title"))
        progress.setWindowModality(Qt.WindowModal)
        progress.setMinimumDuration(0)
        progress.setValue(0)
        progress.setStyleSheet("""
            QProgressDialog {
                background-color: #1E1E2E;
                color: #CDD6F4;
                border: 1px solid #45475A;
                border-radius: 8px;
            }
            QLabel {
                color: #CDD6F4;
                font-size: 13px;
                padding: 6px;
            }
            QPushButton {
                background-color: #F38BA8;
                color: #11111B;
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #EBA0AC;
            }
            QProgressBar {
                border: 1px solid #45475A;
                border-radius: 6px;
                text-align: center;
                background-color: #313244;
                color: #11111B;
                font-weight: bold;
                height: 18px;
            }
            QProgressBar::chunk {
                background-color: #89B4FA;
                border-radius: 5px;
            }
        """)

        added_count = 0
        for i, file_path in enumerate(new_paths):
            if progress.wasCanceled():
                break

            fname = os.path.basename(file_path)
            disp_name = fname if len(fname) <= 35 else fname[:32] + "..."
            progress.setLabelText(
                t("dlg_loading_label", curr=i + 1, total=total_files, pct=int(((i + 1) / total_files) * 100), name=disp_name)
            )
            progress.setValue(i + 1)
            QApplication.processEvents()

            self.add_video_file(file_path)
            added_count += 1
            QApplication.processEvents()

        progress.close()
        self._set_status("added_many", count=added_count)

    def add_files_dialog(self):
        ext_filter = f"{t('dlg_videos_filter')} (*" + " *".join(SUPPORTED_EXTENSIONS) + ")"
        files, _ = QFileDialog.getOpenFileNames(self, t("dlg_select_videos"), "", ext_filter)
        if files:
            self.add_video_files(files)

    def add_folder_dialog(self):
        folder = QFileDialog.getExistingDirectory(self, t("dlg_select_folder"))
        if folder:
            found = []
            for root, _, files in os.walk(folder):
                for f in sorted(files):
                    if f.lower().endswith(SUPPORTED_EXTENSIONS):
                        found.append(os.path.join(root, f))
            if found:
                self.add_video_files(found)
            else:
                QMessageBox.information(self, t("msg_no_videos_title"), t("msg_no_videos_body"))

    def add_video_file(self, video_path):
        video_path = os.path.abspath(video_path)
        for item in self.queue:
            if item["path"] == video_path:
                return

        row = self.table.rowCount()
        self.table.insertRow(row)

        status_item = QTableWidgetItem(t("status_pending"))
        status_item.setForeground(QColor("#F9E2AF"))
        self.table.setItem(row, 0, status_item)

        name_item = QTableWidgetItem(os.path.basename(video_path))
        name_item.setToolTip(video_path)
        self.table.setItem(row, 1, name_item)

        meta = probe_video(video_path)
        
        dur_item = QTableWidgetItem(format_seconds(meta["duration"]))
        self.table.setItem(row, 2, dur_item)

        res_item = QTableWidgetItem(f'{meta["width"]}x{meta["height"]}')
        self.table.setItem(row, 3, res_item)

        size_item = QTableWidgetItem(format_bytes(meta["size"]))
        self.table.setItem(row, 4, size_item)

        pbar = QProgressBar()
        pbar.setValue(0)
        pbar.setFixedHeight(18)
        pbar.setTextVisible(True)
        pbar.setStyleSheet("QProgressBar { color: #11111B; font-weight: bold; }")
        self.table.setCellWidget(row, 5, pbar)

        self.queue.append({
            "path": video_path,
            "status": "pending",
            "row": row,
            "duration": float(meta.get("duration", 0) or 0)
        })

    def start_queue(self):
        if not check_ffmpeg_installed():
            if self.main_window:
                self.main_window.check_ffmpeg()
            return

        pending_items = [item for item in self.queue if item["status"] in ("pending", "error", "cancelled", "skipped")]
        if not pending_items:
            QMessageBox.information(self, t("msg_empty_queue_title"), t("msg_empty_queue_body"))
            return

        rows, cols = self.get_grid_dimensions()

        speed_mode = self.main_window.speed_mode if self.main_window else "normal"
        use_gpu = self.main_window.use_gpu if self.main_window else False
        hw_encoders = self.main_window.detected_gpu_encoders if self.main_window else {"h264": None, "h265": None}

        if self.mode == "mosaic_only":
            img_format = "png" if self.fmt_png_cb.isChecked() else "jpg"
            on_conflict = "number" if self.conflict_number_cb.isChecked() else "overwrite"
            settings = {
                "mode": "mosaic_only",
                "rows": rows,
                "cols": cols,
                "image_format": img_format,
                "on_conflict": on_conflict,
                "mosaic_dir": self.custom_mosaic_dir,
                "quality": 95,
                "speed_mode": speed_mode,
                "use_gpu": False,
                "hw_encoders": {"h264": None, "h265": None}
            }
        else:
            settings = {
                "mode": self.mode,
                "rows": rows,
                "cols": cols,
                "compression_level": self.compression_level,
                "video_codec": self.video_codec,
                "max_resolution": self.max_resolution,
                "save_mosaic": self.save_jpg_cb.isChecked(),
                "mosaic_dir": self.custom_mosaic_dir,
                "speed_mode": speed_mode,
                "use_gpu": use_gpu,
                "hw_encoders": dict(hw_encoders)
            }

        self.worker = WorkerThread(pending_items, settings)
        self.worker.item_started.connect(self.on_item_started)
        self.worker.item_progress.connect(self.on_item_progress)
        self.worker.item_finished.connect(self.on_item_finished)
        self.worker.queue_completed.connect(self.on_queue_completed)

        self.worker.start()

        self.start_btn.setEnabled(False)
        self.pause_btn.setEnabled(True)
        self.skip_btn.setEnabled(True)
        self.cancel_btn.setEnabled(True)
        self.add_files_btn.setEnabled(False)
        self.add_folder_btn.setEnabled(False)
        self.remove_btn.setEnabled(False)
        self.clear_btn.setEnabled(False)
        self._clear_active_slot_labels()
        self._total_run_items = len(pending_items)
        self._last_queue_eta_str = "00:00"
        self._set_status("processing_bg")

    def toggle_pause(self):
        if not self.worker:
            return
        if self.is_paused:
            self.worker.resume()
            self.is_paused = False
            self.pause_btn.setText(t("btn_pause"))
            self._set_status("resumed")
        else:
            self.worker.pause()
            self.is_paused = True
            self.pause_btn.setText(t("btn_resume"))
            self._set_status("paused")

    def skip_current_video(self):
        if self.worker:
            self._set_status("skipping")
            self.worker.skip_current()

    def cancel_queue(self):
        if self.worker:
            self._set_status("cancelling")
            self.skip_btn.setEnabled(False)
            self.worker.cancel()

    def clear_queue(self):
        self.table.setRowCount(0)
        self.queue.clear()
        self._clear_active_slot_labels()
        self.overall_progress.setValue(0)
        self._set_status("cleared")

    @Slot(str)
    def on_item_started(self, file_path):
        for item in self.queue:
            if item["path"] == file_path:
                item["status"] = "processing"
                item.pop("eta", None)
                row = item["row"]
                status_item = self.table.item(row, 0)
                status_item.setText(t("status_processing"))
                status_item.setForeground(QColor("#89B4FA"))
                break

    @Slot(str, int, str, int, int, int, int)
    def on_item_progress(self, file_path, pct, status_text, item_eta_sec, total_queue_eta_sec, item_index, total_items):
        for item in self.queue:
            if item["path"] == file_path:
                row = item["row"]
                pbar = self.table.cellWidget(row, 5)
                if pbar:
                    pbar.setValue(pct)
                    
                status_item = self.table.item(row, 0)
                item_eta_str = format_seconds(item_eta_sec)
                item["eta"] = item_eta_str
                if status_item:
                    status_item.setText(t("status_processing_eta", eta=item_eta_str))
                
                self._last_queue_eta_str = format_seconds(total_queue_eta_sec)
                self._total_run_items = total_items
                filename = os.path.basename(file_path)
                disp_name = filename if len(filename) <= 34 else filename[:31] + "..."
                
                self.active_progress[file_path] = {
                    "num": item_index,
                    "name": disp_name,
                    "status": status_text,
                    "pct": pct,
                    "eta": item_eta_str,
                }
                self._refresh_active_status_ui()
                break

    @Slot(str, bool, str)
    def on_item_finished(self, file_path, success, message):
        finished_key = None
        for k in list(self.active_progress.keys()):
            if k == file_path or os.path.splitext(k)[0] == os.path.splitext(file_path)[0]:
                finished_key = k
                break
        if finished_key is not None:
            self.active_progress.pop(finished_key, None)

        for item in self.queue:
            if item["path"] == file_path or os.path.splitext(item["path"])[0] == os.path.splitext(file_path)[0]:
                row = item["row"]
                status_item = self.table.item(row, 0)
                pbar = self.table.cellWidget(row, 5)
                item.pop("eta", None)
                
                if success:
                    item["status"] = "done"
                    status_item.setText(t("status_done"))
                    status_item.setForeground(QColor("#A6E3A1"))
                    if message:
                        status_item.setToolTip(message)
                    if pbar:
                        pbar.setValue(100)
                elif "⏭️" in message or "Pulado" in message:
                    item["status"] = "skipped"
                    status_item.setText(t("status_skipped"))
                    status_item.setForeground(QColor("#FAB387"))
                    status_item.setToolTip(t("tip_skipped"))
                elif message in ("__CANCELLED__", t("status_cancelled")):
                    item["status"] = "cancelled"
                    status_item.setText(t("status_cancelled"))
                    status_item.setForeground(QColor("#FAB387"))
                    status_item.setToolTip(t("err_cancelled"))
                else:
                    item["status"] = "error"
                    status_item.setText(t("status_error"))
                    status_item.setForeground(QColor("#F38BA8"))
                    status_item.setToolTip(message)
                break
                
        if self.active_progress:
            self._refresh_active_status_ui()
        else:
            for lbl in self.active_slot_labels:
                lbl.clear()
                lbl.setVisible(False)
            completed_count = sum(1 for i in self.queue if i["status"] in ("done", "error", "cancelled", "skipped"))
            total = len(self.queue)
            if total > 0:
                self.overall_progress.setValue(int((completed_count / total) * 100))

    @Slot(dict)
    def on_queue_completed(self, summary_data):
        self._clear_active_slot_labels()
        self.start_btn.setEnabled(True)
        self.pause_btn.setEnabled(False)
        self.pause_btn.setText(t("btn_pause"))
        self.skip_btn.setEnabled(False)
        self.cancel_btn.setEnabled(False)
        self.add_files_btn.setEnabled(True)
        self.add_folder_btn.setEnabled(True)
        self.remove_btn.setEnabled(True)
        self.clear_btn.setEnabled(True)
        self.is_paused = False
        
        mode = summary_data.get("mode", self.mode)
        total_items = summary_data.get("total_items", 0)
        success_count = summary_data.get("success_count", 0)
        error_count = summary_data.get("error_count", 0)
        elapsed_sec = summary_data.get("total_elapsed_sec", 0)
        init_bytes = summary_data.get("total_initial_bytes", 0)
        final_bytes = summary_data.get("total_final_bytes", 0)
        error_list = summary_data.get("error_list", [])
        
        elapsed_str = format_seconds(elapsed_sec)
        
        if mode == "mosaic_only":
            self._set_status("done_mosaic", ok=success_count, total=total_items)
            
            report_lines = [
                t("summary_mosaic_header"),
                t("summary_mosaic_total", total=total_items),
                t("summary_mosaic_ok", ok=success_count),
                t("summary_errors", err=error_count),
                t("summary_elapsed", elapsed=elapsed_str)
            ]
        else:
            fmt_name = mode.upper()
            self._set_status("done_convert", ok=success_count, total=total_items, fmt=fmt_name)
            
            diff_bytes = init_bytes - final_bytes
            if init_bytes > 0 and final_bytes > 0:
                if diff_bytes > 0:
                    pct_saved = (diff_bytes / init_bytes) * 100
                    space_info = t("summary_space_saved", diff=format_bytes(diff_bytes), pct=pct_saved)
                elif diff_bytes < 0:
                    inc_bytes = abs(diff_bytes)
                    pct_inc = (inc_bytes / init_bytes) * 100
                    space_info = t("summary_space_inc", diff=format_bytes(inc_bytes), pct=pct_inc, fmt=fmt_name)
                else:
                    space_info = t("summary_space_same")
            else:
                space_info = t("summary_space_na")

            report_lines = [
                t("summary_conv_header", fmt=fmt_name),
                t("summary_conv_total", total=total_items),
                t("summary_conv_ok", ok=success_count),
                t("summary_errors", err=error_count),
                t("summary_elapsed", elapsed=elapsed_str),
                t("summary_space_header"),
                t("summary_space_init", size=format_bytes(init_bytes)),
                t("summary_space_final", size=format_bytes(final_bytes)),
                f"• {space_info}\n"
            ]

        was_cancelled = bool(summary_data.get("was_cancelled", False))
        should_run_post = bool(
            self.main_window
            and not was_cancelled
            and self.main_window.get_when_done_action() != "none"
            and not self.main_window.has_running_tabs(exclude_tab=self)
        )

        summary_text = "\n".join(report_lines)
        dialog = QueueSummaryDialog(self, summary_text, error_list)
        if should_run_post:
            self._last_summary_dialog = dialog
            dialog.show()
            QApplication.processEvents()
            self.main_window.trigger_post_completion_action_if_ready(self, was_cancelled=was_cancelled)
        else:
            dialog.exec()

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        found = []
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if os.path.isfile(file_path):
                if file_path.lower().endswith(SUPPORTED_EXTENSIONS):
                    found.append(file_path)
            elif os.path.isdir(file_path):
                for root, _, files in os.walk(file_path):
                    for f in sorted(files):
                        if f.lower().endswith(SUPPORTED_EXTENSIONS):
                            found.append(os.path.join(root, f))
        if found:
            self.add_video_files(found)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        load_saved_language()
        self.flag_paths = ensure_flag_icons()
        self._app_settings = QSettings("MosaicoThumbnailPro", "MosaicoThumbnailPro")

        saved_speed = str(self._app_settings.value("speed_mode", "normal") or "normal").lower()
        self.speed_mode = saved_speed if saved_speed in ("normal", "fast", "turbo") else "normal"
        saved_gpu = self._app_settings.value("use_gpu", False, type=bool)
        self.use_gpu = bool(saved_gpu) if self.speed_mode in ("fast", "turbo") else False

        self.gpu_detection_done = False
        self.detected_gpu_encoders = {"h264": None, "h265": None}
        self.detected_gpu_encoder = None
        self.gpu_thread = None
        self.gpu_monitor_thread = None
        self._last_gpu_stats = None

        self.resize(1180, 780)
        self.setMinimumSize(960, 640)
        
        self.setStyleSheet(get_app_stylesheet())
        
        icon_path = get_resource_path("icon.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
            
        self.init_ui()
        self.check_ffmpeg()
        if check_ffmpeg_installed():
            self.start_gpu_detection()
        self.start_gpu_monitor()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 12, 15, 12)
        main_layout.setSpacing(10)

        # Cabeçalho Superior Elegante
        top_card = QFrame()
        top_card.setObjectName("card")
        top_layout = QHBoxLayout(top_card)
        top_layout.setContentsMargins(15, 10, 15, 10)
        
        self.title_label = QLabel("🎬 MOSAICO THUMBNAIL PRO")
        title_font = QFont("Segoe UI", 16, QFont.Bold)
        self.title_label.setFont(title_font)
        self.title_label.setStyleSheet("color: #89B4FA;")
        
        self.sub_label = QLabel()
        self.sub_label.setStyleSheet("color: #A6ADC8; font-size: 12px;")
        self.sub_label.setWordWrap(True)
        
        title_vbox = QVBoxLayout()
        title_vbox.addWidget(self.title_label)
        title_vbox.addWidget(self.sub_label)
        
        top_layout.addLayout(title_vbox, 1)
        top_layout.addSpacing(12)

        # Controles de Velocidade (Normal / Rápido / Turbo) e GPU
        perf_container = QWidget()
        perf_container.setStyleSheet("background-color: transparent;")
        perf_layout = QHBoxLayout(perf_container)
        perf_layout.setContentsMargins(0, 0, 0, 0)
        perf_layout.setSpacing(8)

        self.speed_lbl = QLabel()
        self.speed_lbl.setStyleSheet("color: #A6ADC8; font-weight: 600; font-size: 12px;")
        perf_layout.addWidget(self.speed_lbl)

        self.speed_combo = QComboBox()
        self.speed_combo.addItem("", "normal")
        self.speed_combo.addItem("", "fast")
        self.speed_combo.addItem("", "turbo")
        idx = self.speed_combo.findData(self.speed_mode)
        self.speed_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.speed_combo.currentIndexChanged.connect(self.on_speed_mode_changed)
        perf_layout.addWidget(self.speed_combo)

        self.gpu_cb = QCheckBox()
        self.gpu_cb.setChecked(self.use_gpu)
        self.gpu_cb.setEnabled(self.speed_mode in ("fast", "turbo"))
        self.gpu_cb.toggled.connect(self.on_gpu_toggled)
        perf_layout.addWidget(self.gpu_cb)

        top_layout.addWidget(perf_container, 0, Qt.AlignTop | Qt.AlignRight)
        top_layout.addSpacing(10)

        # Seletor de idioma com bandeira no topo direito
        self.lang_btn = QToolButton()
        self.lang_btn.setText("▾")
        self.lang_btn.setIconSize(QSize(28, 20))
        self.lang_btn.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.lang_btn.setCursor(Qt.PointingHandCursor)
        self.lang_btn.setStyleSheet("""
            QToolButton {
                background-color: #313244;
                color: #CDD6F4;
                border: 1px solid #45475A;
                border-radius: 6px;
                padding: 5px 10px;
                font-size: 12px;
                font-weight: bold;
            }
            QToolButton:hover {
                background-color: #45475A;
                border-color: #89B4FA;
            }
            QToolButton:pressed {
                background-color: #585B70;
            }
        """)
        self.lang_btn.clicked.connect(self.show_language_menu)
        top_layout.addWidget(self.lang_btn, 0, Qt.AlignTop | Qt.AlignRight)

        main_layout.addWidget(top_card)

        # Abas Principais (Estilo oCam / Ferramentas Profissionais)
        self.tab_widget = QTabWidget()
        
        self.tab_mp4 = QueueTabWidget(mode="mp4", main_window=self)
        self.tab_mkv = QueueTabWidget(mode="mkv", main_window=self)
        self.tab_mosaic = QueueTabWidget(mode="mosaic_only", main_window=self)

        self.tab_widget.addTab(self.tab_mp4, "")
        self.tab_widget.addTab(self.tab_mkv, "")
        self.tab_widget.addTab(self.tab_mosaic, "")

        main_layout.addWidget(self.tab_widget)

        # Rodapé: Monitor térmico da GPU (esquerda) + "Quando terminar:" estilo HandBrake (direita)
        footer_layout = QHBoxLayout()
        footer_layout.setContentsMargins(4, 2, 4, 0)

        self.gpu_temp_lbl = QLabel()
        self.gpu_temp_lbl.setStyleSheet("color: #A6E3A1; font-weight: 600; font-size: 12px;")
        self.gpu_temp_lbl.setVisible(False)
        footer_layout.addWidget(self.gpu_temp_lbl)

        footer_layout.addStretch()

        self.when_done_lbl = QLabel()
        self.when_done_lbl.setStyleSheet("color: #A6ADC8; font-weight: 600; font-size: 12px;")
        footer_layout.addWidget(self.when_done_lbl)

        self.when_done_combo = QComboBox()
        self.when_done_combo.addItem("", "none")
        self.when_done_combo.addItem("", "shutdown")
        self.when_done_combo.addItem("", "sleep")
        self.when_done_combo.addItem("", "hibernate")
        self.when_done_combo.addItem("", "lock")
        self.when_done_combo.addItem("", "close_app")
        # Sempre inicia em "Não fazer nada" para evitar desligamentos acidentais
        self.when_done_combo.setCurrentIndex(0)
        footer_layout.addWidget(self.when_done_combo)

        main_layout.addLayout(footer_layout)

        self.retranslate_ui()

    def get_when_done_action(self):
        return self.when_done_combo.currentData() or "none"

    def has_running_tabs(self, exclude_tab=None):
        for tab in (self.tab_mp4, self.tab_mkv, self.tab_mosaic):
            if tab is exclude_tab:
                continue
            if tab.worker and tab.worker.isRunning():
                return True
        return False

    def trigger_post_completion_action_if_ready(self, finished_tab, was_cancelled=False):
        action = self.get_when_done_action()
        if was_cancelled or action == "none" or self.has_running_tabs(exclude_tab=finished_tab):
            return False

        action_label = self.when_done_combo.currentText()
        self.when_done_combo.setCurrentIndex(0)

        dlg = PostActionCountdownDialog(self, action_label, countdown_seconds=30)
        accepted = dlg.exec() == QDialog.Accepted
        if accepted:
            if action == "close_app":
                QApplication.quit()
            else:
                execute_system_post_action(action)
        else:
            finished_tab.status_label.setText(t("msg_post_action_cancelled"))
        return True

    def start_gpu_monitor(self):
        if self.gpu_monitor_thread and self.gpu_monitor_thread.isRunning():
            return
        self.gpu_monitor_thread = GpuMonitorThread(self)
        self.gpu_monitor_thread.stats_signal.connect(self.on_gpu_stats_updated)
        self.gpu_monitor_thread.start()

    @Slot(object)
    def on_gpu_stats_updated(self, stats):
        self._last_gpu_stats = stats
        if not stats:
            self.gpu_temp_lbl.setVisible(False)
            return
        temp_c = stats.get("temp_c", 0)
        enc_pct = stats.get("enc_pct", 0)
        if temp_c >= 80:
            self.gpu_temp_lbl.setText(t("gpu_monitor_thermal", temp=temp_c, enc=enc_pct))
            self.gpu_temp_lbl.setStyleSheet("color: #F38BA8; font-weight: bold; font-size: 12px;")
        elif temp_c >= 75:
            self.gpu_temp_lbl.setText(t("gpu_monitor_label", temp=temp_c, enc=enc_pct))
            self.gpu_temp_lbl.setStyleSheet("color: #F9E2AF; font-weight: 600; font-size: 12px;")
        else:
            self.gpu_temp_lbl.setText(t("gpu_monitor_label", temp=temp_c, enc=enc_pct))
            self.gpu_temp_lbl.setStyleSheet("color: #A6E3A1; font-weight: 600; font-size: 12px;")
        self.gpu_temp_lbl.setVisible(True)

    def start_gpu_detection(self):
        if self.gpu_thread and self.gpu_thread.isRunning():
            return
        self.gpu_detection_done = False
        self.gpu_thread = GpuDetectorThread(self)
        self.gpu_thread.detected_signal.connect(self.on_gpu_detected)
        self.gpu_thread.start()

    @Slot(object)
    def on_gpu_detected(self, encoders_info):
        self.gpu_detection_done = True
        if isinstance(encoders_info, dict):
            self.detected_gpu_encoders = {
                "h264": encoders_info.get("h264"),
                "h265": encoders_info.get("h265"),
            }
        else:
            self.detected_gpu_encoders = {"h264": encoders_info, "h265": None}
        self.detected_gpu_encoder = self.detected_gpu_encoders.get("h264") or self.detected_gpu_encoders.get("h265")
        if not self.detected_gpu_encoder:
            self.use_gpu = False
            self._app_settings.setValue("use_gpu", False)
            self._app_settings.sync()
            self.gpu_cb.blockSignals(True)
            self.gpu_cb.setChecked(False)
            self.gpu_cb.blockSignals(False)
        self._update_gpu_checkbox_state()
        self._broadcast_performance_settings(notify=False)

    def _current_speed_label(self):
        mapping = {
            "normal": t("speed_normal"),
            "fast": t("speed_fast"),
            "turbo": t("speed_turbo"),
        }
        return mapping.get(self.speed_mode, t("speed_normal"))

    def _update_gpu_checkbox_state(self):
        self.gpu_cb.setText(t("cb_use_gpu"))
        if self.speed_mode == "normal":
            self.gpu_cb.setEnabled(False)
            self.gpu_cb.setToolTip(t("tip_gpu_normal_disabled"))
        elif not self.gpu_detection_done:
            self.gpu_cb.setEnabled(True)
            self.gpu_cb.setToolTip(t("tip_gpu_detecting"))
        elif self.detected_gpu_encoder:
            supported_codecs = []
            if self.detected_gpu_encoders.get("h264"):
                supported_codecs.append("H.264")
            if self.detected_gpu_encoders.get("h265"):
                supported_codecs.append("H.265")
            gpu_name = get_hardware_encoder_display_name(self.detected_gpu_encoder)
            if supported_codecs:
                gpu_name = f"{gpu_name} ({' / '.join(supported_codecs)})"
            self.gpu_cb.setEnabled(True)
            self.gpu_cb.setToolTip(t("tip_gpu_available", gpu=gpu_name))
        else:
            self.gpu_cb.setEnabled(False)
            self.gpu_cb.setToolTip(t("tip_gpu_unavailable"))

    def on_speed_mode_changed(self, _index):
        prev_mode = self.speed_mode
        new_mode = self.speed_combo.currentData() or "normal"
        self.speed_mode = new_mode
        self._app_settings.setValue("speed_mode", new_mode)
        self._app_settings.sync()

        if new_mode == "normal":
            self.use_gpu = False
            self._app_settings.setValue("use_gpu", False)
            self._app_settings.sync()
            self.gpu_cb.blockSignals(True)
            self.gpu_cb.setChecked(False)
            self.gpu_cb.blockSignals(False)
            self._update_gpu_checkbox_state()
        else:
            self._update_gpu_checkbox_state()
            if prev_mode == "normal":
                show_dismissible_warning(
                    self, "speed_mode",
                    t("warn_speed_title"),
                    t("warn_speed_body")
                )

        self._broadcast_performance_settings(notify=True)

    def on_gpu_toggled(self, checked):
        self.use_gpu = bool(checked)
        self._app_settings.setValue("use_gpu", self.use_gpu)
        self._app_settings.sync()

        if self.use_gpu:
            show_dismissible_warning(
                self, "gpu_mode",
                t("warn_gpu_title"),
                t("warn_gpu_body")
            )

        self._broadcast_performance_settings(notify=True)

    def _broadcast_performance_settings(self, notify=False):
        for tab in (self.tab_mp4, self.tab_mkv, self.tab_mosaic):
            if tab.worker and tab.worker.isRunning():
                tab.worker.update_performance_settings(
                    self.speed_mode, self.use_gpu, self.detected_gpu_encoders
                )
                if notify:
                    tab.status_label.setText(t("msg_perf_next_video", mode=self._current_speed_label()))

    def _update_lang_button(self):
        curr_code = get_language()
        flag_path = self.flag_paths.get(curr_code, "")
        if flag_path and os.path.exists(flag_path):
            self.lang_btn.setIcon(QIcon(flag_path))
        curr_name = next((l["name"] for l in LANGUAGES if l["code"] == curr_code), curr_code)
        self.lang_btn.setToolTip(f"{t('lang_tooltip')}: {curr_name}")

    def show_language_menu(self):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #1E1E2E;
                color: #CDD6F4;
                border: 1px solid #45475A;
                border-radius: 8px;
                padding: 4px;
            }
            QMenu::item {
                padding: 7px 18px 7px 12px;
                border-radius: 5px;
                font-size: 13px;
            }
            QMenu::item:selected {
                background-color: #89B4FA;
                color: #11111B;
                font-weight: bold;
            }
            QMenu::indicator {
                width: 14px;
                height: 14px;
            }
        """)
        curr_code = get_language()
        action_group = QActionGroup(menu)
        action_group.setExclusive(True)

        for lang in LANGUAGES:
            code = lang["code"]
            flag_path = self.flag_paths.get(code, "")
            icon = QIcon(flag_path) if flag_path and os.path.exists(flag_path) else QIcon()
            act = QAction(icon, lang["name"], menu)
            act.setCheckable(True)
            act.setChecked(code == curr_code)
            act.triggered.connect(lambda _checked=False, c=code: self.change_language(c))
            action_group.addAction(act)
            menu.addAction(act)

        pos = self.lang_btn.mapToGlobal(QPoint(self.lang_btn.width() - menu.sizeHint().width(), self.lang_btn.height() + 4))
        menu.exec(pos)

    def change_language(self, lang_code):
        set_language(lang_code, persist=True)
        self.retranslate_ui()

    def retranslate_ui(self):
        self.setWindowTitle(t("window_title"))
        self.sub_label.setText(t("header_subtitle"))
        self._update_lang_button()

        self.speed_lbl.setText(t("lbl_speed"))
        self.speed_combo.setToolTip(t("tip_speed"))
        curr_speed_idx = self.speed_combo.currentIndex()
        self.speed_combo.blockSignals(True)
        for i in range(self.speed_combo.count()):
            data = self.speed_combo.itemData(i)
            if data == "normal":
                self.speed_combo.setItemText(i, t("speed_normal"))
            elif data == "fast":
                self.speed_combo.setItemText(i, t("speed_fast"))
            elif data == "turbo":
                self.speed_combo.setItemText(i, t("speed_turbo"))
        if 0 <= curr_speed_idx < self.speed_combo.count():
            self.speed_combo.setCurrentIndex(curr_speed_idx)
        self.speed_combo.blockSignals(False)
        self._update_gpu_checkbox_state()

        self.tab_widget.setTabText(0, t("tab_mp4"))
        self.tab_widget.setTabText(1, t("tab_mkv"))
        self.tab_widget.setTabText(2, t("tab_mosaic"))

        self.when_done_lbl.setText(t("lbl_when_done"))
        self.when_done_combo.setToolTip(t("tip_when_done"))
        wd_idx = self.when_done_combo.currentIndex()
        self.when_done_combo.blockSignals(True)
        for i in range(self.when_done_combo.count()):
            data = self.when_done_combo.itemData(i)
            self.when_done_combo.setItemText(i, t(f"when_done_{data}"))
        if 0 <= wd_idx < self.when_done_combo.count():
            self.when_done_combo.setCurrentIndex(wd_idx)
        self.when_done_combo.blockSignals(False)

        if self._last_gpu_stats:
            self.on_gpu_stats_updated(self._last_gpu_stats)

        for tab in (self.tab_mp4, self.tab_mkv, self.tab_mosaic):
            tab.retranslate_ui()

    def check_ffmpeg(self):
        if not check_ffmpeg_installed():
            if ask_yes_no(self, t("msg_ffmpeg_req_title"), t("msg_ffmpeg_req_body")):
                self.download_ffmpeg()

    def download_ffmpeg(self):
        progress = QProgressDialog(t("msg_ffmpeg_dl_label"), t("btn_cancel_plain"), 0, 100, self)
        progress.setWindowModality(Qt.WindowModal)
        progress.setAutoClose(True)
        progress.show()

        self.dl_thread = FFmpegDownloaderThread()
        self.dl_thread.progress_signal.connect(lambda p, m: (progress.setValue(p), progress.setLabelText(m)))
        
        def on_finished(success, msg):
            progress.close()
            if success:
                QMessageBox.information(self, t("msg_ffmpeg_dl_ok_title"), msg)
                self.start_gpu_detection()
            else:
                QMessageBox.critical(self, t("msg_ffmpeg_dl_fail_title"), t("msg_ffmpeg_dl_fail_body", msg=msg))

        self.dl_thread.finished_signal.connect(on_finished)
        self.dl_thread.start()

    def _stop_gpu_monitor(self):
        if self.gpu_monitor_thread and self.gpu_monitor_thread.isRunning():
            self.gpu_monitor_thread.stop()
            self.gpu_monitor_thread.wait(1000)

    def closeEvent(self, event):
        tabs_info = [
            (self.tab_mp4, t("tab_name_mp4")),
            (self.tab_mkv, t("tab_name_mkv")),
            (self.tab_mosaic, t("tab_name_mosaic")),
        ]

        # Situação 1: há processamento ativo em uma ou mais abas
        busy_tab_objs = []
        busy_tab_names = []
        for tab, name in tabs_info:
            if tab.worker and tab.worker.isRunning():
                busy_tab_objs.append(tab)
                busy_tab_names.append(name)

        if busy_tab_objs:
            remaining_count = sum(
                1 for tab in busy_tab_objs for item in tab.queue
                if item.get("status") in ("pending", "processing")
            )
            remaining_count = max(1, remaining_count)
            confirmed = ask_yes_no(
                self,
                t("msg_close_busy_title"),
                t("msg_close_busy_body", tabs=", ".join(busy_tab_names), count=remaining_count),
                yes_text=t("btn_yes_close"),
                no_text=t("btn_no_keep_processing"),
                icon=QMessageBox.Warning,
            )
            if confirmed:
                for tab in busy_tab_objs:
                    if tab.worker and tab.worker.isRunning():
                        tab.worker.cancel()
                        tab.worker.wait(2000)
                self._stop_gpu_monitor()
                event.accept()
            else:
                event.ignore()
            return

        # Situação 2: fila parada, mas ainda há vídeos pendentes não processados
        pending_tab_names = []
        pending_count = 0
        for tab, name in tabs_info:
            tab_pending = sum(1 for item in tab.queue if item.get("status") == "pending")
            if tab_pending > 0:
                pending_tab_names.append(name)
                pending_count += tab_pending

        if pending_count > 0:
            confirmed = ask_yes_no(
                self,
                t("msg_close_pending_title"),
                t("msg_close_pending_body", count=pending_count, tabs=", ".join(pending_tab_names)),
                yes_text=t("btn_yes_close"),
                no_text=t("btn_no_go_back"),
                icon=QMessageBox.Warning,
            )
            if not confirmed:
                event.ignore()
                return

        self._stop_gpu_monitor()
        event.accept()
