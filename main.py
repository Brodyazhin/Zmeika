import flet as ft

def main(page: ft.Page):
    page.title = "Змейка"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    
    page.add(
        ft.Text("Змейка на Flet!", size=30, weight=ft.FontWeight.BOLD),
        ft.Text("Скоро здесь будет игра", size=20)
    )

if __name__ == "__main__":
    ft.app(target=main)
