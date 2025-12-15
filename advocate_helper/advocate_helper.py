#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Адвокат Хелпер (Advocate Helper) v1.0
Приложение для игроков GTA 5 RP (Murrieta / San Andreas)
Помогает ориентироваться в законах штата и рассчитывать залог.
"""

import sys
import os
import json
import re
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QLineEdit, QPushButton, QTextEdit, QSlider,
    QSystemTrayIcon, QMenu, QAction, QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView, QScrollArea, QGridLayout, QMessageBox, QSplitter
)
from PyQt5.QtCore import Qt, QSize, QUrl
from PyQt5.QtGui import QIcon, QFont, QColor, QPalette, QPixmap, QDesktopServices


# Цветовая схема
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


def load_laws():
    """Загрузить законы из JSON файла."""
    laws_path = os.path.join(get_base_path(), 'laws.json')
    try:
        with open(laws_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []


def get_severity_color(severity):
    """Получить цвет по уровню опасности."""
    colors = {
        'low': COLORS['severity_low'],
        'dangerous': COLORS['severity_dangerous'],
        'high': COLORS['severity_high']
    }
    return colors.get(severity, COLORS['text'])


def get_stylesheet():
    """Получить основные стили приложения."""
    return f"""
        QMainWindow, QWidget {{
            background-color: {COLORS['background']};
            color: {COLORS['text']};
            font-family: 'Segoe UI', 'Arial', sans-serif;
        }}
        
        QTabWidget::pane {{
            border: 1px solid {COLORS['border']};
            border-radius: 8px;
            background-color: {COLORS['background_light']};
            padding: 10px;
        }}
        
        QTabBar::tab {{
            background-color: {COLORS['background']};
            color: {COLORS['text_secondary']};
            padding: 12px 20px;
            margin-right: 2px;
            border-top-left-radius: 8px;
            border-top-right-radius: 8px;
            font-size: 13px;
        }}
        
        QTabBar::tab:selected {{
            background-color: {COLORS['accent']};
            color: {COLORS['text']};
        }}
        
        QTabBar::tab:hover:!selected {{
            background-color: {COLORS['background_light']};
        }}
        
        QLineEdit {{
            background-color: {COLORS['background_light']};
            color: {COLORS['text']};
            border: 2px solid {COLORS['border']};
            border-radius: 8px;
            padding: 10px 15px;
            font-size: 14px;
        }}
        
        QLineEdit:focus {{
            border: 2px solid {COLORS['accent']};
        }}
        
        QPushButton {{
            background-color: {COLORS['accent']};
            color: {COLORS['text']};
            border: none;
            border-radius: 8px;
            padding: 12px 24px;
            font-size: 14px;
            font-weight: bold;
        }}
        
        QPushButton:hover {{
            background-color: {COLORS['accent_hover']};
        }}
        
        QPushButton:pressed {{
            background-color: {COLORS['accent']};
        }}
        
        QTextEdit {{
            background-color: {COLORS['background_light']};
            color: {COLORS['text']};
            border: 1px solid {COLORS['border']};
            border-radius: 8px;
            padding: 10px;
            font-size: 13px;
        }}
        
        QSlider::groove:horizontal {{
            border: none;
            height: 8px;
            background: {COLORS['background_light']};
            border-radius: 4px;
        }}
        
        QSlider::handle:horizontal {{
            background: {COLORS['accent']};
            border: none;
            width: 20px;
            height: 20px;
            margin: -6px 0;
            border-radius: 10px;
        }}
        
        QSlider::handle:horizontal:hover {{
            background: {COLORS['accent_hover']};
        }}
        
        QSlider::sub-page:horizontal {{
            background: {COLORS['accent']};
            border-radius: 4px;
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
        
        QFrame#resultFrame {{
            background-color: {COLORS['background_light']};
            border: 1px solid {COLORS['border']};
            border-radius: 10px;
            padding: 15px;
        }}
        
        QMenu {{
            background-color: {COLORS['background']};
            color: {COLORS['text']};
            border: 1px solid {COLORS['border']};
            border-radius: 8px;
            padding: 5px;
        }}
        
        QMenu::item {{
            padding: 8px 25px;
            border-radius: 4px;
        }}
        
        QMenu::item:selected {{
            background-color: {COLORS['accent']};
        }}
    """


class AdvocateHelper(QMainWindow):
    """Главное окно приложения Адвокат Хелпер."""
    
    def __init__(self):
        super().__init__()
        self.laws = load_laws()
        self.init_ui()
        self.setup_tray()
        
    def init_ui(self):
        """Инициализация пользовательского интерфейса."""
        self.setWindowTitle('⚖️ Адвокат Хелпер - GTA 5 RP')
        self.setGeometry(100, 100, 650, 550)
        self.setMinimumSize(550, 450)
        
        # Поверх всех окон
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint | 
            Qt.CustomizeWindowHint | 
            Qt.WindowTitleHint | 
            Qt.WindowCloseButtonHint |
            Qt.WindowMinimizeButtonHint
        )
        
        # Применить стили
        self.setStyleSheet(get_stylesheet())
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(10)
        
        # Заголовок и слайдер прозрачности
        header_layout = QHBoxLayout()
        
        title_label = QLabel('⚖️ Адвокат Хелпер')
        title_label.setStyleSheet(f"""
            font-size: 20px;
            font-weight: bold;
            color: {COLORS['accent_hover']};
        """)
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Прозрачность
        opacity_label = QLabel('🔍 Прозрачность:')
        opacity_label.setStyleSheet('font-size: 12px;')
        header_layout.addWidget(opacity_label)
        
        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setMinimum(20)
        self.opacity_slider.setMaximum(100)
        self.opacity_slider.setValue(95)
        self.opacity_slider.setFixedWidth(120)
        self.opacity_slider.valueChanged.connect(self.change_opacity)
        header_layout.addWidget(self.opacity_slider)
        
        self.opacity_value_label = QLabel('95%')
        self.opacity_value_label.setStyleSheet('font-size: 12px; min-width: 35px;')
        header_layout.addWidget(self.opacity_value_label)
        
        main_layout.addLayout(header_layout)
        
        # Вкладки
        self.tabs = QTabWidget()
        self.tabs.setTabPosition(QTabWidget.North)
        
        # Вкладка 1: Читать Закон
        self.tab_read = self.create_read_tab()
        self.tabs.addTab(self.tab_read, '📖 Читать Закон')
        
        # Вкладка 2: Калькулятор Залога
        self.tab_calc = self.create_calculator_tab()
        self.tabs.addTab(self.tab_calc, '🧮 Калькулятор')
        
        # Вкладка 3: О программе
        self.tab_about = self.create_about_tab()
        self.tabs.addTab(self.tab_about, 'ℹ️ О программе')
        
        main_layout.addWidget(self.tabs)
        
    def create_read_tab(self):
        """Создать вкладку 'Читать Закон'."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)
        
        # Поле поиска
        search_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Введите номер статьи (например, 17.3)...')
        self.search_input.returnPressed.connect(self.search_law)
        search_layout.addWidget(self.search_input)
        
        search_btn = QPushButton('🔎 Найти')
        search_btn.setCursor(Qt.PointingHandCursor)
        search_btn.clicked.connect(self.search_law)
        search_layout.addWidget(search_btn)
        
        layout.addLayout(search_layout)
        
        # Результат поиска
        self.result_frame = QFrame()
        self.result_frame.setObjectName('resultFrame')
        result_layout = QVBoxLayout(self.result_frame)
        
        # Заголовок статьи
        self.article_header = QLabel('')
        self.article_header.setStyleSheet(f"""
            font-size: 18px;
            font-weight: bold;
            color: {COLORS['accent_hover']};
        """)
        self.article_header.setWordWrap(True)
        result_layout.addWidget(self.article_header)
        
        # Тег опасности
        self.severity_tag = QLabel('')
        self.severity_tag.setStyleSheet('font-size: 13px; font-weight: bold;')
        result_layout.addWidget(self.severity_tag)
        
        # Описание
        self.description_text = QTextEdit()
        self.description_text.setReadOnly(True)
        self.description_text.setMinimumHeight(120)
        result_layout.addWidget(self.description_text)
        
        # Залог
        self.bail_label = QLabel('')
        self.bail_label.setStyleSheet(f"""
            font-size: 16px;
            font-weight: bold;
            color: {COLORS['success']};
            padding: 10px;
            background-color: {COLORS['background']};
            border-radius: 8px;
        """)
        self.bail_label.setAlignment(Qt.AlignCenter)
        result_layout.addWidget(self.bail_label)
        
        layout.addWidget(self.result_frame)
        
        # Показать подсказку по умолчанию
        self.show_search_hint()
        
        return tab
    
    def create_calculator_tab(self):
        """Создать вкладку 'Калькулятор Залога'."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)
        
        # Поле ввода статей
        input_layout = QHBoxLayout()
        
        self.calc_input = QLineEdit()
        self.calc_input.setPlaceholderText('Введите статьи через запятую или пробел (17.3, 17.6 или 17.3 17.6)...')
        self.calc_input.returnPressed.connect(self.calculate_bail)
        input_layout.addWidget(self.calc_input)
        
        calc_btn = QPushButton('🧮 Рассчитать')
        calc_btn.setCursor(Qt.PointingHandCursor)
        calc_btn.clicked.connect(self.calculate_bail)
        input_layout.addWidget(calc_btn)
        
        layout.addLayout(input_layout)
        
        # Таблица результатов
        self.result_table = QTableWidget()
        self.result_table.setColumnCount(4)
        self.result_table.setHorizontalHeaderLabels(['Статья', 'Нарушение', 'Тяжесть', 'Залог'])
        self.result_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.result_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.result_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.result_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.result_table.setAlternatingRowColors(True)
        self.result_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.result_table.verticalHeader().setVisible(False)
        layout.addWidget(self.result_table)
        
        # Итого
        self.total_frame = QFrame()
        self.total_frame.setObjectName('resultFrame')
        total_layout = QVBoxLayout(self.total_frame)
        
        self.total_label = QLabel('💰 Итого к оплате: $0')
        self.total_label.setStyleSheet(f"""
            font-size: 22px;
            font-weight: bold;
            color: {COLORS['accent_hover']};
        """)
        self.total_label.setAlignment(Qt.AlignCenter)
        total_layout.addWidget(self.total_label)
        
        self.detail_label = QLabel('')
        self.detail_label.setStyleSheet(f'color: {COLORS["text_secondary"]}; font-size: 12px;')
        self.detail_label.setWordWrap(True)
        self.detail_label.setAlignment(Qt.AlignCenter)
        total_layout.addWidget(self.detail_label)
        
        layout.addWidget(self.total_frame)
        
        return tab
    
    def create_about_tab(self):
        """Создать вкладку 'О программе'."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Логотип/Название
        title = QLabel('⚖️ Адвокат Хелпер')
        title.setStyleSheet(f"""
            font-size: 28px;
            font-weight: bold;
            color: {COLORS['accent_hover']};
        """)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        version = QLabel('Версия 1.0')
        version.setStyleSheet(f'font-size: 14px; color: {COLORS["text_secondary"]};')
        version.setAlignment(Qt.AlignCenter)
        layout.addWidget(version)
        
        layout.addSpacing(10)
        
        # Описание
        description = QLabel(
            'Программа создана для помощи игрокам проектов GTA 5 RolePlay '
            '(в частности, сервера Murrieta) в оперативном доступе к Уголовному Кодексу '
            'штата San Andreas и расчету судебных издержек.\n\n'
            '⚠️ Помните, что точная трактовка закона и окончательный приговор '
            'всегда остаются за судьей!'
        )
        description.setStyleSheet('font-size: 13px; line-height: 1.5;')
        description.setWordWrap(True)
        description.setAlignment(Qt.AlignCenter)
        layout.addWidget(description)
        
        layout.addSpacing(10)
        
        # Информация об источнике
        source_info = QLabel(
            '📅 Законы актуальны на: Декабрь 2025\n'
            '🔗 Актуальную версию УК можно найти на официальном форуме проекта.'
        )
        source_info.setStyleSheet(f'font-size: 12px; color: {COLORS["text_secondary"]};')
        source_info.setWordWrap(True)
        source_info.setAlignment(Qt.AlignCenter)
        layout.addWidget(source_info)
        
        layout.addStretch()
        
        # Кнопки
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        
        update_btn = QPushButton('🔄 Проверить обновления')
        update_btn.setCursor(Qt.PointingHandCursor)
        update_btn.clicked.connect(self.check_updates)
        btn_layout.addWidget(update_btn)
        
        contact_btn = QPushButton('📧 Связь с разработчиком')
        contact_btn.setCursor(Qt.PointingHandCursor)
        contact_btn.clicked.connect(self.contact_developer)
        btn_layout.addWidget(contact_btn)
        
        layout.addLayout(btn_layout)
        
        # Подпись
        footer = QLabel('Made with ❤️ for GTA 5 RP Community')
        footer.setStyleSheet(f'font-size: 11px; color: {COLORS["text_secondary"]};')
        footer.setAlignment(Qt.AlignCenter)
        layout.addWidget(footer)
        
        return tab
    
    def show_search_hint(self):
        """Показать подсказку в результате поиска."""
        self.article_header.setText('👋 Добро пожаловать!')
        self.severity_tag.setText('')
        self.description_text.setPlainText(
            'Введите номер статьи в поле поиска выше, чтобы узнать подробности.\n\n'
            'Примеры:\n'
            '• 17.3 - Угон транспортного средства\n'
            '• 17.6 - Незаконное хранение оружия\n'
            '• 18.1 - Хранение наркотических веществ'
        )
        self.bail_label.setText('')
    
    def search_law(self):
        """Поиск статьи по номеру."""
        query = self.search_input.text().strip()
        
        if not query:
            self.show_search_hint()
            return
        
        # Поиск статьи
        found_law = None
        for law in self.laws:
            if law['article'].lower() == query.lower():
                found_law = law
                break
        
        if found_law:
            self.display_law(found_law)
        else:
            self.article_header.setText(f'❌ Статья "{query}" не найдена')
            self.severity_tag.setText('')
            self.description_text.setPlainText(
                'Проверьте правильность введенного номера статьи.\n\n'
                'Доступные статьи:\n' + 
                '\n'.join([f'• {law["article"]} - {law["title"]}' for law in self.laws[:10]]) +
                '\n...'
            )
            self.bail_label.setText('')
    
    def display_law(self, law):
        """Отобразить информацию о статье."""
        self.article_header.setText(f'📜 Статья {law["article"]}: {law["title"]}')
        
        # Тег опасности
        severity_color = get_severity_color(law['severity'])
        self.severity_tag.setText(law['severity_label'])
        self.severity_tag.setStyleSheet(f"""
            font-size: 13px;
            font-weight: bold;
            color: {severity_color};
            background-color: {severity_color}22;
            padding: 5px 12px;
            border-radius: 12px;
            border: 1px solid {severity_color};
        """)
        
        self.description_text.setPlainText(law['description'])
        
        self.bail_label.setText(f'💵 Базовый залог: ${law["bail"]:,}'.replace(',', ' '))
        self.bail_label.setStyleSheet(f"""
            font-size: 16px;
            font-weight: bold;
            color: {COLORS['success']};
            padding: 10px;
            background-color: {COLORS['background']};
            border-radius: 8px;
        """)
    
    def calculate_bail(self):
        """Рассчитать общий залог."""
        input_text = self.calc_input.text().strip()
        
        if not input_text:
            self.result_table.setRowCount(0)
            self.total_label.setText('💰 Итого к оплате: $0')
            self.detail_label.setText('Введите номера статей для расчета')
            return
        
        # Разбить строку на номера статей
        articles = re.split(r'[,\s]+', input_text)
        articles = [a.strip() for a in articles if a.strip()]
        
        # Найти статьи и собрать данные
        found_laws = []
        not_found = []
        
        for article in articles:
            found = False
            for law in self.laws:
                if law['article'].lower() == article.lower():
                    found_laws.append(law)
                    found = True
                    break
            if not found:
                not_found.append(article)
        
        # Заполнить таблицу
        self.result_table.setRowCount(len(found_laws))
        total_bail = 0
        
        for i, law in enumerate(found_laws):
            # Статья
            article_item = QTableWidgetItem(law['article'])
            article_item.setTextAlignment(Qt.AlignCenter)
            self.result_table.setItem(i, 0, article_item)
            
            # Нарушение
            title_item = QTableWidgetItem(law['title'])
            self.result_table.setItem(i, 1, title_item)
            
            # Тяжесть
            severity_item = QTableWidgetItem(law['severity_label'])
            severity_item.setTextAlignment(Qt.AlignCenter)
            severity_color = get_severity_color(law['severity'])
            severity_item.setForeground(QColor(severity_color))
            self.result_table.setItem(i, 2, severity_item)
            
            # Залог
            bail_item = QTableWidgetItem(f'${law["bail"]:,}'.replace(',', ' '))
            bail_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.result_table.setItem(i, 3, bail_item)
            
            total_bail += law['bail']
        
        # Обновить итог
        self.total_label.setText(f'💰 Итого к оплате: ${total_bail:,}'.replace(',', ' '))
        
        # Детализация
        if found_laws:
            details = 'Нарушены статьи: ' + ', '.join([
                f'{law["article"]} ({law["title"]}, ${law["bail"]:,}'.replace(',', ' ') + ')'
                for law in found_laws
            ])
            if not_found:
                details += f'\n⚠️ Не найдены статьи: {", ".join(not_found)}'
            self.detail_label.setText(details)
        else:
            self.detail_label.setText(f'⚠️ Статьи не найдены: {", ".join(not_found)}')
    
    def change_opacity(self, value):
        """Изменить прозрачность окна."""
        opacity = value / 100.0
        self.setWindowOpacity(opacity)
        self.opacity_value_label.setText(f'{value}%')
    
    def setup_tray(self):
        """Настроить системный трей."""
        # Создаем иконку для трея (простая цветная иконка)
        pixmap = QPixmap(32, 32)
        pixmap.fill(QColor(COLORS['accent']))
        icon = QIcon(pixmap)
        
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(icon)
        self.tray_icon.setToolTip('Адвокат Хелпер - GTA 5 RP')
        
        # Меню трея
        tray_menu = QMenu()
        
        show_action = QAction('📖 Открыть', self)
        show_action.triggered.connect(self.show_window)
        tray_menu.addAction(show_action)
        
        tray_menu.addSeparator()
        
        quit_action = QAction('❌ Выход', self)
        quit_action.triggered.connect(self.quit_app)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.tray_activated)
        self.tray_icon.show()
    
    def tray_activated(self, reason):
        """Обработка клика по иконке в трее."""
        if reason == QSystemTrayIcon.DoubleClick:
            self.show_window()
    
    def show_window(self):
        """Показать окно."""
        self.show()
        self.activateWindow()
        self.raise_()
    
    def closeEvent(self, event):
        """Переопределить закрытие - сворачивать в трей."""
        event.ignore()
        self.hide()
        self.tray_icon.showMessage(
            'Адвокат Хелпер',
            'Приложение свернуто в трей. Дважды кликните для открытия.',
            QSystemTrayIcon.Information,
            2000
        )
    
    def quit_app(self):
        """Полный выход из приложения."""
        self.tray_icon.hide()
        QApplication.quit()
    
    def check_updates(self):
        """Проверить обновления (заглушка)."""
        QMessageBox.information(
            self,
            'Проверка обновлений',
            '✅ У вас установлена актуальная версия 1.0!\n\n'
            'Следите за обновлениями на форуме проекта.',
            QMessageBox.Ok
        )
    
    def contact_developer(self):
        """Связаться с разработчиком."""
        QDesktopServices.openUrl(QUrl('mailto:advocate.helper@example.com?subject=Адвокат Хелпер - Обратная связь'))


def main():
    """Точка входа в приложение."""
    app = QApplication(sys.argv)
    app.setApplicationName('Advocate Helper')
    app.setOrganizationName('GTA5RP Tools')
    
    # Установить палитру для темной темы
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
    
    window = AdvocateHelper()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
