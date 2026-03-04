import os
import flet as ft
from supabase import create_client

# --- Credenciales Supabase ---
SUPABASE_URL = "https://vsnexunwyzkqwltcqqxw.supabase.co"  # Cambia esto
SUPABASE_KEY = "sb_publishable_li4r45QEa-rZCJmX_AGKRw_ZgCE1Y10"  # Cambia esto

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


def main(page: ft.Page):
    page.title = "Gestión de Almacén Pro"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window_width = 450
    page.window_height = 800
    page.scroll = "auto"

    # --- Elementos de Interfaz ---
    ref_input = ft.TextField(label="Referencia del Producto", expand=True)
    balda_input = ft.TextField(
        label="Balda", keyboard_type=ft.KeyboardType.NUMBER, width=100
    )

    buscar_input = ft.TextField(label="Referencia a buscar/borrar", expand=True)
    resultado_text = ft.Text(size=16, weight="bold")

    listar_balda_input = ft.TextField(
        label="Nº Balda", keyboard_type=ft.KeyboardType.NUMBER, width=100
    )
    lista_productos = ft.ListView(expand=False, spacing=2, height=250)

    # --- Funciones de Base de Datos ---
    def obtener_num_baldas():
        res = supabase.table("config").select("num_baldas").eq("id", 1).execute()
        if res.data:
            return res.data[0]["num_baldas"]
        return None

    def mostrar_snack(texto):
        page.overlay.append(ft.SnackBar(ft.Text(texto), open=True))
        page.update()

    def guardar_producto(e):
        num_baldas = obtener_num_baldas()
        if not ref_input.value or not balda_input.value:
            return
        try:
            balda = int(balda_input.value)
            if 1 <= balda <= int(num_baldas):
                supabase.table("productos").upsert(
                    {"referencia": ref_input.value, "balda": balda}
                ).execute()
                mostrar_snack(f"✅ {ref_input.value} guardado")
                ref_input.value = ""
                balda_input.value = ""
                lista_productos.controls.clear()
            else:
                mostrar_snack(f"❌ Error: Balda 1-{num_baldas}")
        except ValueError:
            mostrar_snack("❌ Error: Introduce un número válido")
        page.update()

    def borrar_producto(e):
        if not buscar_input.value:
            return
        res = (
            supabase.table("productos")
            .delete()
            .eq("referencia", buscar_input.value)
            .execute()
        )
        if res.data:
            mostrar_snack(f"🗑️ {buscar_input.value} eliminado")
            buscar_input.value = ""
            lista_productos.controls.clear()
        else:
            mostrar_snack("No encontrado")
        page.update()

    def buscar_producto(e):
        res = (
            supabase.table("productos")
            .select("balda")
            .eq("referencia", buscar_input.value)
            .execute()
        )
        if res.data:
            resultado_text.value = f"📍 Ubicación: Balda {res.data[0]['balda']}"
            resultado_text.color = ft.Colors.BLUE
        else:
            resultado_text.value = "❓ No encontrado"
            resultado_text.color = ft.Colors.RED
        page.update()

    def listar_por_balda(e):
        if not listar_balda_input.value:
            mostrar_snack("⚠️ Introduce un número de balda para listar")
            return
        try:
            balda_objetivo = int(listar_balda_input.value)
            res = (
                supabase.table("productos")
                .select("referencia")
                .eq("balda", balda_objetivo)
                .execute()
            )

            lista_productos.controls.clear()

            if not res.data:
                lista_productos.controls.append(
                    ft.Text(f"La balda {balda_objetivo} está vacía", italic=True)
                )
            else:
                lista_productos.controls.append(
                    ft.Text(f"Artículos en Balda {balda_objetivo}:", weight="bold")
                )
                for p in res.data:
                    lista_productos.controls.append(
                        ft.ListTile(
                            leading=ft.Icon(ft.Icons.INVENTORY),
                            title=ft.Text(p["referencia"]),
                        )
                    )
        except ValueError:
            mostrar_snack("❌ Error: Introduce un número de balda válido")
        page.update()

    # --- Navegación ---
    def mostrar_configuracion(e=None):
        baldas_config_input = ft.TextField(
            label="Número de baldas", keyboard_type=ft.KeyboardType.NUMBER
        )

        def confirmar(e):
            if baldas_config_input.value:
                supabase.table("config").upsert(
                    {"id": 1, "num_baldas": int(baldas_config_input.value)}
                ).execute()
                mostrar_principal()

        page.clean()
        page.add(
            ft.Text("Configuración", size=24),
            baldas_config_input,
            ft.FilledButton("Guardar", on_click=confirmar),
        )

    def mostrar_principal():
        num_baldas = obtener_num_baldas()
        page.clean()
        page.add(
            ft.AppBar(title=ft.Text("Gestión de Almacén"), bgcolor=ft.Colors.AMBER_100),
            ft.Text(f"Capacidad: {num_baldas} baldas", size=12),
            ft.Row([ref_input, balda_input]),
            ft.FilledButton(
                "Guardar / Mover",
                on_click=guardar_producto,
                icon=ft.Icons.SAVE,
                width=400,
            ),
            ft.Divider(),
            buscar_input,
            ft.Row(
                [
                    ft.OutlinedButton(
                        "Buscar",
                        on_click=buscar_producto,
                        icon=ft.Icons.SEARCH,
                        expand=True,
                    ),
                    ft.OutlinedButton(
                        "Borrar",
                        on_click=borrar_producto,
                        icon=ft.Icons.DELETE,
                        expand=True,
                        style=ft.ButtonStyle(color=ft.Colors.RED),
                    ),
                ]
            ),
            resultado_text,
            ft.Divider(),
            ft.Text("Consultar contenido de balda:", weight="bold"),
            ft.Row(
                [
                    listar_balda_input,
                    ft.FilledTonalButton(
                        "Ver Artículos",
                        on_click=listar_por_balda,
                        icon=ft.Icons.VIEW_LIST,
                        expand=True,
                    ),
                ]
            ),
            ft.Container(
                content=lista_productos,
                height=250,
                border=ft.border.all(1, ft.Colors.GREY_300),
                border_radius=8,
                padding=5,
            ),
            ft.Divider(),
            ft.TextButton("Configuración", on_click=mostrar_configuracion),
        )

    # Inicio
    if obtener_num_baldas():
        mostrar_principal()
    else:
        mostrar_configuracion()


if __name__ == "__main__":
    ft.app(
        target=main,
        view=ft.AppView.WEB_BROWSER,
        port=int(os.environ.get("PORT", 8080)),
        host="0.0.0.0",
    )
