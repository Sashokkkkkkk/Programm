# Сервис аренды автомобилей - Версия 2 (GUI, SQLite) с добавлением автомобилей
# Назначение: Демонстрация работы с графическим интерфейсом и базой данных.

import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class CarRentalDB:
    """Класс для работы с базой данных SQLite."""
    def __init__(self, db_name='car_rental.db'):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()
        self.insert_sample_data()

    def create_tables(self):
        """Создает таблицы в базе данных, если они не существуют."""
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS cars (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                brand TEXT NOT NULL,
                model TEXT NOT NULL,
                year INTEGER NOT NULL,
                price_per_day INTEGER NOT NULL,
                is_available BOOLEAN DEFAULT TRUE
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS rentals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                car_id INTEGER NOT NULL,
                customer_name TEXT NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT,
                total_cost INTEGER,
                FOREIGN KEY (car_id) REFERENCES cars (id)
            )
        ''')
        self.conn.commit()

    def insert_sample_data(self):
        """Добавляет тестовые данные при первом запуске."""
        sample_cars = [
            ('Toyota', 'Camry', 2020, 2500),
            ('Hyundai', 'Solaris', 2021, 1800),
            ('BMW', 'X5', 2019, 5500),
            ('Lada', 'Vesta', 2022, 1200),
            ('Kia', 'Rio', 2023, 1900)
        ]
        
        self.cursor.execute("SELECT COUNT(*) FROM cars")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.executemany('''
                INSERT INTO cars (brand, model, year, price_per_day)
                VALUES (?, ?, ?, ?)
            ''', sample_cars)
            self.conn.commit()
            print("Тестовые данные добавлены в базу")

    def get_available_cars(self):
        """Возвращает список доступных автомобилей."""
        self.cursor.execute("SELECT * FROM cars WHERE is_available = TRUE")
        return self.cursor.fetchall()

    def get_all_cars(self):
        """Возвращает список всех автомобилей."""
        self.cursor.execute("SELECT * FROM cars ORDER BY id")
        return self.cursor.fetchall()

    def add_car(self, brand, model, year, price_per_day):
        """Добавляет новый автомобиль в базу данных."""
        try:
            self.cursor.execute('''
                INSERT INTO cars (brand, model, year, price_per_day)
                VALUES (?, ?, ?, ?)
            ''', (brand, model, year, price_per_day))
            self.conn.commit()
            return True, "Автомобиль успешно добавлен!"
        except sqlite3.Error as e:
            self.conn.rollback()
            return False, f"Ошибка при добавлении автомобиля: {e}"

    def delete_car(self, car_id):
        """Удаляет автомобиль из базы данных."""
        try:
            # Проверяем, не арендован ли автомобиль в данный момент
            self.cursor.execute("SELECT is_available FROM cars WHERE id = ?", (car_id,))
            result = self.cursor.fetchone()
            
            if not result:
                return False, "Автомобиль с таким ID не найден"
            
            if not result[0]:  # Если автомобиль арендован
                return False, "Нельзя удалить арендованный автомобиль!"
            
            self.cursor.execute("DELETE FROM cars WHERE id = ?", (car_id,))
            self.conn.commit()
            return True, "Автомобиль успешно удален!"
        except sqlite3.Error as e:
            self.conn.rollback()
            return False, f"Ошибка при удалении автомобиля: {e}"

    def rent_car(self, car_id, customer_name, days):
        """Арендует автомобиль."""
        self.cursor.execute("SELECT price_per_day FROM cars WHERE id = ?", (car_id,))
        car = self.cursor.fetchone()
        if not car:
            return False, "Автомобиль не найден"
        price_per_day = car[0]
        total_cost = days * price_per_day
        start_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        try:
            self.cursor.execute("UPDATE cars SET is_available = FALSE WHERE id = ?", (car_id,))
            self.cursor.execute('''
                INSERT INTO rentals (car_id, customer_name, start_date, total_cost)
                VALUES (?, ?, ?, ?)
            ''', (car_id, customer_name, start_date, total_cost))
            self.conn.commit()
            return True, f"Аренда оформлена. Стоимость: {total_cost} руб."
        except sqlite3.Error as e:
            self.conn.rollback()
            return False, f"Ошибка базы данных: {e}"

    def return_car(self, car_id):
        """Возвращает автомобиль."""
        try:
            self.cursor.execute("UPDATE cars SET is_available = TRUE WHERE id = ?", (car_id,))
            end_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.cursor.execute('''
                UPDATE rentals SET end_date = ?
                WHERE car_id = ? AND end_date IS NULL
            ''', (end_date, car_id))
            self.conn.commit()
            return True, "Автомобиль возвращен."
        except sqlite3.Error as e:
            self.conn.rollback()
            return False, f"Ошибка базы данных: {e}"

    def __del__(self):
        """Закрывает соединение с БД при удалении объекта."""
        if self.conn:
            self.conn.close()

class AddCarWindow:
    """Окно для добавления нового автомобиля."""
    def __init__(self, parent, db, update_callback):
        self.parent = parent
        self.db = db
        self.update_callback = update_callback
        
        self.window = tk.Toplevel(parent)
        self.window.title("Добавить новый автомобиль")
        self.window.geometry("400x300")
        self.window.resizable(False, False)
        
        self.create_widgets()

    def create_widgets(self):
        """Создает элементы интерфейса для добавления автомобиля."""
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.pack(fill="both", expand=True)

        # Поле для марки автомобиля
        ttk.Label(main_frame, text="Марка автомобиля:").grid(row=0, column=0, sticky="w", pady=5)
        self.brand_entry = ttk.Entry(main_frame, width=30)
        self.brand_entry.grid(row=0, column=1, pady=5, padx=(10, 0))

        # Поле для модели автомобиля
        ttk.Label(main_frame, text="Модель автомобиля:").grid(row=1, column=0, sticky="w", pady=5)
        self.model_entry = ttk.Entry(main_frame, width=30)
        self.model_entry.grid(row=1, column=1, pady=5, padx=(10, 0))

        # Поле для года выпуска
        ttk.Label(main_frame, text="Год выпуска:").grid(row=2, column=0, sticky="w", pady=5)
        self.year_entry = ttk.Entry(main_frame, width=30)
        self.year_entry.grid(row=2, column=1, pady=5, padx=(10, 0))

        # Поле для цены аренды за день
        ttk.Label(main_frame, text="Цена аренды (руб./день):").grid(row=3, column=0, sticky="w", pady=5)
        self.price_entry = ttk.Entry(main_frame, width=30)
        self.price_entry.grid(row=3, column=1, pady=5, padx=(10, 0))

        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)

        ttk.Button(button_frame, text="Добавить автомобиль", 
                  command=self.add_car).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Отмена", 
                  command=self.window.destroy).pack(side="left", padx=5)

    def add_car(self):
        """Обрабатывает добавление нового автомобиля."""
        brand = self.brand_entry.get().strip()
        model = self.model_entry.get().strip()
        year_str = self.year_entry.get().strip()
        price_str = self.price_entry.get().strip()

        # Валидация данных
        if not brand or not model:
            messagebox.showerror("Ошибка", "Поля 'Марка' и 'Модель' обязательны для заполнения!")
            return

        try:
            year = int(year_str)
            if year < 1900 or year > datetime.now().year + 1:
                raise ValueError("Некорректный год")
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректный год выпуска!")
            return

        try:
            price = int(price_str)
            if price <= 0:
                raise ValueError("Цена должна быть положительной")
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректную цену аренды!")
            return

        # Добавление автомобиля в базу данных
        success, message = self.db.add_car(brand, model, year, price)
        if success:
            messagebox.showinfo("Успех", message)
            self.window.destroy()
            self.update_callback()  # Обновляем список автомобилей в главном окне
        else:
            messagebox.showerror("Ошибка", message)

class CarRentalApp:
    """Класс для графического интерфейса."""
    def __init__(self, root):
        self.db = CarRentalDB()
        self.root = root
        self.root.title("Сервис аренды автомобилей (v2.0) - Управление автопарком")
        self.root.geometry("900x600")
        self.create_widgets()
        self.update_car_list()

    def create_widgets(self):
        """Создает элементы интерфейса."""
        # Фрейм для списка автомобилей
        list_frame = ttk.LabelFrame(self.root, text="Автомобили в автопарке")
        list_frame.pack(padx=10, pady=10, fill="both", expand=True)

        # Таблица (Treeview) для отображения автомобилей
        columns = ("ID", "Марка", "Модель", "Год", "Цена/день", "Статус")
        self.car_tree = ttk.Treeview(list_frame, columns=columns, show="headings")
        
        # Настройка колонок
        column_widths = {"ID": 50, "Марка": 120, "Модель": 120, "Год": 80, "Цена/день": 100, "Статус": 120}
        for col in columns:
            self.car_tree.heading(col, text=col)
            self.car_tree.column(col, width=column_widths[col])
        
        # Scrollbar для таблицы
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.car_tree.yview)
        self.car_tree.configure(yscrollcommand=scrollbar.set)
        
        self.car_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Фрейм для управления автопарком
        management_frame = ttk.LabelFrame(self.root, text="Управление автопарком")
        management_frame.pack(padx=10, pady=5, fill="x")

        ttk.Button(management_frame, text="Добавить автомобиль", 
                  command=self.open_add_car_window).pack(side="left", padx=5, pady=5)
        ttk.Button(management_frame, text="Удалить автомобиль", 
                  command=self.delete_car).pack(side="left", padx=5, pady=5)
        ttk.Button(management_frame, text="Обновить список", 
                  command=self.update_car_list).pack(side="left", padx=5, pady=5)

        # Фрейм для управления арендой
        rental_frame = ttk.LabelFrame(self.root, text="Управление арендой")
        rental_frame.pack(padx=10, pady=5, fill="x")

        ttk.Label(rental_frame, text="ID авто:").grid(row=0, column=0, padx=5, pady=5)
        self.car_id_entry = ttk.Entry(rental_frame, width=10)
        self.car_id_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(rental_frame, text="Имя клиента:").grid(row=0, column=2, padx=5, pady=5)
        self.customer_entry = ttk.Entry(rental_frame, width=20)
        self.customer_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(rental_frame, text="Дни:").grid(row=0, column=4, padx=5, pady=5)
        self.days_entry = ttk.Entry(rental_frame, width=10)
        self.days_entry.grid(row=0, column=5, padx=5, pady=5)

        ttk.Button(rental_frame, text="Арендовать", command=self.rent_car).grid(row=0, column=6, padx=5, pady=5)
        ttk.Button(rental_frame, text="Вернуть", command=self.return_car).grid(row=0, column=7, padx=5, pady=5)

        # Фрейм для эксперимента и статистики
        stats_frame = ttk.LabelFrame(self.root, text="Статистика и аналитика")
        stats_frame.pack(padx=10, pady=5, fill="x")

        ttk.Button(stats_frame, text="Рассчитать выручку", 
                  command=self.calculate_revenue).pack(side="left", padx=5, pady=5)
        self.revenue_label = ttk.Label(stats_frame, text="Общая выручка: 0 руб.")
        self.revenue_label.pack(side="left", padx=5, pady=5)

        ttk.Button(stats_frame, text="Показать все автомобили", 
                  command=self.show_all_cars).pack(side="left", padx=5, pady=5)
        ttk.Button(stats_frame, text="Только доступные", 
                  command=self.update_car_list).pack(side="left", padx=5, pady=5)

    def open_add_car_window(self):
        """Открывает окно для добавления нового автомобиля."""
        AddCarWindow(self.root, self.db, self.update_car_list)

    def delete_car(self):
        """Удаляет выбранный автомобиль."""
        selected_item = self.car_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите автомобиль для удаления!")
            return
        
        car_id = self.car_tree.item(selected_item[0])['values'][0]
        car_info = f"{self.car_tree.item(selected_item[0])['values'][1]} {self.car_tree.item(selected_item[0])['values'][2]}"
        
        if messagebox.askyesno("Подтверждение", 
                             f"Вы уверены, что хотите удалить автомобиль {car_info} (ID: {car_id})?"):
            success, message = self.db.delete_car(car_id)
            if success:
                messagebox.showinfo("Успех", message)
                self.update_car_list()
            else:
                messagebox.showerror("Ошибка", message)

    def update_car_list(self, show_all=False):
        """Обновляет список автомобилей в таблице (только доступные)."""
        for row in self.car_tree.get_children():
            self.car_tree.delete(row)
        available_cars = self.db.get_available_cars()
        for car in available_cars:
            status = "Доступен" if car[5] else "Арендован"
            self.car_tree.insert("", "end", values=(car[0], car[1], car[2], car[3], car[4], status))

    def show_all_cars(self):
        """Показывает все автомобили в автопарке."""
        for row in self.car_tree.get_children():
            self.car_tree.delete(row)
        all_cars = self.db.get_all_cars()
        for car in all_cars:
            status = "Доступен" if car[5] else "Арендован"
            self.car_tree.insert("", "end", values=(car[0], car[1], car[2], car[3], car[4], status))

    def rent_car(self):
        """Обрабатывает аренду автомобиля."""
        try:
            car_id = int(self.car_id_entry.get())
            customer_name = self.customer_entry.get().strip()
            days = int(self.days_entry.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Пожалуйста, введите корректные данные (ID и Дни - числа).")
            return

        if not customer_name:
            messagebox.showerror("Ошибка", "Введите имя клиента!")
            return

        success, message = self.db.rent_car(car_id, customer_name, days)
        if success:
            messagebox.showinfo("Успех", message)
            self.update_car_list()
            self.clear_entries()
        else:
            messagebox.showerror("Ошибка", message)

    def return_car(self):
        """Обрабатывает возврат автомобиля."""
        try:
            car_id = int(self.car_id_entry.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Пожалуйста, введите корректный ID автомобиля.")
            return

        success, message = self.db.return_car(car_id)
        if success:
            messagebox.showinfo("Успех", message)
            self.update_car_list()
            self.clear_entries()
        else:
            messagebox.showerror("Ошибка", message)

    def clear_entries(self):
        """Очищает поля ввода."""
        self.car_id_entry.delete(0, tk.END)
        self.customer_entry.delete(0, tk.END)
        self.days_entry.delete(0, tk.END)

    def calculate_revenue(self):
        """Вычисляет общую выручку от всех аренд."""
        self.db.cursor.execute("SELECT SUM(total_cost) FROM rentals")
        total_revenue = self.db.cursor.fetchone()[0]
        total_revenue = total_revenue if total_revenue else 0
        self.revenue_label.config(text=f"Общая выручка: {total_revenue} руб.")

if __name__ == "__main__":
    root = tk.Tk()
    app = CarRentalApp(root)
    root.mainloop()