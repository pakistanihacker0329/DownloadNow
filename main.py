import json
import os
import threading
import time
import flet as ft
import yt_dlp


def main(page: ft.Page):
    page.title = "Faizan Pro Downloader v2.0"
    page.padding = 0
    page.window.width = 430
    page.window.height = 780

    # --- Permanent Memory (Settings Save Rakhne ke Liye) ---
    app_data_dir = os.path.expanduser("~")
    config_file = os.path.join(app_data_dir, "faizan_downloader_config.json")

    # Android Gallery-friendly Default Folder
    android_dl = "/storage/emulated/0/Download/FaizanDownloader"
    win_dl = os.path.join(os.path.expanduser("~"), "Downloads", "FaizanDownloader")
    default_dir = android_dl if os.path.exists("/storage/emulated/0") else win_dl
    os.makedirs(default_dir, exist_ok=True)

    def load_config():
        if os.path.exists(config_file):
            try:
                with open(config_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"path": default_dir, "bg": None, "dark": True}

    state = load_config()
    if not os.path.exists(state.get("path", "")):
        state["path"] = default_dir

    def save_config():
        try:
            with open(config_file, "w", encoding="utf-8") as f:
                json.dump(state, f)
        except Exception:
            pass

    page.theme_mode = ft.ThemeMode.DARK if state["dark"] else ft.ThemeMode.LIGHT

    # --- File Pickers (Flet 1.0 Async) ---
    folder_picker = ft.FilePicker()
    bg_picker = ft.FilePicker()

    async def pick_folder(e):
        path = await folder_picker.get_directory_path()
        if path:
            state["path"] = path
            save_config()
            folder_lbl.value = f"Gallery Folder: {path}"
            set_folder_txt.value = path
            page.update()

    async def pick_bg(e):
        files = await bg_picker.pick_files(file_type=ft.FilePickerFileType.IMAGE)
        if files:
            state["bg"] = files[0].path
            save_config()
            apply_bg_style()
            page.update()

    def clear_bg(e):
        state["bg"] = None
        save_config()
        apply_bg_style()
        page.update()

    # --- Theme & Dhamakedar Gradient Background ---
    def apply_bg_style():
        if state.get("bg") and os.path.exists(state["bg"]):
            bg_box.image = ft.DecorationImage(
                src=state["bg"], fit=ft.BoxFit.COVER, opacity=0.45
            )
            bg_box.gradient = None
        else:
            bg_box.image = None
            if state["dark"]:
                bg_box.gradient = ft.LinearGradient(
                    begin=ft.Alignment(-1, -1),
                    end=ft.Alignment(1, 1),
                    colors=["#090D16", "#1E1B4B", "#0F172A", "#064E3B"],
                )
            else:
                bg_box.gradient = ft.LinearGradient(
                    begin=ft.Alignment(-1, -1),
                    end=ft.Alignment(1, 1),
                    colors=["#E0F2FE", "#EEF2FF", "#F0FDF4"],
                )

    def toggle_theme(e):
        state["dark"] = theme_sw.value
        save_config()
        page.theme_mode = ft.ThemeMode.DARK if state["dark"] else ft.ThemeMode.LIGHT
        card.bgcolor = "#D90F172A" if state["dark"] else "#F2FFFFFF"
        title_txt.color = "#38BDF8" if state["dark"] else "#0284C7"
        sub_txt.color = "#CBD5E1" if state["dark"] else "#334155"
        f_name.color = "#38BDF8" if state["dark"] else "#0284C7"
        apply_bg_style()
        page.update()

    # --- Settings Dialog ---
    theme_sw = ft.Switch(
        label="Dark Mode (Neon Glow)", value=state["dark"], on_change=toggle_theme
    )
    set_folder_txt = ft.Text(state["path"], size=12, color="#38BDF8")

    dlg = ft.AlertDialog(
        title=ft.Text("Faizan App Settings", weight=ft.FontWeight.BOLD),
        content=ft.Column(
            tight=True,
            spacing=12,
            controls=[
                theme_sw,
                ft.Divider(),
                ft.Text("Custom Wallpaper:", weight=ft.FontWeight.W_600),
                ft.Row(
                    [
                        ft.Button(
                            "Gallery Se Chunein",
                            icon=ft.Icons.IMAGE,
                            on_click=pick_bg,
                        ),
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            icon_color="#EF4444",
                            tooltip="Default Neon BG Wapas Layein",
                            on_click=clear_bg,
                        ),
                    ]
                ),
                ft.Divider(),
                ft.Text("Download Folder (Auto-Saved):", weight=ft.FontWeight.W_600),
                set_folder_txt,
                ft.Button(
                    "Folder Tabdeel Karein",
                    icon=ft.Icons.FOLDER_OPEN,
                    on_click=pick_folder,
                ),
            ],
        ),
        actions=[
            ft.TextButton("Save & Close", on_click=lambda e: page.pop_dialog())
        ],
    )

    # --- Top Branding Badge ---
    brand_badge = ft.Container(
        padding=ft.Padding(12, 4, 12, 4),
        border_radius=20,
        bgcolor="#1E293B",
        border=ft.Border.all(1, "#38BDF8"),
        content=ft.Text(
            "⚡ FAIZAN EDITION v2.0",
            size=11,
            weight=ft.FontWeight.BOLD,
            color="#38BDF8",
        ),
    )

    title_txt = ft.Text(
        "Download Now",
        size=34,
        weight=ft.FontWeight.W_900,
        color="#38BDF8",
    )
    sub_txt = ft.Text(
        "YouTube • Shorts • TikTok • Insta • FB • Web",
        size=12,
        color="#CBD5E1",
    )

    url_box = ft.TextField(
        label="Video Link Yahan Dalein",
        hint_text="https://youtu.be...",
        border_radius=14,
        border_color="#38BDF8",
        prefix_icon=ft.Icons.LINK,
        expand=True,
    )

    async def paste_url(e):
        try:
            clip = await page.get_clipboard()
            if clip and clip.strip():
                url_box.value = clip.strip()
                status_txt.color = "#10B981"
                status_txt.value = "✅ Link paste ho gaya!"
            else:
                status_txt.color = "#F59E0B"
                status_txt.value = "⚠️ Clipboard khali hai! Link copy kar ke dobara dabayein."
        except Exception:
            status_txt.color = "#F59E0B"
            status_txt.value = "Box par ungli daba kar 'Paste' chunein"
        page.update()

    def clear_url(e):
        url_box.value = ""
        page.update()

    paste_btn = ft.IconButton(
        icon=ft.Icons.CONTENT_PASTE_ROUNDED,
        icon_color="#10B981",
        tooltip="Link Paste Karein",
        on_click=paste_url,
    )

    clear_btn = ft.IconButton(
        icon=ft.Icons.CLEAR_ROUNDED,
        icon_color="#EF4444",
        tooltip="Saaf Karein",
        on_click=clear_url,
    )

    quality_dd = ft.Dropdown(
        label="Video / Audio Quality",
        value="video",
        border_radius=14,
        border_color="#38BDF8",
        options=[
            ft.dropdown.Option("video", "HD Video (MP4 - Gallery Ready)"),
            ft.dropdown.Option("audio", "Sirf Audio (M4A / MP3)"),
        ],
    )

    folder_lbl = ft.Text(
        f"Gallery Folder: {state['path']}",
        size=11,
        color="#94A3B8",
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
        expand=True,
    )

    usb_btn = ft.IconButton(
        icon=ft.Icons.FOLDER_SPECIAL_ROUNDED,
        icon_color="#10B981",
        tooltip="Folder Tabdeel Karein",
        on_click=pick_folder,
    )

    p_bar = ft.ProgressBar(
        value=0, visible=False, color="#10B981", bgcolor="#334155"
    )
    speed_txt = ft.Text(
        "", size=13, color="#10B981", weight=ft.FontWeight.BOLD
    )
    status_txt = ft.Text(
        "Link paste karein aur DOWNLOAD dabayein",
        size=13,
        text_align=ft.TextAlign.CENTER,
    )

    # --- Upgraded YouTube & Social Media Download Engine ---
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
            status_txt.value = "Gallery mein save ho rahi hai..."
            page.update()

    def worker(url, is_audio, out_dir):
        os.makedirs(out_dir, exist_ok=True)
        # Single-file MP4 format jo bina ffmpeg ke har YouTube/Social video chalaye
        fmt = (
            "bestaudio[ext=m4a]/bestaudio/best"
            if is_audio
            else "best[ext=mp4][acodec!=none][vcodec!=none]/best[acodec!=none][vcodec!=none]/best"
        )
        opts = {
            "format": fmt,
            "outtmpl": os.path.join(out_dir, "%(title).60s.%(ext)s"),
            "concurrent_fragment_downloads": 8,
            "progress_hooks": [hook],
            "noplaylist": True,
            "nocheckcertificate": True,
            "geo_bypass": True,
            "extractor_args": {
                "youtube": {
                    "player_client": ["android", "ios", "web"],
                }
            },
        }
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
                                # File ka time update karein taake Android Gallery foran show kare
                if os.path.exists(filename):
                    now = time.time()
                    os.utime(filename, (now, now))
                status_txt.color = "#10B981"
                status_txt.value = (
                    f"✅ Gallery Mein Save Ho Gayi!\n{info.get('title', 'Video')[:35]}..."
                )
        except Exception as err:
            status_txt.color = "#EF4444"
            status_txt.value = "❌ Error: Video private hai ya internet slow hai."
        finally:
            dl_btn.disabled = False
            page.update()

    def on_download(e):
        url = url_box.value.strip()
        if not url:
            status_txt.color = "#EF4444"
            status_txt.value = "⚠️ Pehle video ka link dalein!"
            page.update()
            return
        dl_btn.disabled = True
        p_bar.visible = True
        p_bar.value = None
        status_txt.color = "#38BDF8"
        status_txt.value = "YouTube / Server se connect ho raha hai..."
        speed_txt.value = ""
        page.update()
        is_audio = quality_dd.value == "audio"
        threading.Thread(
            target=worker, args=(url, is_audio, state["path"]), daemon=True
        ).start()

    dl_btn = ft.Button(
        "DOWNLOAD NOW",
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

    # --- Main Card ---
    card = ft.Container(
        padding=20,
        margin=ft.Margin(16, 0, 16, 0),
        bgcolor="#D90F172A" if state["dark"] else "#F2FFFFFF",
        border_radius=24,
        border=ft.Border.all(1.5, "#38BDF8"),
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=12,
            controls=[
                brand_badge,
                title_txt,
                sub_txt,
                ft.Row([url_box, paste_btn, clear_btn], spacing=2),
                dl_btn,
                quality_dd,
                ft.Row([folder_lbl, usb_btn]),
                p_bar,
                speed_txt,
                status_txt,
            ],
        ),
    )

    # --- WhatsApp Complain Box & Faizan Branding Footer ---
    async def copy_whatsapp(e):
        await page.set_clipboard("03294472829")
        status_txt.color = "#10B981"
        status_txt.value = "✅ WhatsApp Number Copy Ho Gaya: 0329-4472829"
        page.update()

    complain_box = ft.Container(
        padding=ft.Padding(14, 6, 14, 6),
        border_radius=16,
        bgcolor="#1A10B981",
        border=ft.Border.all(1, "#10B981"),
        on_click=copy_whatsapp,
        content=ft.Row(
            tight=True,
            spacing=6,
            controls=[
                ft.Icon(ft.Icons.SUPPORT_AGENT_ROUNDED, color="#10B981", size=18),
                ft.Text(
                    "Complain / WhatsApp: 0329-4472829",
                    size=12,
                    weight=ft.FontWeight.BOLD,
                    color="#10B981",
                ),
            ],
        ),
    )

    f_lbl = ft.Text(
        "Designed & Powered by:", size=13, weight=ft.FontWeight.W_600, color="#94A3B8"
    )
    f_name = ft.Text(
        "Muhammad Faizan",
        size=22,
        weight=ft.FontWeight.W_900,
        color="#38BDF8" if state["dark"] else "#0284C7",
    )

    bg_box = ft.Container(
        expand=True,
        padding=ft.Padding(0, 12, 0, 16),
        content=ft.Column(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    [
                        ft.Container(
                            padding=ft.Padding(16, 0, 0, 0),
                            content=ft.Text(
                                "FAIZAN APPS",
                                size=14,
                                weight=ft.FontWeight.W_900,
                                color="#38BDF8",
                            ),
                        ),
                        ft.IconButton(
                            icon=ft.Icons.SETTINGS_ROUNDED,
                            icon_size=28,
                            icon_color="#38BDF8",
                            on_click=lambda e: page.show_dialog(dlg),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                card,
                ft.Column(
                    spacing=4,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[complain_box, f_lbl, f_name],
                ),
            ],
        ),
    )

    apply_bg_style()
    page.add(bg_box)


ft.run(main)
