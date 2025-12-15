#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Адвокат Хелпер - Админ-панель
Редактирование базы данных законов
"""

import sys
import json
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QLineEdit, 
                             QTextEdit, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox, QDialog, QComboBox,
                             QDialogButtonBox, QFormLayout, QSpinBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor

# Константы цветовой схемы (те же, что и в main.py)
BG_COLOR = "#0a1929"
ACCENT_COLOR = "#2d5aa0"
ACCENT_LIGHT = "#3b82f6"
TEXT_COLOR = "#f0f9ff"
LOW_SEVERITY = "#10b981"
DANGEROUS_SEVERITY = "#f59e0b"
HIGH_SEVERITY = "#ef4444"


class LawEditorDialog(QDialog):
    """Диалог для редактирования/добавления закона"""
    
    def __init__(self, parent=None, law_data=None):
        super().__init__(parent)
        self.law_data = law_data
        self.init_ui()
        
        if law_data:
            self.load_data(law_data)
    
    def init_ui(self):
        """Инициализация интерфейса"""
        self.setWindowTitle("Редактирование статьи" if self.law_data else "Новая статья")
        self.setModal(True)
        self.setMinimumWidth(500)
        
        # Применяем стили
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {BG_COLOR};
            }}
            QLabel {{
                color: {TEXT_COLOR};
                font-size: 12px;
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Форма
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # Номер статьи
        self.article_input = QLineEdit()
        self.article_input.setPlaceholderText("Например: 17.11")
        self.article_input.setStyleSheet(self.get_input_style())
        form_layout.addRow("Номер статьи:", self.article_input)
        
        # Название
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Например: Грабеж")
        self.title_input.setStyleSheet(self.get_input_style())
        form_layout.addRow("Название:", self.title_input)
        
        # Описание
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Полное описание правонарушения...")
        self.description_input.setMaximumHeight(120)
        self.description_input.setStyleSheet(f"""
            QTextEdit {{
                background-color: #1a2332;
                color: {TEXT_COLOR};
                border: 2px solid {ACCENT_COLOR};
                border-radius: 8px;
                padding: 8px;
                font-size: 12px;
            }}
        """)
        form_layout.addRow("Описание:", self.description_input)
        
        # Тяжесть
        self.severity_combo = QComboBox()
        self.severity_combo.addItems([
            "low - [Менее опасен]",
            "dangerous - [Опасен]",
            "high - [Более опасен]"
        ])
        self.severity_combo.setStyleSheet(f"""
            QComboBox {{
                background-color: #1a2332;
                color: {TEXT_COLOR};
                border: 2px solid {ACCENT_COLOR};
                border-radius: 8px;
                padding: 8px;
                font-size: 12px;
            }}
            QComboBox:drop-down {{
                border: none;
            }}
            QComboBox QAbstractItemView {{
                background-color: #1a2332;
                color: {TEXT_COLOR};
                selection-background-color: {ACCENT_LIGHT};
            }}
        """)
        form_layout.addRow("Тяжесть:", self.severity_combo)
        
        # Залог
        self.bail_input = QSpinBox()
        self.bail_input.setRange(0, 1000000)
        self.bail_input.setSingleStep(1000)
        self.bail_input.setPrefix("$ ")
        self.bail_input.setStyleSheet(f"""
            QSpinBox {{
                background-color: #1a2332;
                color: {TEXT_COLOR};
                border: 2px solid {ACCENT_COLOR};
                border-radius: 8px;
                padding: 8px;
                font-size: 12px;
            }}
        """)
        form_layout.addRow("Залог:", self.bail_input)
        
        layout.addLayout(form_layout)
        
        # Кнопки
        button_box = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel
        )
        button_box.button(QDialogButtonBox.Save).setText("Сохранить")
        button_box.button(QDialogButtonBox.Cancel).setText("Отмена")
        button_box.setStyleSheet(f"""
            QPushButton {{
                background-color: {ACCENT_COLOR};
                color: {TEXT_COLOR};
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 12px;
                font-weight: bold;
                min-width: 80px;
            }}
            QPushButton:hover {{
                background-color: {ACCENT_LIGHT};
            }}
        """)
        
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
    
    def load_data(self, law_data):
        """Загрузка данных в форму"""
        self.article_input.setText(law_data.get('article', ''))
        self.title_input.setText(law_data.get('title', ''))
        self.description_input.setPlainText(law_data.get('description', ''))
        
        severity = law_data.get('severity', 'low')
        severity_map = {'low': 0, 'dangerous': 1, 'high': 2}
        self.severity_combo.setCurrentIndex(severity_map.get(severity, 0))
        
        self.bail_input.setValue(law_data.get('bail', 0))
    
    def get_data(self):
        """Получение данных из формы"""
        severity_text = self.severity_combo.currentText()
        severity = severity_text.split(' - ')[0]
        
        severity_labels = {
            'low': '[Менее опасен]',
            'dangerous': '[Опасен]',
            'high': '[Более опасен]'
        }
        
        return {
            'article': self.article_input.text().strip(),
            'title': self.title_input.text().strip(),
            'description': self.description_input.toPlainText().strip(),
            'severity': severity,
            'severity_label': severity_labels[severity],
            'bail': self.bail_input.value()
        }
    
    def get_input_style(self):
        """Стиль для полей ввода"""
        return f"""
            QLineEdit {{
                background-color: #1a2332;
                color: {TEXT_COLOR};
                border: 2px solid {ACCENT_COLOR};
                border-radius: 8px;
                padding: 8px;
                font-size: 12px;
            }}
            QLineEdit:focus {{
                border: 2px solid {ACCENT_LIGHT};
            }}
        """
    
    def accept(self):
        """Валидация перед сохранением"""
        data = self.get_data()
        
        if not data['article']:
            QMessageBox.warning(self, "Ошибка", "Заполните номер статьи!")
            return
        
        if not data['title']:
            QMessageBox.warning(self, "Ошибка", "Заполните название!")
            return
        
        if not data['description']:
            QMessageBox.warning(self, "Ошибка", "Заполните описание!")
            return
        
        super().accept()


class AdminPanel(QMainWindow):
    """Админ-панель для управления законами"""
    
    def __init__(self):
        super().__init__()
        self.laws_data = []
        self.laws_file = 'laws.json'
        self.load_laws()
        self.init_ui()
    
    def load_laws(self):
        """Загрузка законов из JSON"""
        try:
            with open(self.laws_file, 'r', encoding='utf-8') as f:
                self.laws_data = json.load(f)
        except FileNotFoundError:
            QMessageBox.warning(self, "Предупреждение", 
                              f"Файл {self.laws_file} не найден. Создан новый пустой файл.")
            self.laws_data = []
            self.save_laws()
        except json.JSONDecodeError:
            QMessageBox.critical(self, "Ошибка", 
                               "Ошибка чтения JSON! Создан резервный файл.")
            self.laws_data = []
    
    def save_laws(self):
        """Сохранение законов в JSON"""
        try:
            with open(self.laws_file, 'w', encoding='utf-8') as f:
                json.dump(self.laws_data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл:\n{str(e)}")
            return False
    
    def init_ui(self):
        """Инициализация интерфейса"""
        self.setWindowTitle("Адвокат Хелпер - Админ-панель")
        self.setGeometry(100, 100, 900, 600)
        
        # Применяем стили
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {BG_COLOR};
            }}
        """)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Заголовок
        title = QLabel("⚙️ Панель управления законами")
        title.setStyleSheet(f"color: {TEXT_COLOR}; font-size: 18px; font-weight: bold;")
        layout.addWidget(title)
        
        # Кнопки действий
        btn_layout = QHBoxLayout()
        
        add_btn = QPushButton("➕ Добавить статью")
        add_btn.setStyleSheet(self.get_button_style())
        add_btn.clicked.connect(self.add_law)
        btn_layout.addWidget(add_btn)
        
        edit_btn = QPushButton("✏️ Редактировать")
        edit_btn.setStyleSheet(self.get_button_style())
        edit_btn.clicked.connect(self.edit_law)
        btn_layout.addWidget(edit_btn)
        
        delete_btn = QPushButton("🗑️ Удалить")
        delete_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {HIGH_SEVERITY};
                color: {TEXT_COLOR};
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 13px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #dc2626;
            }}
        """)
        delete_btn.clicked.connect(self.delete_law)
        btn_layout.addWidget(delete_btn)
        
        btn_layout.addStretch()
        
        refresh_btn = QPushButton("🔄 Обновить")
        refresh_btn.setStyleSheet(self.get_button_style())
        refresh_btn.clicked.connect(self.refresh_table)
        btn_layout.addWidget(refresh_btn)
        
        layout.addLayout(btn_layout)
        
        # Таблица
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Статья", "Название", "Описание", "Тяжесть", "Залог ($)", "ID"
        ])
        
        # Скрываем колонку ID
        self.table.setColumnHidden(5, True)
        
        # Настройка ширины колонок
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background-color: #1a2332;
                color: {TEXT_COLOR};
                border: 2px solid {ACCENT_COLOR};
                border-radius: 8px;
                gridline-color: {ACCENT_COLOR};
                font-size: 12px;
            }}
            QHeaderView::section {{
                background-color: {ACCENT_COLOR};
                color: {TEXT_COLOR};
                padding: 10px;
                border: none;
                font-weight: bold;
                font-size: 12px;
            }}
            QTableWidget::item {{
                padding: 8px;
            }}
            QTableWidget::item:selected {{
                background-color: {ACCENT_LIGHT};
            }}
        """)
        
        # Двойной клик для редактирования
        self.table.doubleClicked.connect(self.edit_law)
        
        layout.addWidget(self.table)
        
        # Статус-бар
        self.status_label = QLabel(f"Всего статей: {len(self.laws_data)}")
        self.status_label.setStyleSheet(f"""
            color: {TEXT_COLOR};
            font-size: 12px;
            padding: 10px;
            background-color: #1a2332;
            border-radius: 8px;
        """)
        layout.addWidget(self.status_label)
        
        # Загружаем данные в таблицу
        self.refresh_table()
    
    def refresh_table(self):
        """Обновление таблицы"""
        self.load_laws()
        self.table.setRowCount(len(self.laws_data))
        
        for i, law in enumerate(self.laws_data):
            # Статья
            item_article = QTableWidgetItem(law['article'])
            item_article.setForeground(QColor(ACCENT_LIGHT))
            self.table.setItem(i, 0, item_article)
            
            # Название
            self.table.setItem(i, 1, QTableWidgetItem(law['title']))
            
            # Описание (обрезаем)
            description = law['description']
            if len(description) > 100:
                description = description[:100] + "..."
            self.table.setItem(i, 2, QTableWidgetItem(description))
            
            # Тяжесть
            severity_color = self.get_severity_color(law['severity'])
            item_severity = QTableWidgetItem(law['severity_label'])
            item_severity.setForeground(QColor(severity_color))
            self.table.setItem(i, 3, item_severity)
            
            # Залог
            item_bail = QTableWidgetItem(f"{law['bail']:,}")
            item_bail.setForeground(QColor(LOW_SEVERITY))
            self.table.setItem(i, 4, item_bail)
            
            # ID (скрытая колонка для идентификации)
            self.table.setItem(i, 5, QTableWidgetItem(str(i)))
        
        self.status_label.setText(f"Всего статей: {len(self.laws_data)}")
    
    def add_law(self):
        """Добавление новой статьи"""
        dialog = LawEditorDialog(self)
        
        if dialog.exec_() == QDialog.Accepted:
            new_law = dialog.get_data()
            
            # Проверка на дубликат
            for law in self.laws_data:
                if law['article'] == new_law['article']:
                    QMessageBox.warning(self, "Ошибка", 
                                      f"Статья {new_law['article']} уже существует!")
                    return
            
            self.laws_data.append(new_law)
            
            if self.save_laws():
                QMessageBox.information(self, "Успех", "Статья успешно добавлена!")
                self.refresh_table()
    
    def edit_law(self):
        """Редактирование выбранной статьи"""
        current_row = self.table.currentRow()
        
        if current_row < 0:
            QMessageBox.warning(self, "Предупреждение", "Выберите статью для редактирования!")
            return
        
        law_index = int(self.table.item(current_row, 5).text())
        law_data = self.laws_data[law_index]
        
        dialog = LawEditorDialog(self, law_data)
        
        if dialog.exec_() == QDialog.Accepted:
            updated_law = dialog.get_data()
            
            # Проверка на дубликат (кроме текущей статьи)
            for i, law in enumerate(self.laws_data):
                if i != law_index and law['article'] == updated_law['article']:
                    QMessageBox.warning(self, "Ошибка", 
                                      f"Статья {updated_law['article']} уже существует!")
                    return
            
            self.laws_data[law_index] = updated_law
            
            if self.save_laws():
                QMessageBox.information(self, "Успех", "Статья успешно обновлена!")
                self.refresh_table()
    
    def delete_law(self):
        """Удаление выбранной статьи"""
        current_row = self.table.currentRow()
        
        if current_row < 0:
            QMessageBox.warning(self, "Предупреждение", "Выберите статью для удаления!")
            return
        
        law_index = int(self.table.item(current_row, 5).text())
        law_data = self.laws_data[law_index]
        
        reply = QMessageBox.question(
            self, "Подтверждение",
            f"Вы уверены, что хотите удалить статью {law_data['article']}?\n\n"
            f"{law_data['title']}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            del self.laws_data[law_index]
            
            if self.save_laws():
                QMessageBox.information(self, "Успех", "Статья успешно удалена!")
                self.refresh_table()
    
    def get_severity_color(self, severity):
        """Получить цвет по уровню тяжести"""
        colors = {
            'low': LOW_SEVERITY,
            'dangerous': DANGEROUS_SEVERITY,
            'high': HIGH_SEVERITY
        }
        return colors.get(severity, TEXT_COLOR)
    
    def get_button_style(self):
        """Стиль для кнопок"""
        return f"""
            QPushButton {{
                background-color: {ACCENT_COLOR};
                color: {TEXT_COLOR};
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 13px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {ACCENT_LIGHT};
            }}
            QPushButton:pressed {{
                background-color: #1e4b8f;
            }}
        """


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Адвокат Хелпер - Админ")
    
    window = AdminPanel()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
