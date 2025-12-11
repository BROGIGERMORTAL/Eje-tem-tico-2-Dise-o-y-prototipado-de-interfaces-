import flet as ft
from ui import screens

def main(page: ft.Page):
    page.title = "Flet Financial Manager"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.horizontal_alignment = "center"
    page.vertical_alignment = "start"
    page.padding = 0

    # Contenedor principal donde se insertarán las pantallas
    content = ft.Column(expand=True)

    def show_view(route):
        content.controls.clear()

        if route == "/":
            content.controls.append(screens.dashboard_view(page))

        elif route == "/transacciones":
            content.controls.append(screens.transactions_view(page))

        elif route == "/categorias":
            content.controls.append(screens.categories_view(page))

        elif route == "/alertas":
            content.controls.append(screens.alerts_view(page))

        page.update()

    # Side menu (NavigationRail)
    nav = ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        expand=True,
        group_alignment=-0.7,
        destinations=[
            ft.NavigationRailDestination(
                icon=ft.Icons.HOME_OUTLINED,
                selected_icon=ft.Icons.HOME,
                label="Dashboard",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.LIST_OUTLINED,
                selected_icon=ft.Icons.LIST,
                label="Transacciones",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.CATEGORY_OUTLINED,
                selected_icon=ft.Icons.CATEGORY,
                label="Categorías",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.NOTIFICATIONS_OUTLINED,
                selected_icon=ft.Icons.NOTIFICATIONS,
                label="Alertas",
            ),
        ],
        on_change=lambda e: show_view(
            ["/", "/transacciones", "/categorias", "/alertas"][e.control.selected_index]
        ),
    )

    # Layout general
    page.add(
        ft.Row(
            [
                nav,
                ft.VerticalDivider(width=2),
                content
            ],
            expand=True
        )
    )

    show_view("/")

ft.app(target=main)
