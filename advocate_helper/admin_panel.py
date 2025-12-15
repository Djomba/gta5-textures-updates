#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Админ-панель для редактирования законов
Адвокат Хелпер (Advocate Helper)
"""

import sys
import os
import json
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTextEdit, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QDialog, QFormLayout, QSpinBox, QDialogButtonBox, QFrame,
    QSplitter, QGroupBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QPalette, QFont


# Цветовая схема (та же, что в основном приложении)
COLORS = {
    'background': '#0a1929',
    'background_light': '#132f4c',
    'accent': '#2d5aa0',
    'accent_hover': '#3b82f6',
    'text': '#f0f9ff',
    'text_secondary': '#94a3b8',
    'border': '#1e3a5f',
    'severity_low': '#10b981',
    'severity_dangerous': '#f59e0b',
    'severity_high': '#ef4444',
    'success': '#10b981',
    'error': '#ef4444'
}


def get_base_path():
    """Получить базовый путь приложения."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def get_stylesheet():
    """Получить стили приложения."""
    return f"""
        QMainWindow, QWidget, QDialog {{
            background-color: {COLORS['background']};
            color: {COLORS['text']};
            font-family: 'Segoe UI', 'Arial', sans-serif;
        }}
        
        QGroupBox {{
            border: 2px solid {COLORS['border']};
            border-radius: 8px;
            margin-top: 12px;
            padding-top: 10px;
            font-weight: bold;
        }}
        
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 15px;
            padding: 0 8px;
            color: {COLORS['accent_hover']};
        }}
        
        QLineEdit, QTextEdit, QSpinBox, QComboBox {{
            background-color: {COLORS['background_light']};
            color: {COLORS['text']};
            border: 2px solid {COLORS['border']};
            border-radius: 6px;
            padding: 8px;
            font-size: 13px;
        }}
        
        QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QComboBox:focus {{
            border: 2px solid {COLORS['accent']};
        }}
        
        QComboBox::drop-down {{
            border: none;
            padding-right: 10px;
        }}
        
        QComboBox::down-arrow {{
            width: 12px;
            height: 12px;
        }}
        
        QComboBox QAbstractItemView {{
            background-color: {COLORS['background_light']};
            color: {COLORS['text']};
            border: 1px solid {COLORS['border']};
            selection-background-color: {COLORS['accent']};
        }}
        
        QPushButton {{
            background-color: {COLORS['accent']};
            color: {COLORS['text']};
            border: none;
            border-radius: 6px;
            padding: 10px 20px;
            font-size: 13px;
            font-weight: bold;
        }}
        
        QPushButton:hover {{
            background-color: {COLORS['accent_hover']};
        }}
        
        QPushButton:pressed {{
            background-color: {COLORS['accent']};
        }}
        
        QPushButton#deleteBtn {{
            background-color: {COLORS['error']};
        }}
        
        QPushButton#deleteBtn:hover {{
            background-color: #dc2626;
        }}
        
        QPushButton#saveBtn {{
            background-color: {COLORS['success']};
        }}
        
        QPushButton#saveBtn:hover {{
            background-color: #059669;
        }}
        
        QTableWidget {{
            background-color: {COLORS['background_light']};
            color: {COLORS['text']};
            border: 1px solid {COLORS['border']};
            border-radius: 8px;
            gridline-color: {COLORS['border']};
        }}
        
        QTableWidget::item {{
            padding: 8px;
        }}
        
        QTableWidget::item:selected {{
            background-color: {COLORS['accent']};
        }}
        
        QHeaderView::section {{
            background-color: {COLORS['background']};
            color: {COLORS['text']};
            padding: 10px;
            border: none;
            border-bottom: 2px solid {COLORS['accent']};
            font-weight: bold;
        }}
        
        QScrollBar:vertical {{
            background: {COLORS['background_light']};
            width: 12px;
            border-radius: 6px;
        }}
        
        QScrollBar::handle:vertical {{
            background: {COLORS['accent']};
            border-radius: 6px;
            min-height: 30px;
        }}
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        
        QLabel {{
            color: {COLORS['text']};
        }}
        
        QSpinBox::up-button, QSpinBox::down-button {{
            background-color: {COLORS['accent']};
            border: none;
            border-radius: 3px;
        }}
        
        QSpinBox::up-button:hover, QSpinBox::down-button:hover {{
            background-color: {COLORS['accent_hover']};
        }}
    """


