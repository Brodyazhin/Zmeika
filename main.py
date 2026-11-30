import flet as ft
import flet.canvas as cv
import asyncio
import random

# --- НАСТРОЙКИ ИГРЫ ---
CELL_SIZE = 20       
GRID_SIZE = 15       
CANVAS_SIZE = CELL_SIZE * GRID_SIZE 

def main(page: ft.Page):
    page.title = "Змейка"
    page.padding = 0
    page.bgcolor = ft.Colors.BLACK  # Черный фон для всего экрана
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # --- СОСТОЯНИЕ ИГРЫ ---
    snake = [(7, 7), (7, 8), (7, 9)] 
    direction = (0, -1) 
    score = 0
    is_game_over = False
    
    # Функция для генерации случайной позиции еды (не на змейке)
    def get_new_food():
        while True:
            new_food = (random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1))
            if new_food not in snake:
                return new_food

    food = get_new_food()

    # UI элементы
    score_text = ft.Text(f"Очки: {score}", size=20, color=ft.Colors.WHITE)
    game_over_text = ft.Text("ИГРА ОКОНЧЕНА!", size=30, color=ft.Colors.RED, weight=ft.FontWeight.BOLD, visible=False)
    restart_btn = ft.FilledButton("Играть снова", visible=False) # Современная кнопка
    
    # Холст для рисования
    canvas = cv.Canvas(width=CANVAS_SIZE, height=CANVAS_SIZE)

    # Функция отрисовки кадра
    def draw():
        canvas.shapes.clear() 
        
        # Рисуем еду (Красный квадрат)
        canvas.shapes.append(
            cv.Rect(x=food[0] * CELL_SIZE, y=food[1] * CELL_SIZE, width=CELL_SIZE, height=CELL_SIZE, paint=ft.Paint(color=ft.Colors.RED))
        )
        
        # Рисуем змейку (Голова светлее, тело темнее)
        for i, segment in enumerate(snake):
            color = ft.Colors.GREEN_400 if i == 0 else ft.Colors.GREEN
            canvas.shapes.append(
                cv.Rect(x=segment[0] * CELL_SIZE, y=segment[1] * CELL_SIZE, width=CELL_SIZE, height=CELL_SIZE, paint=ft.Paint(color=color))
            )
        
        score_text.value = f"Очки: {score}"
        page.update()

    # Обработка свайпов (с новым API координат)
    def on_pan_update(e: ft.DragUpdateEvent):
        nonlocal direction
        if is_game_over:
            return

        # Используем local_delta вместо delta_x/delta_y
        if e.local_delta is not None:
            dx = e.local_delta.x
            dy = e.local_delta.y
        else:
            return

        if abs(dx) > abs(dy):
            # Горизонтальный свайп
            if dx > 0 and direction != (-1, 0): direction = (1, 0)
            elif dx < 0 and direction != (1, 0): direction = (-1, 0)
        else:
            # Вертикальный свайп
            if dy > 0 and direction != (0, -1): direction = (0, 1)
            elif dy < 0 and direction != (0, 1): direction = (0, -1)

    # Оборачиваем холст, чтобы ловить свайпы
    gesture_detector = ft.GestureDetector(
        content=canvas,
        on_pan_update=on_pan_update,
    )

    # Перезапуск игры
    def restart_game(e):
        nonlocal snake, direction, score, is_game_over, food
        snake = [(7, 7), (7, 8), (7, 9)]
        direction = (0, -1)
        score = 0
        is_game_over = False
        food = get_new_food()
        
        game_over_text.visible = False
        restart_btn.visible = False
        draw()
        page.run_task(game_loop)

    restart_btn.on_click = restart_game

    # Игровой цикл
    async def game_loop():
        nonlocal snake, food, score, is_game_over
        
        while not is_game_over:
            await asyncio.sleep(0.15) # Скорость змейки
            
            head_x, head_y = snake[0]
            new_head = (head_x + direction[0], head_y + direction[1])
            
            # Проверка на столкновение со стенами
            if not (0 <= new_head[0] < GRID_SIZE and 0 <= new_head[1] < GRID_SIZE):
                is_game_over = True
                break
                
            # Проверка на столкновение с самим собой
            if new_head in snake:
                is_game_over = True
                break

            # Движение
            snake.insert(0, new_head)
            
            # Поедание еды
            if new_head == food:
                score += 1
                food = get_new_food()
            else:
                snake.pop()
            
            draw()

        # Конец игры
        game_over_text.visible = True
        restart_btn.visible = True
        page.update()

    # Собираем интерфейс на странице
    page.add(
        ft.Column(
            [score_text, gesture_detector, game_over_text, restart_btn],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=20
        )
    )
    
    # Первый запуск
    draw()
    page.run_task(game_loop)

if __name__ == "__main__":
    ft.run(main)
