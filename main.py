import flet as ft
import flet.canvas as cv
import asyncio
import random

# --- НАСТРОЙКИ ИГРЫ ---
GRID_SIZE = 15       # Количество клеток

def main(page: ft.Page):
    page.title = "Змейка"
    page.padding = 10 
    
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = ft.Colors.BLACK
    sound_enabled = True

    # --- СОСТОЯНИЕ ИГРЫ ---
    snake = []
    direction = (1, 0) 
    score = 0
    is_game_over = False
    food = (0, 0)
    game_task = None
    cell_size = 20 

    # Настройки скинов по умолчанию
    snake_color_pair = (ft.Colors.GREEN_400, ft.Colors.GREEN)
    food_color = ft.Colors.RED

    snake_skins = {
        "Зеленый": (ft.Colors.GREEN_400, ft.Colors.GREEN),
        "Красный": (ft.Colors.RED_400, ft.Colors.RED),
        "Желтый": (ft.Colors.YELLOW_400, ft.Colors.YELLOW),
        "Оранжевый": (ft.Colors.ORANGE_400, ft.Colors.ORANGE),
    }
    
    food_skins = {
        "Красный": ft.Colors.RED,
        "Зеленый": ft.Colors.GREEN,
        "Желтый": ft.Colors.YELLOW,
        "Оранжевый": ft.Colors.ORANGE,
    }

    # Иконка фрукта для верхней панели (AppBar) — рисуем сами, без Icons.APPLE
    score_icon_canvas = cv.Canvas(width=22, height=22)
    score_text = ft.Text("Очки: 0", size=18, weight=ft.FontWeight.BOLD)

    def reset_game_state():
        nonlocal snake, direction, score, is_game_over, food
        start_x = GRID_SIZE // 2
        start_y = GRID_SIZE // 2
        snake = [(start_x, start_y), (start_x - 1, start_y), (start_x - 2, start_y)]
        direction = (1, 0)
        score = 0
        is_game_over = False
        generate_food()

    def generate_food():
        nonlocal food
        while True:
            new_food = (random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1))
            if new_food not in snake:
                food = new_food
                break

    def calculate_canvas_size():
        available_width = (page.width or 400) - 40
        available_height = (page.height or 800) - 60 - 220
        min_side = min(available_width, available_height)
        calculated_cell = max(10, int(min_side // GRID_SIZE))
        return calculated_cell, calculated_cell * GRID_SIZE

    # ==========================================
    # ФУНКЦИЯ ОТРИСОВКИ СОБСТВЕННОГО ФРУКТА (ИКОНКА)
    # ==========================================
    def draw_fruit_icon(canvas_obj, color, s):
        canvas_obj.shapes.clear()
        # Черенок
        canvas_obj.shapes.append(
            cv.Line(
                x1=s * 0.48, y1=s * 0.34,
                x2=s * 0.54, y2=s * 0.10,
                paint=ft.Paint(color=ft.Colors.BROWN, stroke_width=max(1.5, s * 0.07))
            )
        )
        # Правый листик (салатовый)
        canvas_obj.shapes.append(
            cv.Oval(
                x=s * 0.54, y=s * 0.08,
                width=s * 0.30, height=s * 0.15,
                paint=ft.Paint(color=ft.Colors.GREEN_ACCENT_400)
            )
        )
        # Левый маленький листик (обычный зелёный) — для узнаваемости и непохожести на лого Apple
        canvas_obj.shapes.append(
            cv.Oval(
                x=s * 0.18, y=s * 0.14,
                width=s * 0.22, height=s * 0.12,
                paint=ft.Paint(color=ft.Colors.GREEN_400)
            )
        )
        # Тело фрукта: две верхние дольки + нижняя часть
        canvas_obj.shapes.append(
            cv.Circle(x=s * 0.36, y=s * 0.50, radius=s * 0.23, paint=ft.Paint(color=color))
        )
        canvas_obj.shapes.append(
            cv.Circle(x=s * 0.64, y=s * 0.50, radius=s * 0.23, paint=ft.Paint(color=color))
        )
        canvas_obj.shapes.append(
            cv.Circle(x=s * 0.50, y=s * 0.66, radius=s * 0.25, paint=ft.Paint(color=color))
        )
        # Блик
        canvas_obj.shapes.append(
            cv.Circle(
                x=s * 0.35, y=s * 0.46, radius=s * 0.05,
                paint=ft.Paint(color=ft.Colors.with_opacity(0.5, ft.Colors.WHITE))
            )
        )

    def make_fruit_widget(color, size=30):
        icon_canvas = cv.Canvas(width=size, height=size)
        draw_fruit_icon(icon_canvas, color, size)
        return icon_canvas

    # ==========================================
    # ОТРИСОВКА ФРУКТА НА ИГРОВОМ ХОЛСТЕ
    # ==========================================
    def draw_apple(fx, fy, s):
        # Черенок
        canvas.shapes.append(
            cv.Line(
                x1=fx + s * 0.48, y1=fy + s * 0.34,
                x2=fx + s * 0.54, y2=fy + s * 0.10,
                paint=ft.Paint(color=ft.Colors.BROWN, stroke_width=max(1.5, s * 0.07))
            )
        )
        # Правый листик
        canvas.shapes.append(
            cv.Oval(
                x=fx + s * 0.54, y=fy + s * 0.08,
                width=s * 0.30, height=s * 0.15,
                paint=ft.Paint(color=ft.Colors.GREEN_ACCENT_400)
            )
        )
        # Левый маленький листик
        canvas.shapes.append(
            cv.Oval(
                x=fx + s * 0.18, y=fy + s * 0.14,
                width=s * 0.22, height=s * 0.12,
                paint=ft.Paint(color=ft.Colors.GREEN_400)
            )
        )
        # Тело фрукта
        canvas.shapes.append(
            cv.Circle(x=fx + s * 0.36, y=fy + s * 0.50, radius=s * 0.23, paint=ft.Paint(color=food_color))
        )
        canvas.shapes.append(
            cv.Circle(x=fx + s * 0.64, y=fy + s * 0.50, radius=s * 0.23, paint=ft.Paint(color=food_color))
        )
        canvas.shapes.append(
            cv.Circle(x=fx + s * 0.50, y=fy + s * 0.66, radius=s * 0.25, paint=ft.Paint(color=food_color))
        )
        # Блик
        canvas.shapes.append(
            cv.Circle(
                x=fx + s * 0.35, y=fy + s * 0.46, radius=s * 0.05,
                paint=ft.Paint(color=ft.Colors.with_opacity(0.5, ft.Colors.WHITE))
            )
        )

    # ==========================================
    # ЭКРАН НАСТРОЕК
    # ==========================================
    def show_settings(e=None):
        page.controls.clear()
        
        def toggle_sound(e):
            nonlocal sound_enabled
            sound_enabled = e.control.value

        def toggle_theme(e):
            if page.theme_mode == ft.ThemeMode.DARK:
                page.theme_mode = ft.ThemeMode.LIGHT
                page.bgcolor = ft.Colors.WHITE
            else:
                page.theme_mode = ft.ThemeMode.DARK
                page.bgcolor = ft.Colors.BLACK
            show_settings() 

        page.appbar = ft.AppBar(
            title=ft.Text("Настройки", weight=ft.FontWeight.BOLD),
            center_title=True,
            bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.ON_SURFACE),
            leading=ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=show_menu)
        )

        switches_container = ft.Container(
            content=ft.Column(
                [
                    ft.Switch(label="Звуковые эффекты (заглушка)", value=sound_enabled, on_change=toggle_sound),
                    ft.Switch(label="Темная тема", value=(page.theme_mode == ft.ThemeMode.DARK), on_change=toggle_theme),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.START,
            ),
            width=300, 
            padding=ft.Padding.symmetric(horizontal=20),
        )

        settings_ui = ft.Column(
            [
                ft.Container(height=20),
                switches_container,
                ft.Container(height=40),
                ft.FilledButton("Назад в меню", on_click=show_menu, width=200, height=50)
            ],
            alignment=ft.MainAxisAlignment.START,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )
        
        page.add(ft.Container(content=settings_ui, alignment=ft.Alignment.TOP_CENTER, expand=True))
        page.update()

    # ==========================================
    # ЭКРАН СКИНОВ
    # ==========================================
    def show_skins(e=None):
        page.controls.clear()
        
        def change_snake_color(color_name):
            nonlocal snake_color_pair
            snake_color_pair = snake_skins[color_name]
            show_skins()

        def change_food_color(color_name):
            nonlocal food_color
            food_color = food_skins[color_name]
            show_skins()

        def make_color_picker(options_dict, current_color, on_click_action, is_food=False):
            row_controls = []
            for name, colors in options_dict.items():
                display_color = colors[1] if isinstance(colors, tuple) else colors
                is_selected = current_color == colors
                
                border = ft.Border.all(4, ft.Colors.WHITE) if is_selected else ft.Border.all(1, ft.Colors.GREY_500)
                
                if is_food:
                    # Используем наш собственный нарисованный фрукт вместо Icons.APPLE
                    inner_content = make_fruit_widget(display_color, 32)
                    bg = ft.Colors.with_opacity(0.15, display_color)
                else:
                    inner_content = None
                    bg = display_color

                btn = ft.Container(
                    width=50, height=50,
                    content=inner_content,
                    alignment=ft.Alignment.CENTER,
                    bgcolor=bg,
                    border_radius=25,
                    border=border,
                    on_click=lambda e, n=name: on_click_action(n),
                    tooltip=name,
                )
                row_controls.append(btn)
            return ft.Row(row_controls, alignment=ft.MainAxisAlignment.CENTER, spacing=15)

        page.appbar = ft.AppBar(
            title=ft.Text("Скины", weight=ft.FontWeight.BOLD),
            center_title=True,
            bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.ON_SURFACE),
            leading=ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=show_menu)
        )

        skins_ui = ft.Column(
            [
                ft.Container(height=20),
                ft.Text("Цвет змейки:", size=20, weight=ft.FontWeight.BOLD),
                make_color_picker(snake_skins, snake_color_pair, change_snake_color, is_food=False),
                
                ft.Container(height=40),
                ft.Text("Цвет фрукта (еды):", size=20, weight=ft.FontWeight.BOLD),
                make_color_picker(food_skins, food_color, change_food_color, is_food=True),
                
                ft.Container(height=60),
                ft.FilledButton("Назад в меню", on_click=show_menu, width=200, height=50)
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.START,
        )
        
        page.add(skins_ui)
        page.update()

    # ==========================================
    # ГЛАВНОЕ МЕНЮ
    # ==========================================
    def show_menu(e=None):
        page.controls.clear()
        page.appbar = None 
        page.on_keyboard_event = None 
        
        if game_task and not game_task.done():
            game_task.cancel()

        menu_ui = ft.Column(
            [
                ft.Text("ЗМЕЙКА", size=60, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN, style=ft.TextStyle(letter_spacing=5)),
                ft.Container(height=30),
                ft.FilledButton("Играть", on_click=lambda _: show_game(), width=220, height=60, style=ft.ButtonStyle(text_style=ft.TextStyle(size=20))),
                ft.OutlinedButton("Скины", on_click=show_skins, width=220, height=60),
                ft.OutlinedButton("Настройки", on_click=show_settings, width=220, height=60),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )
        
        page.add(ft.Container(content=menu_ui, alignment=ft.Alignment.CENTER, expand=True))
        page.update()

    # ==========================================
    # ИГРОВОЙ ЭКРАН
    # ==========================================
    canvas = cv.Canvas(width=100, height=100) 
    
    canvas_container = ft.Container(
        content=canvas,
        border=ft.Border.all(3, ft.Colors.GREEN_400),
        border_radius=10,
        padding=5,
        bgcolor=ft.Colors.BLACK,
        shadow=ft.BoxShadow(spread_radius=1, blur_radius=15, color=ft.Colors.with_opacity(0.5, ft.Colors.GREEN_400))
    )

    def draw():
        canvas.shapes.clear() 
        
        # Рисуем наш собственный фрукт
        draw_apple(food[0] * cell_size, food[1] * cell_size, cell_size)
        
        # Рисуем змейку
        head_color, body_color = snake_color_pair
        for i, segment in enumerate(snake):
            color = head_color if i == 0 else body_color
            canvas.shapes.append(
                cv.Rect(x=segment[0] * cell_size, y=segment[1] * cell_size, width=cell_size, height=cell_size, paint=ft.Paint(color=color))
            )
        
        # Обновляем иконку в AppBar и счёт
        draw_fruit_icon(score_icon_canvas, food_color, 22)
        score_text.value = f"Очки: {score}"
            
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
        nonlocal score, is_game_over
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
                generate_food()
            else:
                snake.pop()
            
            draw()

        def restart(e):
            dialog.open = False
            page.update()
            show_game()

        def to_menu(e):
            dialog.open = False
            page.update()
            show_menu()

        dialog = ft.AlertDialog(
            title=ft.Text("ИГРА ОКОНЧЕНА!", color=ft.Colors.RED, weight=ft.FontWeight.BOLD),
            content=ft.Text(f"Твой счет: {score}", size=20),
            actions=[
                ft.TextButton("В меню", on_click=to_menu),
                ft.FilledButton("Заново", on_click=restart)
            ]
        )
        page.overlay.append(dialog)
        dialog.open = True
        page.update()

    def show_game():
        nonlocal canvas, cell_size, game_task
        
        reset_game_state()
        cell_size, canvas_size = calculate_canvas_size()
        
        canvas.width = canvas_size
        canvas.height = canvas_size
        
        canvas_container.bgcolor = ft.Colors.BLACK if page.theme_mode == ft.ThemeMode.DARK else ft.Colors.WHITE
        
        page.controls.clear()
        
        draw_fruit_icon(score_icon_canvas, food_color, 22)
        score_text.value = "Очки: 0"

        page.appbar = ft.AppBar(
            leading=ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=show_menu),
            leading_width=40,
            title=ft.Text("Змейка"),
            center_title=True,
            bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.ON_SURFACE),
            actions=[
                ft.Container(
                    content=ft.Row([score_icon_canvas, score_text], spacing=5, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    margin=ft.Margin.only(right=20)
                )
            ],
        )
        
        gesture_detector = ft.GestureDetector(content=canvas_container, on_pan_update=on_pan_update)
        
        btn_style = ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=50),
            bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.ON_SURFACE),
            padding=15,
        )
        
        dpad = ft.Column(
            [
                ft.Row([ft.IconButton(icon=ft.Icons.KEYBOARD_ARROW_UP, icon_size=40, style=btn_style, on_click=lambda _: change_direction(0, -1))], alignment=ft.MainAxisAlignment.CENTER),
                ft.Row(
                    [
                        ft.IconButton(icon=ft.Icons.KEYBOARD_ARROW_LEFT, icon_size=40, style=btn_style, on_click=lambda _: change_direction(-1, 0)),
                        ft.Container(width=60), 
                        ft.IconButton(icon=ft.Icons.KEYBOARD_ARROW_RIGHT, icon_size=40, style=btn_style, on_click=lambda _: change_direction(1, 0))
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=0
                ),
                ft.Row([ft.IconButton(icon=ft.Icons.KEYBOARD_ARROW_DOWN, icon_size=40, style=btn_style, on_click=lambda _: change_direction(0, 1))], alignment=ft.MainAxisAlignment.CENTER),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=0
        )
        
        game_ui = ft.Column(
            [
                ft.Container(content=gesture_detector, alignment=ft.Alignment.CENTER, expand=True),
                ft.Container(content=dpad, margin=ft.Margin.only(bottom=10, top=10))
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            expand=True
        )
        
        page.add(game_ui)
        page.on_keyboard_event = on_keyboard
        draw()
        
        if game_task and not game_task.done():
            game_task.cancel()
        game_task = page.run_task(game_loop)

    show_menu()

if __name__ == "__main__":
    ft.run(main)
