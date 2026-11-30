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
    
    # Настройки по умолчанию
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = ft.Colors.BLACK
    sound_enabled = True

    # --- СОСТОЯНИЕ ИГРЫ ---
    snake = [(7, 7), (7, 8), (7, 9)] 
    direction = (0, -1) 
    score = 0
    is_game_over = False
    food = (4, 4)
    
    # Текущая задача игрового цикла (чтобы можно было ее останавливать)
    game_task = None

    def get_new_food():
        while True:
            new_food = (random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1))
            if new_food not in snake:
                return new_food

    # ==========================================
    # 1. ЭКРАН НАСТРОЕК (Диалоговое окно)
    # ==========================================
    def open_settings(e):
        def close_settings(e):
            sound_enabled = sound_switch.value
            dialog.open = False
            page.update()
            
        sound_switch = ft.Switch(label="Звуковые эффекты (в будущем)", value=sound_enabled)
        
        dialog = ft.AlertDialog(
            title=ft.Text("Настройки"),
            content=ft.Column([sound_switch], tight=True),
            actions=[
                ft.TextButton("Закрыть", on_click=close_settings),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.overlay.append(dialog)
        dialog.open = True
        page.update()

    # ==========================================
    # 2. ГЛАВНОЕ МЕНЮ
    # ==========================================
    def show_menu():
        page.controls.clear()
        page.on_keyboard_event = None # Отключаем клавиатуру в меню
        
        # Функция переключения темы
        def toggle_theme(e):
            if page.theme_mode == ft.ThemeMode.DARK:
                page.theme_mode = ft.ThemeMode.LIGHT
                page.bgcolor = ft.Colors.WHITE
            else:
                page.theme_mode = ft.ThemeMode.DARK
                page.bgcolor = ft.Colors.BLACK
            show_menu() # Перерисовываем меню с новыми цветами

        menu_view = ft.Column(
            [
                ft.Text("ЗМЕЙКА", size=50, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN),
                ft.FilledButton("Играть", on_click=lambda _: start_game(), width=200, height=50),
                ft.OutlinedButton("Настройки", on_click=open_settings, width=200, height=50),
                ft.IconButton(
                    icon=ft.Icons.LIGHT_MODE if page.theme_mode == ft.ThemeMode.DARK else ft.Icons.DARK_MODE,
                    icon_size=30,
                    on_click=toggle_theme,
                    tooltip="Сменить тему"
                )
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            expand=True,
        )
        page.add(menu_view)
        page.update()

    # ==========================================
    # 3. ИГРОВОЙ ЭКРАН И ЛОГИКА
    # ==========================================
    score_text = ft.Text(f"Очки: {score}", size=20)
    game_over_text = ft.Text("ИГРА ОКОНЧЕНА!", size=30, color=ft.Colors.RED, weight=ft.FontWeight.BOLD, visible=False)
    
    # Холст
    canvas = cv.Canvas(width=CANVAS_SIZE, height=CANVAS_SIZE)
    
    # Контейнер для холста с рамкой (чтобы видеть границы поля)
    canvas_container = ft.Container(
        content=canvas,
        border=ft.border.all(2, ft.Colors.GREY),
        border_radius=5,
        bgcolor=ft.Colors.BLACK if page.theme_mode == ft.ThemeMode.DARK else ft.Colors.WHITE
    )

    def draw():
        canvas.shapes.clear() 
        
        # Рисуем еду (Красный)
        canvas.shapes.append(
            cv.Rect(x=food[0] * CELL_SIZE, y=food[1] * CELL_SIZE, width=CELL_SIZE, height=CELL_SIZE, paint=ft.Paint(color=ft.Colors.RED))
        )
        
        # Рисуем змейку (Зеленый)
        for i, segment in enumerate(snake):
            color = ft.Colors.GREEN_400 if i == 0 else ft.Colors.GREEN
            canvas.shapes.append(
                cv.Rect(x=segment[0] * CELL_SIZE, y=segment[1] * CELL_SIZE, width=CELL_SIZE, height=CELL_SIZE, paint=ft.Paint(color=color))
            )
        
        score_text.value = f"Очки: {score}"
        score_text.color = ft.Colors.WHITE if page.theme_mode == ft.ThemeMode.DARK else ft.Colors.BLACK
        page.update()

    def change_direction(dx, dy):
        nonlocal direction
        if is_game_over:
            return
        
        # Запрет на разворот на 180 градусов
        if abs(dx) > abs(dy):
            if dx > 0 and direction != (-1, 0): direction = (1, 0)
            elif dx < 0 and direction != (1, 0): direction = (-1, 0)
        else:
            if dy > 0 and direction != (0, -1): direction = (0, 1)
            elif dy < 0 and direction != (0, 1): direction = (0, -1)

    # Управление свайпами
    def on_pan_update(e: ft.DragUpdateEvent):
        if e.local_delta is not None:
            change_direction(e.local_delta.x, e.local_delta.y)

    # Управление стрелками (клавиатура)
    def on_keyboard(e: ft.KeyboardEvent):
        if e.key == "Arrow Up" or e.key == "W": change_direction(0, -1)
        elif e.key == "Arrow Down" or e.key == "S": change_direction(0, 1)
        elif e.key == "Arrow Left" or e.key == "A": change_direction(-1, 0)
        elif e.key == "Arrow Right" or e.key == "D": change_direction(1, 0)

    async def game_loop():
        nonlocal snake, food, score, is_game_over
        
        while not is_game_over:
            await asyncio.sleep(0.15) 
            
            head_x, head_y = snake[0]
            new_head = (head_x + direction[0], head_y + direction[1])
            
            if not (0 <= new_head[0] < GRID_SIZE and 0 <= new_head[1] < GRID_SIZE):
                is_game_over = True
                break
                
            if new_head in snake:
                is_game_over = True
                break

            snake.insert(0, new_head)
            
            if new_head == food:
                score += 1
                food = get_new_food()
            else:
                snake.pop()
            
            draw()

        game_over_text.visible = True
        page.update()

    def start_game():
        nonlocal snake, direction, score, is_game_over, food, game_task
        
        # Сброс состояния
        snake = [(7, 7), (7, 8), (7, 9)]
        direction = (0, -1)
        score = 0
        is_game_over = False
        food = get_new_food()
        game_over_text.visible = False
        
        # Очищаем экран и собираем игровой интерфейс
        page.controls.clear()
        
        canvas_container.bgcolor = ft.Colors.BLACK if page.theme_mode == ft.ThemeMode.DARK else ft.Colors.WHITE
        
        gesture_detector = ft.GestureDetector(content=canvas, on_pan_update=on_pan_update)
        back_btn = ft.TextButton("В меню", on_click=lambda _: show_menu())
        
        page.add(
            ft.Column(
                [
                    ft.Row([score_text, back_btn], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, width=CANVAS_SIZE),
                    gesture_detector,
                    game_over_text,
                    ft.FilledButton("Играть снова", on_click=lambda _: start_game(), visible=False)
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=20
            )
        )
        
        # Привязываем клавиатуру
        page.on_keyboard_event = on_keyboard
        
        draw()
        
        # Если старая игра еще работает, останавливаем ее перед запуском новой
        if game_task and not game_task.done():
            game_task.cancel()
        
        game_task = page.run_task(game_loop)

    # Запускаем приложение с показа меню
    show_menu()

if __name__ == "__main__":
    ft.run(main)
