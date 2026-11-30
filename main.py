import flet as ft

# --- НАСТРОЙКИ ИГРЫ ---
CELL_SIZE = 20       # Размер одной клетки в пикселях
GRID_SIZE = 15       # Количество клеток по ширине и высоте
CANVAS_SIZE = CELL_SIZE * GRID_SIZE # Размер холста (300x300)

def main(page: ft.Page):
    page.title = "Змейка"
    # Убираем отступы по краям экрана
    page.padding = 0
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # Начальные координаты змейки (список из 3-х сегментов)
    # Первый элемент - голова, остальные - тело
    snake = [(7, 7), (7, 8), (7, 9)] 
    
    # Координаты еды
    food = (4, 4)

    # Создаем холст (Canvas)
    canvas = ft.Canvas(width=CANVAS_SIZE, height=CANVAS_SIZE)
    
    # Функция для отрисовки всего на холсте
    def draw():
        canvas.shapes.clear() # Очищаем холст перед новой отрисовкой
        
        # 1. Рисуем еду (красный квадрат)
        canvas.shapes.append(
            ft.canvas.Rect(
                x=food[0] * CELL_SIZE, 
                y=food[1] * CELL_SIZE, 
                width=CELL_SIZE, 
                height=CELL_SIZE, 
                paint=ft.Paint(color=ft.Colors.RED)
            )
        )
        
        # 2. Рисуем змейку (зеленые квадраты)
        for segment in snake:
            x, y = segment
            canvas.shapes.append(
                ft.canvas.Rect(
                    x=x * CELL_SIZE, 
                    y=y * CELL_SIZE, 
                    width=CELL_SIZE, 
                    height=CELL_SIZE, 
                    paint=ft.Paint(color=ft.Colors.GREEN)
                )
            )
        
        page.update() # Обновляем экран, чтобы увидеть изменения

    # Добавляем холст на страницу и рисуем первый кадр
    page.add(canvas)
    draw()

if __name__ == "__main__":
    ft.run(main)