class LawEditorDialog(QDialog):
    """Диалог редактирования/создания закона."""
    
    def __init__(self, parent=None, law=None):
        super().__init__(parent)
        self.law = law
        self.init_ui()
        
        if law:
            self.setWindowTitle('✏️ Редактирование статьи')
            self.load_law_data()
        else:
            self.setWindowTitle('➕ Новая статья')
    
    def init_ui(self):
        """Инициализация интерфейса."""
        self.setMinimumWidth(500)
        self.setStyleSheet(get_stylesheet())
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # Номер статьи
        self.article_input = QLineEdit()
        self.article_input.setPlaceholderText('Например: 17.3')
        form_layout.addRow('📋 Номер статьи:', self.article_input)
        
        # Название
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText('Название правонарушения')
        form_layout.addRow('📝 Название:', self.title_input)
        
        # Описание
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText('Полное описание правонарушения...')
        self.description_input.setMinimumHeight(100)
        form_layout.addRow('📄 Описание:', self.description_input)
        
        # Степень опасности
        self.severity_combo = QComboBox()
        self.severity_combo.addItem('🟢 Менее опасен', 'low')
        self.severity_combo.addItem('🟡 Опасен', 'dangerous')
        self.severity_combo.addItem('🔴 Более опасен', 'high')
        form_layout.addRow('⚠️ Тяжесть:', self.severity_combo)
        
        # Сумма залога
        self.bail_input = QSpinBox()
        self.bail_input.setMinimum(0)
        self.bail_input.setMaximum(1000000)
        self.bail_input.setSingleStep(500)
        self.bail_input.setPrefix('$ ')
        form_layout.addRow('💰 Залог:', self.bail_input)
        
        layout.addLayout(form_layout)
        
        # Кнопки
        btn_layout = QHBoxLayout()
        
        cancel_btn = QPushButton('❌ Отмена')
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        btn_layout.addStretch()
        
        save_btn = QPushButton('✅ Сохранить')
        save_btn.setObjectName('saveBtn')
        save_btn.clicked.connect(self.save_law)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
    
    def load_law_data(self):
        """Загрузить данные закона в форму."""
        if self.law:
            self.article_input.setText(self.law.get('article', ''))
            self.title_input.setText(self.law.get('title', ''))
            self.description_input.setPlainText(self.law.get('description', ''))
            
            severity = self.law.get('severity', 'low')
            index = self.severity_combo.findData(severity)
            if index >= 0:
                self.severity_combo.setCurrentIndex(index)
            
            self.bail_input.setValue(self.law.get('bail', 0))
    
    def save_law(self):
        """Сохранить закон."""
        article = self.article_input.text().strip()
        title = self.title_input.text().strip()
        description = self.description_input.toPlainText().strip()
        severity = self.severity_combo.currentData()
        bail = self.bail_input.value()
        
        # Валидация
        if not article:
            QMessageBox.warning(self, 'Ошибка', 'Введите номер статьи!')
            return
        
        if not title:
            QMessageBox.warning(self, 'Ошибка', 'Введите название статьи!')
            return
        
        # Метка тяжести
        severity_labels = {
            'low': '[Менее опасен]',
            'dangerous': '[Опасен]',
            'high': '[Более опасен]'
        }
        
        self.result_law = {
            'article': article,
            'title': title,
            'description': description,
            'severity': severity,
            'severity_label': severity_labels[severity],
            'bail': bail
        }
        
        self.accept()
    
    def get_law(self):
        """Получить результат."""
        return getattr(self, 'result_law', None)


