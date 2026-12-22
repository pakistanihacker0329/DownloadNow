import os
import threading
import flet as ft
import yt_dlp


def main(page: ft.Page):
    page.title = "Download Now - By Muhammad Faizan"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0
    page.window.width = 430
    page.window.height = 760

    default_dir = os.path.join(os.path.expanduser("~"), "Downloads")
    if not os.path.exists(default_dir):
        default_dir = os.getcwd()

    state = {"path": default_dir, "bg": None, "dark": True}

    # --- File Pickers (Flet 1.0 Async Style) ---
    folder_picker = ft.FilePicker()
    bg_picker = ft.FilePicker()

    async def pick_folder(e):
        path = await folder_picker.get_directory_path()
        if path:
            state["path"] = path
            folder_lbl.value = f"Save: {path}"
            set_folder_txt.value = path
            page.update()

    async def pick_bg(e):
        files = await bg_picker.pick_files(file_type=ft.FilePickerFileType.IMAGE)
        if files:
            state["bg"] = files[0].path
            bg_box.image = ft.DecorationImage(
                src=state["bg"], fit=ft.BoxFit.COVER, opacity=0.35
            )
            page.update()

    # --- Theme & Background ---
    def toggle_theme(e):
        state["dark"] = theme_sw.value
        page.theme_mode = (
            ft.ThemeMode.DARK if state["dark"] else ft.ThemeMode.LIGHT
        )
        bg_box.bgcolor = "#0F172A" if state["dark"] else "#F1F5F9"
        card.bgcolor = "#CC1E293B" if state["dark"] else "#E6FFFFFF"
        title_txt.color = "#38BDF8" if state["dark"] else "#0284C7"
        sub_txt.color = "#94A3B8" if state["dark"] else "#475569"
        f_name.color = "#38BDF8" if state["dark"] else "#0284C7"
        page.update()

    def clear_bg(e):
        state["bg"] = None
        bg_box.image = None
        page.update()

    # --- Settings Dialog ---
    theme_sw = ft.Switch(label="Dark Mode", value=True, on_change=toggle_theme)
    set_folder_txt = ft.Text(state["path"], size=12, color="#38BDF8")

    dlg = ft.AlertDialog(
        title=ft.Text("App Settings", weight=ft.FontWeight.BOLD),
        content=ft.Column(
            tight=True,
            spacing=12,
            controls=[
                theme_sw,
                ft.Divider(),
                ft.Text("Background Wallpaper:", weight=ft.FontWeight.W_600),
                ft.Row(
                    [
                        ft.Button(
                            "Picture Chunein",
                            icon=ft.Icons.IMAGE,
                            on_click=pick_bg,
                        ),
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            icon_color="#EF4444",
                            on_click=clear_bg,
                        ),
                    ]
                ),
                ft.Divider(),
                ft.Text(
                    "Folder (Mobile ya USB):", weight=ft.FontWeight.W_600
                ),
                set_folder_txt,
                ft.Button(
                    "Folder Select Karein",
                    icon=ft.Icons.FOLDER_OPEN,
                    on_click=pick_folder,
                ),
            ],
        ),
        actions=[
            ft.TextButton("Band Karein", on_click=lambda e: page.pop_dialog())
        ],
    )

    # --- Main UI Controls ---
    title_txt = ft.Text(
        "Download Now",
        size=34,
        weight=ft.FontWeight.W_900,
        color="#38BDF8",
    )
    sub_txt = ft.Text(
        "YouTube • TikTok • Instagram • Facebook • Web",
        size=12,
        color="#94A3B8",
    )

    url_box = ft.TextField(
        label="Video Link Yahan Paste Karein",
        hint_text="https://...",
        border_radius=14,
        border_color="#38BDF8",
        prefix_icon=ft.Icons.LINK,
        expand=True,
    )

    async def paste_url(e):
        clip = await page.get_clipboard()
        if clip:
            url_box.value = clip
            page.update()

    paste_btn = ft.IconButton(
        icon=ft.Icons.CONTENT_PASTE_ROUNDED,
        icon_color="#38BDF8",
        on_click=paste_url,
    )

    quality_dd = ft.Dropdown(
        label="Quality / Format",
        value="video",
        border_radius=14,
        border_color="#38BDF8",
        options=[
            ft.dropdown.Option("video", "Full HD / Best Video (MP4)"),
            ft.dropdown.Option("audio", "Sirf Audio (MP3 / M4A)"),
        ],
    )

    folder_lbl = ft.Text(
        f"Save: {state['path']}",
        size=11,
        color="#94A3B8",
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
        expand=True,
    )

    usb_btn = ft.IconButton(
        icon=ft.Icons.USB_ROUNDED,
        icon_color="#10B981",
        tooltip="Mobile ya USB Folder",
        on_click=pick_folder,
    )

    p_bar = ft.ProgressBar(
        value=0, visible=False, color="#10B981", bgcolor="#334155"
    )
    speed_txt = ft.Text(
        "", size=13, color="#10B981", weight=ft.FontWeight.BOLD
    )
    status_txt = ft.Text(
        "Link dalein aur Download dabayein",
        size=13,
        text_align=ft.TextAlign.CENTER,
    )

    # --- Download Engine ---
    def hook(d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            done = d.get("downloaded_bytes", 0)
            spd = d.get("speed")
            if spd:
                speed_txt.value = f"⚡ Speed: {round(spd / (1024*1024), 2)} MB/s"
            if total:
                pct = done / total
                p_bar.value = pct
                status_txt.value = f"Downloading: {round(pct*100, 1)}% ({round(total/(1024*1024), 1)} MB)"
            page.update()
        elif d["status"] == "finished":
            p_bar.value = 1
            speed_txt.value = ""
            status_txt.value = "File save ho rahi hai..."
            page.update()

    def worker(url, fmt, out_dir):
        opts = {
            "format": fmt,
            "outtmpl": os.path.join(out_dir, "%(title)s.%(ext)s"),
            "concurrent_fragment_downloads": 8,
            "progress_hooks": [hook],
            "noplaylist": True,
        }
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                status_txt.color = "#10B981"
                status_txt.value = (
                    f"✅ Save ho gayi:\n{info.get('title', 'Video')[:35]}..."
                )
        except Exception:
            status_txt.color = "#EF4444"
            status_txt.value = "❌ Error: Link ghalat hai ya video private hai."
        finally:
            dl_btn.disabled = False
            page.update()

    def on_download(e):
        url = url_box.value.strip()
        if not url:
            status_txt.color = "#EF4444"
            status_txt.value = "⚠️ Pehle video ka link paste karein!"
            page.update()
            return
        dl_btn.disabled = True
        p_bar.visible = True
        p_bar.value = None
        status_txt.color = "#38BDF8"
        status_txt.value = "Video check ho rahi hai..."
        speed_txt.value = ""
        page.update()
        fmt = "bestaudio/best" if quality_dd.value == "audio" else "best"
        threading.Thread(
            target=worker, args=(url, fmt, state["path"]), daemon=True
        ).start()

    dl_btn = ft.Button(
        "DOWNLOAD",
        icon=ft.Icons.DOWNLOAD_FOR_OFFLINE_ROUNDED,
        on_click=on_download,
        height=52,
        width=340,
        style=ft.ButtonStyle(
            bgcolor="#0284C7",
            color="#FFFFFF",
            text_style=ft.TextStyle(size=18, weight=ft.FontWeight.BOLD),
            shape=ft.RoundedRectangleBorder(radius=14),
        ),
    )

    # --- Layout Containers ---
    card = ft.Container(
        padding=22,
        margin=ft.Margin(18, 0, 18, 0),
        bgcolor="#CC1E293B",
        border_radius=24,
        border=ft.Border.all(1, "#334155"),
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=14,
            controls=[
                title_txt,
                sub_txt,
                ft.Row([url_box, paste_btn], spacing=5),
                dl_btn,
                quality_dd,
                ft.Row([folder_lbl, usb_btn]),
                p_bar,
                speed_txt,
                status_txt,
            ],
        ),
    )

    f_lbl = ft.Text(
        "Powered by:", size=15, weight=ft.FontWeight.W_600, color="#94A3B8"
    )
    f_name = ft.Text(
        "Muhammad Faizan",
        size=22,
        weight=ft.FontWeight.BOLD,
        color="#38BDF8",
    )

    bg_box = ft.Container(
        expand=True,
        bgcolor="#0F172A",
        padding=ft.Padding(0, 15, 0, 20),
        content=ft.Column(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    [
                        ft.IconButton(
                            icon=ft.Icons.SETTINGS_ROUNDED,
                            icon_size=28,
                            icon_color="#38BDF8",
                            on_click=lambda e: page.show_dialog(dlg),
                        )
                    ],
                    alignment=ft.MainAxisAlignment.END,
                ),
                card,
                ft.Column(
                    spacing=2,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[f_lbl, f_name],
                ),
            ],
        ),
    )

    page.add(bg_box)


ft.run(main)
