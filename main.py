import flet as ft

def main(page: ft.Page):
  page.title = "Змейка"
  page.vertical_alignment = ft.MainAxisAligment.CENTER
  page.horizontal_alignment = ft.CrossAxisAligment.CENTER

# Просто выводим текст по центру экрана
page.add(
  ft.Text("Змейка на Flet!", size=30, weight=ft.FontWeight.BOLD),
  ft.Text("Скоро здесь будет игра", size=20)
)

#Запуск приложения
ft.app(target=main)