class AdminPanel(QMainWindow):
    """Админ-панель для управления законами."""
    
    def __init__(self):
        super().__init__()
        self.laws = []
        self.laws_path = os.path.join(get_base_path(), 'laws.json')
        self.load_laws()
        self.init_ui()
    
    def load_laws(self):
        """Загрузить законы из файла."""
        try:
            with open(self.laws_path, 'r', encoding='utf-8') as f:
                self.laws = json.load(f)
        except FileNotFoundError:
            self.laws = []
        except json.JSONDecodeError:
            self.laws = []
    
    def save_laws(self):
        """Сохранить законы в файл."""
        try:
            with open(self.laws_path, 'w', encoding='utf-8') as f:
                json.dump(self.laws, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Не удалось сохранить файл:\n{str(e)}')
            return False
    
    def init_ui(self):
        """Инициализация интерфейса."""
        self.setWindowTitle('🔧 Админ-панель - Адвокат Хелпер')
        self.setGeometry(100, 100, 1000, 700)
        self.setMinimumSize(800, 500)
        self.setStyleSheet(get_stylesheet())
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)
        
        # Заголовок
        header = QLabel('🔧 Панель администратора - Управление законами')
        header.setStyleSheet(f"""
            font-size: 20px;
            font-weight: bold;
            color: {COLORS['accent_hover']};
            padding: 10px;
        """)
        main_layout.addWidget(header)
        
        # Панель инструментов
        toolbar = QHBoxLayout()
        
        add_btn = QPushButton('➕ Добавить статью')
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.clicked.connect(self.add_law)
        toolbar.addWidget(add_btn)
        
        edit_btn = QPushButton('✏️ Редактировать')
        edit_btn.setCursor(Qt.PointingHandCursor)
        edit_btn.clicked.connect(self.edit_law)
        toolbar.addWidget(edit_btn)
        
        delete_btn = QPushButton('🗑️ Удалить')
        delete_btn.setObjectName('deleteBtn')
        delete_btn.setCursor(Qt.PointingHandCursor)
        delete_btn.clicked.connect(self.delete_law)
        toolbar.addWidget(delete_btn)
        
        toolbar.addStretch()
        
        # Поиск
        search_label = QLabel('🔍')
        toolbar.addWidget(search_label)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Поиск по статьям...')
        self.search_input.setFixedWidth(200)
        self.search_input.textChanged.connect(self.filter_table)
        toolbar.addWidget(self.search_input)
        
        toolbar.addSpacing(20)
        
        save_btn = QPushButton('💾 Сохранить всё')
        save_btn.setObjectName('saveBtn')
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self.save_all)
        toolbar.addWidget(save_btn)
        
        main_layout.addLayout(toolbar)
        
        # Таблица законов
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(['Статья', 'Название', 'Тяжесть', 'Залог', 'Описание'])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(self.edit_law)
        
        main_layout.addWidget(self.table)
        
        # Статистика
        stats_layout = QHBoxLayout()
        
        self.stats_label = QLabel('')
        self.stats_label.setStyleSheet(f'color: {COLORS["text_secondary"]};')
        stats_layout.addWidget(self.stats_label)
        
        stats_layout.addStretch()
        
        self.file_label = QLabel(f'📁 Файл: {self.laws_path}')
        self.file_label.setStyleSheet(f'color: {COLORS["text_secondary"]}; font-size: 11px;')
        stats_layout.addWidget(self.file_label)
        
        main_layout.addLayout(stats_layout)
        
        # Загрузить данные в таблицу
        self.refresh_table()
    
    def refresh_table(self):
        """Обновить таблицу законов."""
        self.table.setRowCount(len(self.laws))
        
        severity_colors = {
            'low': COLORS['severity_low'],
            'dangerous': COLORS['severity_dangerous'],
            'high': COLORS['severity_high']
        }
        
        for i, law in enumerate(self.laws):
            # Статья
            article_item = QTableWidgetItem(law.get('article', ''))
            article_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 0, article_item)
            
            # Название
            title_item = QTableWidgetItem(law.get('title', ''))
            self.table.setItem(i, 1, title_item)
            
            # Тяжесть
            severity = law.get('severity', 'low')
            severity_item = QTableWidgetItem(law.get('severity_label', ''))
            severity_item.setTextAlignment(Qt.AlignCenter)
            severity_item.setForeground(QColor(severity_colors.get(severity, COLORS['text'])))
            self.table.setItem(i, 2, severity_item)
            
            # Залог
            bail_item = QTableWidgetItem(f'${law.get("bail", 0):,}'.replace(',', ' '))
            bail_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table.setItem(i, 3, bail_item)
            
            # Описание (сокращенное)
            description = law.get('description', '')
            short_desc = description[:100] + '...' if len(description) > 100 else description
            desc_item = QTableWidgetItem(short_desc)
            desc_item.setToolTip(description)
            self.table.setItem(i, 4, desc_item)
        
        self.update_stats()
    
    def update_stats(self):
        """Обновить статистику."""
        total = len(self.laws)
        low = sum(1 for l in self.laws if l.get('severity') == 'low')
        dangerous = sum(1 for l in self.laws if l.get('severity') == 'dangerous')
        high = sum(1 for l in self.laws if l.get('severity') == 'high')
        
        self.stats_label.setText(
            f'📊 Всего статей: {total} | '
            f'🟢 Менее опасных: {low} | '
            f'🟡 Опасных: {dangerous} | '
            f'🔴 Более опасных: {high}'
        )
    
    def filter_table(self, text):
        """Фильтрация таблицы по поиску."""
        text = text.lower()
        for row in range(self.table.rowCount()):
            match = False
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                if item and text in item.text().lower():
                    match = True
                    break
            self.table.setRowHidden(row, not match)
    
    def add_law(self):
        """Добавить новый закон."""
        dialog = LawEditorDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            new_law = dialog.get_law()
            if new_law:
                # Проверка на дубликат
                for law in self.laws:
                    if law['article'] == new_law['article']:
                        QMessageBox.warning(
                            self, 'Ошибка',
                            f'Статья {new_law["article"]} уже существует!'
                        )
                        return
                
                self.laws.append(new_law)
                self.laws.sort(key=lambda x: self._parse_article(x['article']))
                self.refresh_table()
    
    def edit_law(self):
        """Редактировать выбранный закон."""
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, 'Информация', 'Выберите статью для редактирования')
            return
        
        # Найти закон по номеру статьи
        article = self.table.item(row, 0).text()
        law_index = None
        law_data = None
        
        for i, law in enumerate(self.laws):
            if law['article'] == article:
                law_index = i
                law_data = law.copy()
                break
        
        if law_data is None:
            return
        
        dialog = LawEditorDialog(self, law_data)
        if dialog.exec_() == QDialog.Accepted:
            updated_law = dialog.get_law()
            if updated_law:
                self.laws[law_index] = updated_law
                self.laws.sort(key=lambda x: self._parse_article(x['article']))
                self.refresh_table()
    
    def delete_law(self):
        """Удалить выбранный закон."""
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, 'Информация', 'Выберите статью для удаления')
            return
        
        article = self.table.item(row, 0).text()
        title = self.table.item(row, 1).text()
        
        reply = QMessageBox.question(
            self, 'Подтверждение удаления',
            f'Вы уверены, что хотите удалить статью {article} "{title}"?',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.laws = [l for l in self.laws if l['article'] != article]
            self.refresh_table()
    
    def save_all(self):
        """Сохранить все изменения."""
        if self.save_laws():
            QMessageBox.information(
                self, 'Успех',
                f'✅ Сохранено {len(self.laws)} статей!\n\n'
                f'Файл: {self.laws_path}'
            )
    
    def _parse_article(self, article):
        """Парсинг номера статьи для сортировки."""
        try:
            parts = article.split('.')
            if len(parts) == 2:
                return (int(parts[0]), int(parts[1]))
            return (int(parts[0]), 0)
        except:
            return (999, 999)
    
    def closeEvent(self, event):
        """Запрос на сохранение при закрытии."""
        reply = QMessageBox.question(
            self, 'Сохранение',
            'Сохранить изменения перед выходом?',
            QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            self.save_laws()
            event.accept()
        elif reply == QMessageBox.No:
            event.accept()
        else:
            event.ignore()


def main():
    """Точка входа в админ-панель."""
    app = QApplication(sys.argv)
    app.setApplicationName('Advocate Helper Admin')
    
    # Темная палитра
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(COLORS['background']))
    palette.setColor(QPalette.WindowText, QColor(COLORS['text']))
    palette.setColor(QPalette.Base, QColor(COLORS['background_light']))
    palette.setColor(QPalette.AlternateBase, QColor(COLORS['background']))
    palette.setColor(QPalette.Text, QColor(COLORS['text']))
    palette.setColor(QPalette.Button, QColor(COLORS['accent']))
    palette.setColor(QPalette.ButtonText, QColor(COLORS['text']))
    palette.setColor(QPalette.Highlight, QColor(COLORS['accent']))
    palette.setColor(QPalette.HighlightedText, QColor(COLORS['text']))
    app.setPalette(palette)
    
    window = AdminPanel()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
