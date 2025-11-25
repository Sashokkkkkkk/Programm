# Сервис аренды автомобилей - Версия 1 (Консольная, данные в памяти)
# Назначение: Демонстрация базовой логики без персистентного хранения данных.

class CarRental:
    def __init__(self):
        # База данных в виде списка словарей
        self.cars = [
            {"id": 1, "brand": "Toyota", "model": "Camry", "year": 2020, "price_per_day": 2500, "is_available": True},
            {"id": 2, "brand": "Hyundai", "model": "Solaris", "year": 2021, "price_per_day": 1800, "is_available": True},
            {"id": 3, "brand": "BMW", "model": "X5", "year": 2019, "price_per_day": 5500, "is_available": False}
        ]
        self.rentals = []

    def display_available_cars(self):
        """Показать все доступные автомобили."""
        print("\n--- Доступные автомобили ---")
        available_cars = [car for car in self.cars if car['is_available']]
        if not available_cars:
            print("Нет доступных автомобилей.")
            return
        for car in available_cars:
            print(f"ID: {car['id']}, {car['brand']} {car['model']} ({car['year']}) - {car['price_per_day']} руб./день")

    def rent_car(self, car_id, customer_name, days):
        """Арендовать автомобиль."""
        for car in self.cars:
            if car['id'] == car_id:
                if car['is_available']:
                    car['is_available'] = False
                    rental = {
                        "car_id": car_id,
                        "customer_name": customer_name,
                        "days": days,
                        "total_cost": days * car['price_per_day']
                    }
                    self.rentals.append(rental)
                    print(f"Автомобиль {car['brand']} {car['model']} успешно арендован {customer_name} на {days} дней.")
                    print(f"Общая стоимость: {rental['total_cost']} руб.")
                    return
                else:
                    print("Этот автомобиль уже арендован.")
                    return
        print("Автомобиль с таким ID не найден.")

    def return_car(self, car_id):
        """Вернуть автомобиль."""
        for car in self.cars:
            if car['id'] == car_id:
                if not car['is_available']:
                    car['is_available'] = True
                    # Находим аренду для этого автомобиля (простая логика)
                    for rental in self.rentals:
                        if rental['car_id'] == car_id:
                            self.rentals.remove(rental)
                    print(f"Автомобиль {car['brand']} {car['model']} возвращен. Спасибо!")
                    return
                else:
                    print("Этот автомобиль уже доступен.")
                    return
        print("Автомобиль с таким ID не найден.")

# Вычислительный эксперимент: подсчет средней стоимости аренды
def calculate_average_rental_cost(rentals_list):
    """Вычисляет среднюю стоимость аренды."""
    if not rentals_list:
        return 0
    total_cost = sum(rental['total_cost'] for rental in rentals_list)
    return total_cost / len(rentals_list)

# Основная программа
if __name__ == "__main__":
    rental_system = CarRental()

    while True:
        print("\n*** Сервис аренды автомобилей ***")
        print("1. Показать доступные автомобили")
        print("2. Арендовать автомобиль")
        print("3. Вернуть автомобиль")
        print("4. Вычислительный эксперимент (средняя стоимость аренды)")
        print("5. Выйти")

        choice = input("Выберите действие: ")

        if choice == '1':
            rental_system.display_available_cars()
        elif choice == '2':
            rental_system.display_available_cars()
            try:
                car_id = int(input("Введите ID автомобиля для аренды: "))
                customer_name = input("Введите ваше имя: ")
                days = int(input("На сколько дней арендуете? "))
                rental_system.rent_car(car_id, customer_name, days)
            except ValueError:
                print("Ошибка! Введите корректные числовые значения.")
        elif choice == '3':
            try:
                car_id = int(input("Введите ID автомобиля для возврата: "))
                rental_system.return_car(car_id)
            except ValueError:
                print("Ошибка! Введите корректный ID.")
        elif choice == '4':
            avg_cost = calculate_average_rental_cost(rental_system.rentals)
            print(f"\n--- Вычислительный эксперимент ---")
            print(f"Средняя стоимость всех аренд: {avg_cost:.2f} руб.")
        elif choice == '5':
            print("До свидания!")
            break
        else:
            print("Неверный ввод. Попробуйте снова.")