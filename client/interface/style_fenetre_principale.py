"""Styles Qt pour la fenêtre principale."""

from __future__ import annotations

# Pas de padding horizontal excessif sur QPushButton : sous Windows ça coupe la 1re lettre.
STYLESHEET = """
QMainWindow, QWidget {
    background-color: #f4f5f7;
    color: #1a1a1a;
    font-family: "Segoe UI";
    font-size: 10pt;
}
QGroupBox {
    background-color: #ffffff;
    border: 1px solid #d5d9e2;
    border-radius: 6px;
    margin-top: 12px;
    padding-top: 8px;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
    color: #1e3a5f;
}
QLabel#titre {
    font-size: 15pt;
    font-weight: bold;
    color: #0f2744;
}
QLabel#hint {
    color: #64748b;
    font-size: 8.5pt;
    font-weight: 400;
}
QLabel#statut {
    color: #1e3a5f;
    font-size: 9.5pt;
    font-weight: 600;
    padding: 6px;
    background: #e0e7ff;
    border-radius: 4px;
}
QPushButton {
    background-color: #2563eb;
    color: #ffffff;
    border: 1px solid #1d4ed8;
    border-radius: 4px;
    min-height: 34px;
    padding-top: 4px;
    padding-bottom: 4px;
    padding-left: 8px;
    padding-right: 8px;
}
QPushButton:hover { background-color: #1d4ed8; }
QPushButton:pressed { background-color: #1e40af; }
QPushButton:disabled {
    background-color: #cbd5e1;
    border-color: #94a3b8;
    color: #64748b;
}
QPushButton#secondaire {
    background-color: #eef2ff;
    color: #1e3a8a;
    border: 1px solid #a5b4fc;
}
QPushButton#secondaire:hover { background-color: #e0e7ff; }
QComboBox {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 4px 8px;
    min-height: 28px;
}
QCheckBox { spacing: 8px; }
QTextEdit {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
}
QTabWidget::pane {
    border: 1px solid #d0d4dc;
    background: #ffffff;
}
QTabBar::tab {
    background: #e8eaef;
    padding: 8px 14px;
    margin-right: 2px;
}
QTabBar::tab:selected {
    background: #ffffff;
    color: #1e3a5f;
    font-weight: 600;
}
QTableWidget { background-color: #ffffff; gridline-color: #e2e8f0; }
QHeaderView::section {
    background-color: #eef0f4;
    padding: 5px;
    border: 1px solid #d0d4dc;
}
QSplitter::handle { background: #d0d4dc; width: 3px; }
"""
