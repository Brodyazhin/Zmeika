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
    game_task = None

    def get_new_food():
        while True:
            new_food = (random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1))
            if new_food not in snake:
                return new_food

    # ==========================================
    # 1. ЭКРАН НАСТРОЕК
    # ==========================================
    def open_settings(e):
        def close_settings(e):
            nonlocal sound_enabled  # <-- Исправлено: теперь переменная сохраняется
            sound_enabled = sound_switch.value
            dialog.open = False
            page.update()
            
        sound_switch = ft.Switch(label="Звуковые эффекты (в будущем)", value=sound_enabled)
        
        dialog = ft.AlertDialog(
            title=ft.Text("Настройки"),
            content=ft.Column([sound_switch], tight=True),
            actions=[ft.TextButton("Закрыть", on_click=close_settings)],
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
        page.on_keyboard_event = None 
        
        def toggle_theme(e):
            if page.theme_mode == ft.ThemeMode.DARK:
                page.theme_mode = ft.ThemeMode.LIGHT
                page.bgcolor = ft.Colors.WHITE
            else:
                page.theme_mode = ft.ThemeMode.DARK
                page.bgcolor = ft.Colors.BLACK
            show_menu() 

        menu_view = ft.Column(
            [
                ft.Text("ЗМЕЙКА", size=50, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN),
                ft.FilledButton("Играть", on_click=lambda _: start_game(), width=200, height=50),
                ft.OutlinedButton("Настройки", on_click=open_settings, width=200, height=50),
                ft.IconButton(
                    icon=ft.Icons.LIGHT_MODE if page.theme_mode == ft.ThemeMode.DARK else ft.Icons.DARK_MODE,
                    icon_size=30,
                    on_click=toggle_theme,
                )
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            expand=True,
        )
        page.add(menu_view)
        page.update()

    # ==========================================
    # 3. ИГРОВОЕ ПОЛЕ И ЛОГИКА
    # ==========================================
    score_text = ft.Text(f"Очки: {score}", size=20)
    game_over_text = ft.Text("ИГРА ОКОНЧЕНА!", size=30, color=ft.Colors.RED, weight=ft.FontWeight.BOLD, visible=False)
    
    canvas = cv.Canvas(width=CANVAS_SIZE, height=CANVAS_SIZE)
    
    # 🎨 ОФОРМЛЕНИЕ ИГРОВОГО ПОЛЯ (Неоновая рамка)
    canvas_container = ft.Container(
        content=canvas,
        border=ft.border.all(3, ft.Colors.GREEN_400), # Толстая зеленая рамка
        border_radius=10,                             # Скругленные углы
        padding=5,                                    # Отступ от рамки до игры
        bgcolor=ft.Colors.BLACK,
        # Эффект свечения (тень)
        shadow=ft.BoxShadow(
            spread_radius=1,
            blur_radius=10,
            color=ft.Colors.with_opacity(0.4, ft.Colors.GREEN_400),
        )
    )

    def draw():
        canvas.shapes.clear() 
        
        canvas.shapes.append(
            cv.Rect(x=food[0] * CELL_SIZE, y=food[1] * CELL_SIZE, width=CELL_SIZE, height=CELL_SIZE, paint=ft.Paint(color=ft.Colors.RED))
        )
        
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
        if is_game_over: return
        
        if abs(dx) > abs(dy):
            if dx > 0 and direction != (-1, 0): direction = (1, 0)
            elif dx < 0 and direction != (1, 0): direction = (-1, 0)
        else:
            if dy > 0 and direction != (0, -1): direction = (0, 1)
            elif dy < 0 and direction != (0, 1): direction = (0, -1)

    def on_pan_update(e: ft.DragUpdateEvent):
        if e.local_delta is not None:
            change_direction(e.local_delta.x, e.local_delta.y)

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
            
            if not (0 <= new_head[0] < GRID_SIZE and 0 <= new_head[1] < GRID_SIZE) or new_head in snake:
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
        
        snake = [(7, 7), (7, 8), (7, 9)]
        direction = (0, -1)
        score = 0
        is_game_over = False
        food = get_new_food()
        game_over_text.visible = False
        
        page.controls.clear()
        
        # Обновляем цвет фона внутри рамки в зависимости от темы
        canvas_container.bgcolor = ft.Colors.BLACK if page.theme_mode == ft.ThemeMode.DARK else ft.Colors.WHITE
        
        gesture_detector = ft.GestureDetector(content=canvas, on_pan_update=on_pan_update)
        back_btn = ft.TextButton("В меню", on_click=lambda _: show_menu())
        
        page.add(
            ft.Column(
                [
                    ft.Row([score_text, back_btn], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, width=CANVAS_SIZE + 10),
                    canvas_container, # Используем наш красивый контейнер
                    game_over_text,
                    ft.FilledButton("Играть снова", on_click=lambda _: start_game(), visible=False)
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=20
            )
        )
        
        page.on_keyboard_event = on_keyboard
        draw()
        
        if game_task and not game_task.done():
            game_task.cancel()
        
        game_task = page.run_task(game_loop)

    show_menu()

if __name__ == "__main__":
    ft.run(main)
