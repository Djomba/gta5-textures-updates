#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Адвокат Хелпер (Advocate Helper) для GTA 5 RP
Версия: 1.0
Описание: Помощник для игроков GTA 5 RP в изучении законов San Andreas
"""

import sys
import json
import re
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QLineEdit, 
                             QTextEdit, QTabWidget, QSlider, QSystemTrayIcon,
                             QMenu, QAction, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox)
from PyQt5.QtCore import Qt, QPoint
from PyQt5.QtGui import QFont, QIcon, QPalette, QColor

# Константы цветовой схемы
BG_COLOR = "#0a1929"
ACCENT_COLOR = "#2d5aa0"
ACCENT_LIGHT = "#3b82f6"
TEXT_COLOR = "#f0f9ff"
LOW_SEVERITY = "#10b981"
DANGEROUS_SEVERITY = "#f59e0b"
HIGH_SEVERITY = "#ef4444"


class AdvocateHelper(QMainWindow):
    """Основное окно приложения"""
    
    def __init__(self):
        super().__init__()
        self.laws_data = []
        self.load_laws()
        self.init_ui()
        self.setup_tray()
        self.oldPos = None
        
    def load_laws(self):
        """Загрузка законов из JSON файла"""
        try:
            with open('laws.json', 'r', encoding='utf-8') as f:
                self.laws_data = json.load(f)
        except FileNotFoundError:
            QMessageBox.critical(self, "Ошибка", 
                               "Файл laws.json не найден! Приложение может работать некорректно.")
            self.laws_data = []
        except json.JSONDecodeError:
            QMessageBox.critical(self, "Ошибка", 
                               "Ошибка чтения laws.json! Проверьте формат файла.")
            self.laws_data = []
    
    def init_ui(self):
        """Инициализация интерфейса"""
        self.setWindowTitle("Адвокат Хелпер v1.0")
        self.setGeometry(100, 100, 600, 500)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)
        
        # Устанавливаем начальную прозрачность
        self.setWindowOpacity(0.95)
        
        # Применяем стили
        self.apply_styles()
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Заголовок окна (для перетаскивания)
        self.create_title_bar(main_layout)
        
        # Слайдер прозрачности
        self.create_opacity_slider(main_layout)
        
        # Вкладки
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(f"""
            QTabWidget::pane {{
                border: none;
                background-color: {BG_COLOR};
            }}
            QTabBar::tab {{
                background-color: {ACCENT_COLOR};
                color: {TEXT_COLOR};
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
                font-size: 13px;
                font-weight: bold;
            }}
            QTabBar::tab:selected {{
                background-color: {ACCENT_LIGHT};
            }}
            QTabBar::tab:hover {{
                background-color: {ACCENT_LIGHT};
            }}
        """)
        
        # Создаем вкладки
        self.create_law_reader_tab()
        self.create_bail_calculator_tab()
        self.create_about_tab()
        
        main_layout.addWidget(self.tabs)
        
    def create_title_bar(self, layout):
        """Создание заголовка окна"""
        title_bar = QWidget()
        title_bar.setStyleSheet(f"""
            background-color: {ACCENT_COLOR};
            padding: 5px;
        """)
        title_bar.setFixedHeight(40)
        
        title_layout = QHBoxLayout(title_bar)
        title_layout.setContentsMargins(10, 0, 10, 0)
        
        # Заголовок
        title_label = QLabel("⚖️ Адвокат Хелпер v1.0")
        title_label.setStyleSheet(f"color: {TEXT_COLOR}; font-size: 14px; font-weight: bold;")
        title_layout.addWidget(title_label)
        
        title_layout.addStretch()
        
        # Кнопка сворачивания
        minimize_btn = QPushButton("−")
        minimize_btn.setFixedSize(30, 30)
        minimize_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {TEXT_COLOR};
                font-size: 20px;
                font-weight: bold;
                border: none;
                border-radius: 5px;
            }}
            QPushButton:hover {{
                background-color: {ACCENT_LIGHT};
            }}
        """)
        minimize_btn.clicked.connect(self.showMinimized)
        title_layout.addWidget(minimize_btn)
        
        # Кнопка закрытия (в трей)
        close_btn = QPushButton("×")
        close_btn.setFixedSize(30, 30)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {TEXT_COLOR};
                font-size: 24px;
                font-weight: bold;
                border: none;
                border-radius: 5px;
            }}
            QPushButton:hover {{
                background-color: #ef4444;
            }}
        """)
        close_btn.clicked.connect(self.hide_to_tray)
        title_layout.addWidget(close_btn)
        
        layout.addWidget(title_bar)
        
        # Сохраняем для перетаскивания
        self.title_bar = title_bar
    
    def create_opacity_slider(self, layout):
        """Создание слайдера прозрачности"""
        opacity_widget = QWidget()
        opacity_widget.setStyleSheet(f"background-color: {BG_COLOR}; padding: 10px;")
        opacity_layout = QHBoxLayout(opacity_widget)
        
        label = QLabel("Прозрачность:")
        label.setStyleSheet(f"color: {TEXT_COLOR}; font-size: 12px;")
        opacity_layout.addWidget(label)
        
        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setMinimum(20)
        self.opacity_slider.setMaximum(100)
        self.opacity_slider.setValue(95)
        self.opacity_slider.setStyleSheet(f"""
            QSlider::groove:horizontal {{
                border: 1px solid {ACCENT_COLOR};
                height: 8px;
                background: {ACCENT_COLOR};
                border-radius: 4px;
            }}
            QSlider::handle:horizontal {{
                background: {ACCENT_LIGHT};
                border: 1px solid {TEXT_COLOR};
                width: 18px;
                margin: -5px 0;
                border-radius: 9px;
            }}
        """)
        self.opacity_slider.valueChanged.connect(self.change_opacity)
        opacity_layout.addWidget(self.opacity_slider)
        
        self.opacity_label = QLabel("95%")
        self.opacity_label.setStyleSheet(f"color: {TEXT_COLOR}; font-size: 12px; min-width: 40px;")
        opacity_layout.addWidget(self.opacity_label)
        
        layout.addWidget(opacity_widget)
    
    def change_opacity(self, value):
        """Изменение прозрачности окна"""
        opacity = value / 100.0
        self.setWindowOpacity(opacity)
        self.opacity_label.setText(f"{value}%")
    
    def create_law_reader_tab(self):
        """Вкладка: Читать Закон"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Заголовок
        title = QLabel("📖 Поиск по статьям закона")
        title.setStyleSheet(f"color: {TEXT_COLOR}; font-size: 16px; font-weight: bold;")
        layout.addWidget(title)
        
        # Поле ввода
        input_layout = QHBoxLayout()
        
        label = QLabel("Номер статьи:")
        label.setStyleSheet(f"color: {TEXT_COLOR}; font-size: 13px;")
        input_layout.addWidget(label)
        
        self.law_input = QLineEdit()
        self.law_input.setPlaceholderText("Например: 17.3")
        self.law_input.setStyleSheet(self.get_input_style())
        self.law_input.returnPressed.connect(self.search_law)
        input_layout.addWidget(self.law_input)
        
        search_btn = QPushButton("🔍 Найти")
        search_btn.setStyleSheet(self.get_button_style())
        search_btn.clicked.connect(self.search_law)
        input_layout.addWidget(search_btn)
        
        layout.addLayout(input_layout)
        
        # Область результата
        self.law_result = QTextEdit()
        self.law_result.setReadOnly(True)
        self.law_result.setStyleSheet(f"""
            QTextEdit {{
                background-color: #1a2332;
                color: {TEXT_COLOR};
                border: 2px solid {ACCENT_COLOR};
                border-radius: 8px;
                padding: 15px;
                font-size: 13px;
                line-height: 1.6;
            }}
        """)
        self.law_result.setHtml(f"""
            <div style='color: {TEXT_COLOR}; text-align: center; padding-top: 50px;'>
                <p style='font-size: 14px; color: #64748b;'>
                    Введите номер статьи для поиска информации<br><br>
                    Пример: 17.3, 17.6 и т.д.
                </p>
            </div>
        """)
        layout.addWidget(self.law_result)
        
        self.tabs.addTab(tab, "📖 Читать Закон")
    
    def create_bail_calculator_tab(self):
        """Вкладка: Калькулятор Залога"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Заголовок
        title = QLabel("🧮 Калькулятор залога")
        title.setStyleSheet(f"color: {TEXT_COLOR}; font-size: 16px; font-weight: bold;")
        layout.addWidget(title)
        
        # Поле ввода
        input_layout = QHBoxLayout()
        
        label = QLabel("Статьи:")
        label.setStyleSheet(f"color: {TEXT_COLOR}; font-size: 13px;")
        input_layout.addWidget(label)
        
        self.calc_input = QLineEdit()
        self.calc_input.setPlaceholderText("Например: 17.3 17.6 или 17.3, 17.6")
        self.calc_input.setStyleSheet(self.get_input_style())
        self.calc_input.returnPressed.connect(self.calculate_bail)
        input_layout.addWidget(self.calc_input)
        
        calc_btn = QPushButton("💰 Рассчитать")
        calc_btn.setStyleSheet(self.get_button_style())
        calc_btn.clicked.connect(self.calculate_bail)
        input_layout.addWidget(calc_btn)
        
        layout.addLayout(input_layout)
        
        # Таблица результатов
        self.calc_table = QTableWidget()
        self.calc_table.setColumnCount(4)
        self.calc_table.setHorizontalHeaderLabels(["Статья", "Нарушение", "Тяжесть", "Залог"])
        self.calc_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.calc_table.setStyleSheet(f"""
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
                padding: 8px;
                border: none;
                font-weight: bold;
                font-size: 12px;
            }}
            QTableWidget::item {{
                padding: 8px;
            }}
        """)
        layout.addWidget(self.calc_table)
        
        # Итоговая сумма
        self.total_label = QLabel("Итого к оплате: $0")
        self.total_label.setStyleSheet(f"""
            color: {ACCENT_LIGHT};
            font-size: 18px;
            font-weight: bold;
            padding: 10px;
            background-color: #1a2332;
            border: 2px solid {ACCENT_LIGHT};
            border-radius: 8px;
        """)
        self.total_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.total_label)
        
        # Детализация
        self.detail_label = QLabel("")
        self.detail_label.setStyleSheet(f"""
            color: {TEXT_COLOR};
            font-size: 12px;
            padding: 10px;
            background-color: #1a2332;
            border: 2px solid {ACCENT_COLOR};
            border-radius: 8px;
        """)
        self.detail_label.setWordWrap(True)
        layout.addWidget(self.detail_label)
        
        self.tabs.addTab(tab, "🧮 Калькулятор")
    
    def create_about_tab(self):
        """Вкладка: О программе"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Контент
        about_text = QTextEdit()
        about_text.setReadOnly(True)
        about_text.setStyleSheet(f"""
            QTextEdit {{
                background-color: {BG_COLOR};
                color: {TEXT_COLOR};
                border: none;
                font-size: 13px;
            }}
        """)
        
        about_html = f"""
        <div style='color: {TEXT_COLOR}; padding: 20px;'>
            <h1 style='color: {ACCENT_LIGHT}; text-align: center;'>⚖️ Адвокат Хелпер</h1>
            <h3 style='color: {TEXT_COLOR}; text-align: center; margin-top: 5px;'>Версия 1.0</h3>
            
            <hr style='border: 1px solid {ACCENT_COLOR}; margin: 20px 0;'>
            
            <h3 style='color: {ACCENT_LIGHT};'>📋 Назначение программы:</h3>
            <p style='line-height: 1.8;'>
                Программа создана для помощи игрокам проектов <b>GTA 5 RolePlay</b> 
                (в частности, сервера <b>Murrieta</b>) в оперативном доступе к 
                <b>Уголовному Кодексу штата San Andreas</b> и расчету судебных издержек.
            </p>
            
            <p style='background-color: #1a2332; padding: 15px; border-left: 4px solid {HIGH_SEVERITY}; 
                      border-radius: 5px; margin: 15px 0;'>
                <b>⚠️ Важно:</b> Помните, что точная трактовка закона и окончательный 
                приговор всегда остаются за судьей! Данная программа носит 
                справочно-информационный характер.
            </p>
            
            <h3 style='color: {ACCENT_LIGHT};'>🔍 Возможности:</h3>
            <ul style='line-height: 2;'>
                <li><b>Поиск по статьям</b> - быстрый доступ к текстам законов</li>
                <li><b>Калькулятор залога</b> - автоматический расчет суммы</li>
                <li><b>Оценка тяжести</b> - визуальное определение опасности нарушения</li>
                <li><b>Работа поверх игры</b> - не мешает геймплею</li>
            </ul>
            
            <hr style='border: 1px solid {ACCENT_COLOR}; margin: 20px 0;'>
            
            <p style='color: #64748b; font-size: 11px; text-align: center;'>
                Законы актуальны на Декабрь 2025<br>
                Актуальную версию УК всегда можно найти на официальном форуме проекта
            </p>
            
            <div style='text-align: center; margin-top: 30px;'>
                <p style='color: {ACCENT_LIGHT}; font-size: 12px;'>
                    💡 <b>Совет:</b> Используйте слайдер прозрачности для настройки видимости окна
                </p>
            </div>
        </div>
        """
        
        about_text.setHtml(about_html)
        layout.addWidget(about_text)
        
        # Кнопки
        btn_layout = QHBoxLayout()
        
        update_btn = QPushButton("🔄 Проверить обновления")
        update_btn.setStyleSheet(self.get_button_style())
        update_btn.clicked.connect(self.check_updates)
        btn_layout.addWidget(update_btn)
        
        admin_btn = QPushButton("⚙️ Открыть Админку")
        admin_btn.setStyleSheet(self.get_button_style())
        admin_btn.clicked.connect(self.open_admin)
        btn_layout.addWidget(admin_btn)
        
        layout.addLayout(btn_layout)
        
        self.tabs.addTab(tab, "ℹ️ О программе")
    
    def search_law(self):
        """Поиск закона по номеру статьи"""
        article = self.law_input.text().strip()
        
        if not article:
            self.law_result.setHtml(f"""
                <div style='color: {HIGH_SEVERITY}; padding: 20px;'>
                    <p style='font-size: 14px;'>⚠️ Введите номер статьи!</p>
                </div>
            """)
            return
        
        # Поиск в базе данных
        law = None
        for item in self.laws_data:
            if item['article'] == article:
                law = item
                break
        
        if law:
            severity_color = self.get_severity_color(law['severity'])
            
            result_html = f"""
            <div style='color: {TEXT_COLOR};'>
                <h2 style='color: {ACCENT_LIGHT}; margin-bottom: 10px;'>
                    Статья {law['article']}
                    <span style='background-color: {severity_color}; padding: 3px 10px; 
                                 border-radius: 5px; font-size: 12px; margin-left: 10px;'>
                        {law['severity_label']}
                    </span>
                </h2>
                
                <h3 style='color: {TEXT_COLOR}; margin: 15px 0;'>{law['title']}</h3>
                
                <div style='background-color: #1a2332; padding: 15px; border-radius: 8px; 
                            border-left: 4px solid {ACCENT_LIGHT}; margin: 15px 0;'>
                    <p style='line-height: 1.8;'>{law['description']}</p>
                </div>
                
                <div style='background-color: #1a2332; padding: 15px; border-radius: 8px; 
                            margin-top: 20px;'>
                    <p style='font-size: 16px; color: {ACCENT_LIGHT};'>
                        <b>💰 Базовая сумма залога:</b> 
                        <span style='color: {LOW_SEVERITY}; font-size: 20px;'>${law['bail']:,}</span>
                    </p>
                </div>
            </div>
            """
            
            self.law_result.setHtml(result_html)
        else:
            self.law_result.setHtml(f"""
                <div style='color: {HIGH_SEVERITY}; padding: 20px;'>
                    <h3>❌ Статья не найдена</h3>
                    <p style='color: {TEXT_COLOR}; margin-top: 15px;'>
                        Статья <b>{article}</b> отсутствует в базе данных.<br>
                        Проверьте правильность ввода или обратитесь к администратору.
                    </p>
                </div>
            """)
    
    def calculate_bail(self):
        """Расчет залога по нескольким статьям"""
        articles_input = self.calc_input.text().strip()
        
        if not articles_input:
            QMessageBox.warning(self, "Внимание", "Введите номера статей!")
            return
        
        # Парсим статьи (разделители: запятая, пробел)
        articles = re.split(r'[,\s]+', articles_input)
        articles = [a.strip() for a in articles if a.strip()]
        
        # Ищем законы
        found_laws = []
        not_found = []
        
        for article in articles:
            law = None
            for item in self.laws_data:
                if item['article'] == article:
                    law = item
                    break
            
            if law:
                found_laws.append(law)
            else:
                not_found.append(article)
        
        # Заполняем таблицу
        self.calc_table.setRowCount(len(found_laws))
        total_bail = 0
        
        for i, law in enumerate(found_laws):
            severity_color = self.get_severity_color(law['severity'])
            
            # Статья
            item_article = QTableWidgetItem(law['article'])
            item_article.setForeground(QColor(ACCENT_LIGHT))
            self.calc_table.setItem(i, 0, item_article)
            
            # Нарушение
            item_title = QTableWidgetItem(law['title'])
            self.calc_table.setItem(i, 1, item_title)
            
            # Тяжесть
            item_severity = QTableWidgetItem(law['severity_label'])
            item_severity.setForeground(QColor(severity_color))
            self.calc_table.setItem(i, 2, item_severity)
            
            # Залог
            item_bail = QTableWidgetItem(f"${law['bail']:,}")
            item_bail.setForeground(QColor(LOW_SEVERITY))
            self.calc_table.setItem(i, 3, item_bail)
            
            total_bail += law['bail']
        
        # Итого
        self.total_label.setText(f"Итого к оплате: ${total_bail:,}")
        
        # Детализация
        if found_laws:
            detail_parts = []
            for law in found_laws:
                detail_parts.append(f"{law['article']} ({law['title']}, ${law['bail']:,})")
            
            detail_text = "Нарушены статьи: " + ", ".join(detail_parts)
            detail_text += f"\n\n💵 Общая сумма залога: ${total_bail:,}"
            
            if not_found:
                detail_text += f"\n\n⚠️ Не найдены статьи: {', '.join(not_found)}"
            
            self.detail_label.setText(detail_text)
        else:
            self.detail_label.setText("⚠️ Ни одна из введенных статей не найдена в базе данных.")
    
    def check_updates(self):
        """Проверка обновлений (заглушка)"""
        QMessageBox.information(self, "Обновления", 
                               "У вас установлена последняя версия программы!\n\nВерсия 1.0")
    
    def open_admin(self):
        """Открытие админки"""
        import subprocess
        import os
        
        admin_file = 'admin.py'
        if os.path.exists(admin_file):
            try:
                subprocess.Popen([sys.executable, admin_file])
                QMessageBox.information(self, "Админка", 
                                       "Админ-панель открыта в новом окне!")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", 
                                   f"Не удалось открыть админку:\n{str(e)}")
        else:
            QMessageBox.warning(self, "Ошибка", 
                               f"Файл {admin_file} не найден!")
    
    def get_severity_color(self, severity):
        """Получить цвет по уровню тяжести"""
        colors = {
            'low': LOW_SEVERITY,
            'dangerous': DANGEROUS_SEVERITY,
            'high': HIGH_SEVERITY
        }
        return colors.get(severity, TEXT_COLOR)
    
    def get_input_style(self):
        """Стиль для полей ввода"""
        return f"""
            QLineEdit {{
                background-color: #1a2332;
                color: {TEXT_COLOR};
                border: 2px solid {ACCENT_COLOR};
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
            }}
            QLineEdit:focus {{
                border: 2px solid {ACCENT_LIGHT};
            }}
        """
    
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
    
    def apply_styles(self):
        """Применение глобальных стилей"""
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {BG_COLOR};
            }}
            QWidget {{
                background-color: {BG_COLOR};
                color: {TEXT_COLOR};
            }}
        """)
    
    def setup_tray(self):
        """Настройка системного трея"""
        self.tray_icon = QSystemTrayIcon(self)
        
        # Используем стандартную иконку (можно заменить на custom)
        self.tray_icon.setIcon(self.style().standardIcon(self.style().SP_FileDialogInfoView))
        
        # Меню трея
        tray_menu = QMenu()
        
        show_action = QAction("Показать", self)
        show_action.triggered.connect(self.show)
        tray_menu.addAction(show_action)
        
        quit_action = QAction("Выход", self)
        quit_action.triggered.connect(QApplication.quit)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.tray_icon_activated)
        self.tray_icon.show()
    
    def hide_to_tray(self):
        """Скрыть в трей"""
        self.hide()
        self.tray_icon.showMessage(
            "Адвокат Хелпер",
            "Программа свернута в трей. Дважды кликните на иконку для восстановления.",
            QSystemTrayIcon.Information,
            2000
        )
    
    def tray_icon_activated(self, reason):
        """Обработка клика по иконке в трее"""
        if reason == QSystemTrayIcon.DoubleClick:
            self.show()
            self.activateWindow()
    
    def mousePressEvent(self, event):
        """Начало перетаскивания окна"""
        if event.button() == Qt.LeftButton:
            # Проверяем, что клик в области заголовка
            if self.title_bar.geometry().contains(event.pos()):
                self.oldPos = event.globalPos()
    
    def mouseMoveEvent(self, event):
        """Перетаскивание окна"""
        if event.buttons() == Qt.LeftButton and self.oldPos:
            delta = QPoint(event.globalPos() - self.oldPos)
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.oldPos = event.globalPos()
    
    def mouseReleaseEvent(self, event):
        """Окончание перетаскивания"""
        self.oldPos = None
    
    def closeEvent(self, event):
        """Обработка закрытия окна"""
        event.ignore()
        self.hide_to_tray()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Адвокат Хелпер")
    
    window = AdvocateHelper()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
