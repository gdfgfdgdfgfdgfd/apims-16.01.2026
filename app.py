import tkinter as tk
from tkinter import ttk
import os
import sys
from PIL import Image, ImageTk


def resource_path(relative_path):
    """ Получает абсолютный путь к ресурсу для работы с PyInstaller """
    try:
        # PyInstaller создает временную папку в _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)


class SmartHomeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Умный дом")
        self.root.geometry("900x550")

        self.devices = {
            "lock": ("Эл.замок", "#FF6B6B"),
            "bulb": ("Умная лампочка", "#4ECDC4"),
            "heating": ("Система отопления", "#45B7D1"),
            "watering": ("Автополив растений", "#96CEB4")
        }

        self.images = {}
        self.button_images = {}
        self.load_or_create_images()
        self.create_menu()
        self.create_main_interface()

    def load_or_create_images(self):
        """Загружаем изображения из файлов или создаем простые"""
        for device_id, (name, color) in self.devices.items():
            # Большие изображения (280x180)
            big_file = f"{device_id}_big.png"
            big_path = resource_path(big_file)  # ИСПРАВЛЕНО

            if os.path.exists(big_path):  # ИСПРАВЛЕНО
                try:
                    img = Image.open(big_path).resize((280, 180))  # ИСПРАВЛЕНО
                    self.images[device_id] = ImageTk.PhotoImage(img)
                except Exception as e:
                    print(f"Ошибка загрузки {big_file}: {e}")
                    self.images[device_id] = self.create_simple_image(color, device_id.upper(), (280, 180))
            else:
                print(f"Файл не найден: {big_path}")  # Для отладки
                self.images[device_id] = self.create_simple_image(color, device_id.upper(), (280, 180))

            # Маленькие изображения для кнопок (35x35)
            icon_file = f"{device_id}_icon.png"
            icon_path = resource_path(icon_file)  # ИСПРАВЛЕНО

            if os.path.exists(icon_path):  # ИСПРАВЛЕНО
                try:
                    img = Image.open(icon_path).resize((35, 35))  # ИСПРАВЛЕНО
                    self.button_images[device_id] = ImageTk.PhotoImage(img)
                except Exception as e:
                    print(f"Ошибка загрузки {icon_file}: {e}")
                    self.button_images[device_id] = self.create_simple_image(color, "", (35, 35))
            else:
                print(f"Файл не найден: {icon_path}")  # Для отладки
                self.button_images[device_id] = self.create_simple_image(color, "", (35, 35))

    def create_simple_image(self, color, text, size):
        """Создаем простое цветное изображение если файла нет"""
        from PIL import ImageDraw
        img = Image.new('RGB', size, color)
        if text:
            draw = ImageDraw.Draw(img)
            draw.rectangle([10, 10, size[0] - 10, size[1] - 10], outline="white", width=2)
            draw.text((size[0] // 3, size[1] // 2 - 10), text, fill="white")
        return ImageTk.PhotoImage(img)

    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # Меню Файл
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Открыть")
        file_menu.add_command(label="Сохранить")
        file_menu.add_separator()
        file_menu.add_command(label="Закрыть", command=self.root.quit)

        # Меню Устройства
        devices_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Устройства", menu=devices_menu)

        for device_id, (name, _) in self.devices.items():
            device_menu = tk.Menu(devices_menu, tearoff=0)
            devices_menu.add_cascade(label=name, menu=device_menu)
            device_menu.add_command(label="Изображение",
                                    command=lambda d=device_id: self.show_device(d, "image"))
            device_menu.add_command(label="Характеристики",
                                    command=lambda d=device_id: self.show_device(d, "specs"))
            device_menu.add_command(label="Функции",
                                    command=lambda d=device_id: self.show_device(d, "functions"))

        # Меню Инструкция
        manual_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Инструкция", menu=manual_menu)
        for device_id, (name, _) in self.devices.items():
            manual_menu.add_command(label=name, command=lambda d=device_id: self.show_manual(d))

        # Меню Помощь
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Помощь", menu=help_menu)
        help_menu.add_command(label="О программе")

    def create_main_interface(self):
        # Левая часть - контент
        self.content_frame = tk.Frame(self.root, bg='white')
        self.content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Правая часть - кнопки
        right_frame = tk.Frame(self.root, width=200, bg='#f5f5f5')
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        right_frame.pack_propagate(False)

        tk.Label(right_frame, text="Устройства", font=("Arial", 12, "bold"),
                 bg='#f5f5f5').pack(pady=10)

        self.buttons = {}
        for device_id, (name, _) in self.devices.items():
            btn_frame = tk.Frame(right_frame, bg='#f5f5f5')
            btn_frame.pack(pady=3, padx=5)

            icon = tk.Label(btn_frame, image=self.button_images[device_id], bg='#f5f5f5')
            icon.pack(side=tk.LEFT)
            icon.bind("<Button-1>", lambda e, d=device_id: self.show_device(d, "functions"))

            btn = tk.Button(btn_frame, text=name, width=15,
                            command=lambda d=device_id: self.show_device(d, "functions"))
            btn.pack(side=tk.LEFT, padx=5)

            # Подсказка
            tip = f"Управление {name.lower()}"
            for widget in [btn, icon]:
                widget.bind("<Enter>", lambda e, t=tip: self.show_tip(e, t))
                widget.bind("<Leave>", lambda e: self.hide_tip())

            self.buttons[device_id] = btn

        self.show_welcome()

    def show_tip(self, event, text):
        self.tip = tk.Toplevel()
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry(f"+{event.x_root + 10}+{event.y_root + 10}")
        tk.Label(self.tip, text=text, bg="lightyellow",
                 font=("Arial", 9), padx=5, pady=3).pack()

    def hide_tip(self):
        if hasattr(self, 'tip'):
            self.tip.destroy()

    def show_welcome(self):
        for w in self.content_frame.winfo_children():
            w.destroy()

        tk.Label(self.content_frame, text="Умный дом",
                 font=("Arial", 18), bg='white').pack(pady=100)
        tk.Label(self.content_frame, text="Выберите устройство для управления",
                 font=("Arial", 12), bg='white').pack()

    def show_device(self, device_id, tab):
        # Подсветка кнопки
        for btn in self.buttons.values():
            btn.config(bg='SystemButtonFace')
        self.buttons[device_id].config(bg='lightblue')

        # Очистка и создание вкладок
        for w in self.content_frame.winfo_children():
            w.destroy()

        notebook = ttk.Notebook(self.content_frame)
        notebook.pack(fill=tk.BOTH, expand=True)

        tabs = ["Изображение", "Характеристики", "Функции"]
        frames = [tk.Frame(notebook, bg='white') for _ in tabs]

        for i, (tab_name, frame) in enumerate(zip(tabs, frames)):
            notebook.add(frame, text=tab_name)
            self.fill_tab(frame, device_id, i)

        # Показать нужную вкладку
        tab_idx = {"image": 0, "specs": 1, "functions": 2}[tab]
        notebook.select(tab_idx)

    def fill_tab(self, frame, device_id, tab_idx):
        if tab_idx == 0:  # Изображение
            tk.Label(frame, image=self.images[device_id], bg='white').pack(pady=40)
            tk.Label(frame, text=self.devices[device_id][0],
                     font=("Arial", 14), bg='white').pack()

        elif tab_idx == 1:  # Характеристики
            specs = {
                "lock": "• Электромеханический замок\n• Питание: 12V DC\n• Защита: IP54\n• Управление: Wi-Fi/Bluetooth\n• Автономность: 6 мес",
                "bulb": "• Мощность: 9W (эквивалент 60W)\n• Цвета: 16 млн оттенков\n• Цвет. температура: 2700K-6500K\n• Управление: Wi-Fi\n• Срок службы: 25 000ч",
                "heating": "• Тип: Электрический конвектор\n• Мощность: 2000W\n• Площадь обогрева: 25 м²\n• Термостат: электронный\n• Управление: Wi-Fi",
                "watering": "• Ёмкость бака: 10 литров\n• Питание: 5V USB\n• Длительность полива: 1-60 мин\n• Интервалы: 1ч-30дн\n• Датчики: влажности почвы"
            }
            tk.Label(frame, text=specs[device_id],
                     font=("Arial", 11), justify=tk.LEFT, bg='white').pack(pady=40, padx=20)

        else:  # Функции
            funcs = {
                "lock": ["Дистанционное открытие/закрытие", "Временные ключи для гостей", "Автоматическая блокировка",
                         "Журнал событий", "Интеграция с видеонаблюдением"],
                "bulb": ["Регулировка яркости", "Изменение цвета", "Таймеры включения/выключения",
                         "Голосовое управление", "Сценарии освещения"],
                "heating": ["Программирование по дням недели", "Удаленное управление", "Экономичный режим",
                            "Геолокация", "Мониторинг потребления"],
                "watering": ["Автоматический полив по расписанию", "Ручной полив", "Контроль влажности почвы",
                             "Календарь полива", "Оповещения"]
            }
            for func in funcs[device_id]:
                tk.Label(frame, text=f"• {func}",
                         font=("Arial", 11), bg='white', anchor='w').pack(anchor='w', padx=40, pady=4)

    def show_manual(self, device_id):
        manual = tk.Toplevel(self.root)
        manual.title(f"Инструкция: {self.devices[device_id][0]}")
        manual.geometry("400x300")

        texts = {
            "lock": "ИНСТРУКЦИЯ: ЭЛЕКТРОННЫЙ ЗАМОК\n\n1. Установите приложение\n2. Подключите замок\n3. Настройте доступ\n4. Создайте пользователей\n5. Настройте автоблокировку",
            "bulb": "ИНСТРУКЦИЯ: УМНАЯ ЛАМПОЧКА\n\n1. Вкрутите лампочку\n2. Подключите через приложение\n3. Настройте цвета\n4. Создайте сценарии\n5. Настройте таймеры",
            "heating": "ИНСТРУКЦИЯ: СИСТЕМА ОТОПЛЕНИЯ\n\n1. Установите обогреватель\n2. Подключите к Wi-Fi\n3. Задайте температуру\n4. Настройте расписание\n5. Используйте удаленно",
            "watering": "ИНСТРУКЦИЯ: АВТОПОЛИВ\n\n1. Установите систему\n2. Настройте расписание\n3. Укажите растения\n4. Настройте датчики\n5. Контролируйте полив"
        }

        tk.Label(manual, text=texts[device_id], justify=tk.LEFT,
                 padx=20, pady=20, font=("Arial", 10)).pack(fill=tk.BOTH, expand=True)
        tk.Button(manual, text="Закрыть",
                  command=manual.destroy).pack(pady=10)


if __name__ == "__main__":
    root = tk.Tk()
    app = SmartHomeApp(root)
    root.mainloop()