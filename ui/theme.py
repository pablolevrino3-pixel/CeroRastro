"""Tema visual de CeroRastro."""

APP_QSS = """
* {
    font-family: 'Segoe UI', 'Inter', sans-serif;
    font-size: 13px;
    color: #e8e8ea;
}
QMainWindow, QWidget {
    background-color: #1e1f22;
}
QFrame#Sidebar {
    background-color: #151619;
    border-right: 1px solid #2a2c30;
}
QLabel#Brand {
    color: #ffffff;
    font-size: 20px;
    font-weight: 700;
    padding: 18px 16px 4px 16px;
}
QLabel#BrandSub {
    color: #7d818a;
    font-size: 11px;
    padding: 0 16px 18px 16px;
}
QPushButton#NavButton {
    background: transparent;
    border: none;
    border-radius: 8px;
    color: #b9bcc4;
    text-align: left;
    padding: 10px 14px;
    margin: 2px 10px;
    font-size: 14px;
}
QPushButton#NavButton:hover {
    background-color: #23252a;
    color: #ffffff;
}
QPushButton#NavButton:checked {
    background-color: #00c2a8;
    color: #06231f;
    font-weight: 600;
}
QLabel#StatusBar {
    color: #6f737b;
    font-size: 11px;
    padding: 10px 16px;
}
QPushButton#AboutButton {
    background: transparent;
    border: none;
    color: #7d818a;
    text-align: left;
    padding: 6px 16px 12px 16px;
    font-size: 11px;
}
QPushButton#AboutButton:hover {
    color: #00c2a8;
}
QLabel#AboutTitle {
    color: #ffffff;
    font-size: 24px;
    font-weight: 700;
}
QLabel#AboutMuted {
    color: #8b8f98;
    font-size: 12px;
}
QLabel#AboutText {
    color: #c9ccd2;
    font-size: 13px;
}
QFrame#AboutLine {
    background-color: #2c2f34;
    border: none;
    max-height: 1px;
}
QLabel#PageTitle {
    font-size: 22px;
    font-weight: 700;
    color: #ffffff;
}
QLabel#PageSubtitle {
    color: #8b8f98;
    font-size: 12px;
}
QLineEdit {
    background-color: #26282d;
    border: 1px solid #33363c;
    border-radius: 8px;
    padding: 8px 12px;
    selection-background-color: #00c2a8;
}
QLineEdit:focus {
    border: 1px solid #00c2a8;
}
QComboBox {
    background-color: #26282d;
    border: 1px solid #33363c;
    border-radius: 8px;
    padding: 6px 10px;
}
QComboBox:hover {
    border: 1px solid #3f434b;
}
QComboBox::drop-down {
    border: none;
    width: 22px;
}
QComboBox QAbstractItemView {
    background-color: #26282d;
    border: 1px solid #33363c;
    selection-background-color: #0e3d37;
    selection-color: #ffffff;
}
QLabel#LanguageLabel {
    color: #7d818a;
    font-size: 11px;
}
QTableWidget {
    background-color: #202226;
    alternate-background-color: #24262b;
    border: 1px solid #2c2f34;
    border-radius: 10px;
    gridline-color: #2c2f34;
    selection-background-color: #0e3d37;
    selection-color: #ffffff;
}
QHeaderView::section {
    background-color: #1a1c1f;
    color: #9da1aa;
    border: none;
    border-bottom: 1px solid #2c2f34;
    padding: 9px 10px;
    font-weight: 600;
}
QTableWidget::item {
    padding: 6px 10px;
}
QPushButton {
    background-color: #2b2e34;
    border: 1px solid #3a3d44;
    border-radius: 8px;
    padding: 8px 16px;
}
QPushButton:hover {
    background-color: #34373e;
}
QPushButton:disabled {
    color: #6b6f77;
    background-color: #24262a;
}
QPushButton#Primary {
    background-color: #00c2a8;
    border: none;
    color: #06231f;
    font-weight: 700;
}
QPushButton#Primary:hover {
    background-color: #16d6bb;
}
QPushButton#Danger {
    background-color: #d9485f;
    border: none;
    color: #ffffff;
    font-weight: 700;
}
QPushButton#Danger:hover {
    background-color: #e45b70;
}
QTreeWidget {
    background-color: #202226;
    border: 1px solid #2c2f34;
    border-radius: 10px;
}
QTreeWidget::item {
    padding: 5px;
}
QCheckBox {
    spacing: 8px;
}
QProgressBar {
    background-color: #26282d;
    border: none;
    border-radius: 6px;
    height: 12px;
    text-align: center;
}
QProgressBar::chunk {
    background-color: #00c2a8;
    border-radius: 6px;
}
QTextEdit {
    background-color: #17181b;
    border: 1px solid #2c2f34;
    border-radius: 10px;
    padding: 8px;
    font-family: Consolas, monospace;
    font-size: 12px;
}
QScrollBar:vertical {
    background: #1a1c1f;
    width: 10px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #3a3d44;
    border-radius: 5px;
    min-height: 30px;
}
QScrollBar::add-line, QScrollBar::sub-line {
    height: 0;
}
"""
