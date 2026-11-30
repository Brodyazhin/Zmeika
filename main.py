import flet as ft
import flet.canvas as cv  # <-- Важное дополнение: импортируем модуль для рисования

# --- НАСТРОЙКИ ИГРЫ ---
CELL_SIZE = 20       # Размер одной клетки в пикселях
GRID_SIZE = 15       # Количество клеток по ширине и высоте
CANVAS_SIZE = CELL_SIZE * GRID_SIZE # Размер холста (300x300)

def main(page: ft.Page):
    page.title = "Змейка"
    page.padding = 0
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # Начальные координаты змейки (голова и тело)
    snake = [(7, 7), (7, 8), (7, 9)] 
    food = (4, 4)

    # Создаем холст, используя cv.Canvas
    canvas = cv.Canvas(width=CANVAS_SIZE, height=CANVAS_SIZE)
    
    def draw():
        canvas.shapes.clear() # Очищаем холст
        
        # 1. Рисуем еду (используем cv.Rect)
        canvas.shapes.append(
            cv.Rect(
                x=food[0] * CELL_SIZE, 
                y=food[1] * CELL_SIZE, 
                width=CELL_SIZE, 
                height=CELL_SIZE, 
                paint=ft.Paint(color=ft.Colors.RED)
            )
        )
        
        # 2. Рисуем змейку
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

    page.add(canvas)
    draw()

if __name__ == "__main__":
    ft.run(main)
