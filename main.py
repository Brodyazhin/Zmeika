import flet as ft
import flet.canvas as cv
import asyncio

# --- НАСТРОЙКИ ИГРЫ ---
CELL_SIZE = 20       # Размер одной клетки в пикселях
GRID_SIZE = 15       # Количество клеток по ширине и высоте
CANVAS_SIZE = CELL_SIZE * GRID_SIZE 

def main(page: ft.Page):
    page.title = "Змейка"
    page.padding = 0
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # Змейка: список кортежей (x, y). Первый элемент - голова.
    snake = [(7, 7), (7, 8), (7, 9)] 
    
    # Направление движения: (x, y)
    # (0, 1) - вниз, (0, -1) - вверх, (1, 0) - вправо, (-1, 0) - влево
    direction = (0, 1) 
    
    # Координаты еды
    food = (4, 4)

    canvas = cv.Canvas(width=CANVAS_SIZE, height=CANVAS_SIZE)
    
    # Функция отрисовки
    def draw():
        canvas.shapes.clear() 
        
        # Рисуем еду
        canvas.shapes.append(
            cv.Rect(
                x=food[0] * CELL_SIZE, 
                y=food[1] * CELL_SIZE, 
                width=CELL_SIZE, 
                height=CELL_SIZE, 
                paint=ft.Paint(color=ft.Colors.RED)
            )
        )
        
        # Рисуем змейку
        for segment in snake:
            x, y = segment
            canvas.shapes.append(
                cv.Rect(
                    x=x * CELL_SIZE, 
                    y=y * CELL_SIZE, 
                    width=CELL_SIZE, 
                    height=CELL_SIZE, 
                    paint=ft.Paint(color=ft.Colors.GREEN)
                )
            )
        
        page.update()

    # Асинхронный игровой цикл
    async def game_loop():
        nonlocal direction
        
        while True:
            await asyncio.sleep(0.2) # Пауза 0.2 секунды (скорость змейки)
            
            # 1. Вычисляем новые координаты головы
            head_x, head_y = snake[0]
            new_head = (head_x + direction[0], head_y + direction[1])
            
            # 2. Защита от выхода за границы экрана (телепортация на другую сторону)
            new_x = new_head[0] % GRID_SIZE
            new_y = new_head[1] % GRID_SIZE
            new_head = (new_x, new_y)
            
            # 3. Добавляем новую голову в начало списка
            snake.insert(0, new_head)
            
            # 4. Удаляем последний сегмент (хвост), чтобы змейка не росла
            snake.pop()
            
            # 5. Перерисовываем экран
            draw()

    page.add(canvas)
    draw() # Рисуем первый кадр
    
    # Запускаем игровой цикл в фоне
    page.run_task(game_loop)

if __name__ == "__main__":
    ft.run(main)
