
import ctypes
import tkinter as tk
import random
import time
import math
from datetime import datetime
import sys

def popup_erreur():
    # 0x10 = icône erreur
    # 0x04 = boutons Oui / Non
    result = ctypes.windll.user32.MessageBoxW(
        0,
        "Une erreur s'est produite lors de l'exécution de la simulation de virus.\nSouhaitez-vous réessayer ?",
        "Erreur",
        0x10 | 0x04
    )
    return result  # 6 = Oui, 7 = Non


def enable_kill_switch(window):
    window.bind("<Control-s>", lambda e: sys.exit())

def custom_popup(message, title, icon_path):
    win = tk.Toplevel()
    win.title(title)
    win.overrideredirect(True)
    win.attributes("-topmost", True)
    enable_kill_switch(win)

    # Taille et position
    w = 400
    h = 180
    sw = win.winfo_screenwidth()
    sh = win.winfo_screenheight()
    win.geometry(f"{w}x{h}+{sw//2 - w//2}+{sh//2 - h//2}")

    frame = tk.Frame(win, bg="white", bd=2, relief="solid")
    frame.pack(expand=True, fill="both")

    # Icône personnalisée
    icon_img = tk.PhotoImage(file=icon_path)
    icon_label = tk.Label(frame, image=icon_img, bg="white")
    icon_label.image = icon_img
    icon_label.place(x=20, y=40)

    # Texte
    text = tk.Label(frame, text=message, bg="white", fg="black", font=("Segoe UI", 12), justify="left")
    text.place(x=100, y=40)

    # Bouton OK
    def close():
        win.destroy()

    ok_btn = tk.Button(frame, text="OK", command=close, font=("Segoe UI", 11), width=10)
    ok_btn.place(x=w//2 - 40, y=h - 50)

    win.mainloop()

# ---------- POPUPS (version SYSTEMMODAL) ----------
# SYSTEMMODAL = 0x1000 → empêche de cliquer derrière
def popup(message, title):
    ctypes.windll.user32.MessageBoxW(0, message, title, 0x30 | 0x1000)

def popup_danger(message, title):
    ctypes.windll.user32.MessageBoxW(0, message, title, 0x10 | 0x1000)

def popup_info(message, title):
    ctypes.windll.user32.MessageBoxW(0, message, title, 0x40 | 0x1000)

# ---------- BUREAU ----------
# Simule WIN + D pour afficher le bureau
def go_to_desktop():
    VK_LWIN = 0x5B
    VK_D = 0x44
    KEYEVENTF_KEYUP = 0x0002
    ctypes.windll.user32.keybd_event(VK_LWIN, 0, 0, 0)
    ctypes.windll.user32.keybd_event(VK_D, 0, 0, 0)
    ctypes.windll.user32.keybd_event(VK_D, 0, KEYEVENTF_KEYUP, 0)
    ctypes.windll.user32.keybd_event(VK_LWIN, 0, KEYEVENTF_KEYUP, 0)

# ---------- GLITCH BUREAU ----------
# Effet de lignes + rectangles glitch sur le bureau
def desktop_glitch_overlay(duration=10):
    overlay = tk.Tk()
    enable_kill_switch(overlay)
    overlay.overrideredirect(True)
    overlay.attributes("-topmost", True)
    overlay.attributes("-alpha", 0.25)
    overlay.configure(bg="black")

    w = overlay.winfo_screenwidth()
    h = overlay.winfo_screenheight()
    overlay.geometry(f"{w}x{h}+0+0")

    canvas = tk.Canvas(overlay, bg="black", highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    spacing = 8
    thickness = 2
    speed = 1

    lines = []
    for y in range(0, h, spacing):
        line = canvas.create_rectangle(0, y, w, y + thickness, fill="white", outline="")
        lines.append(line)

    def animate_lines():
        for line in lines:
            canvas.move(line, 0, speed)
            if canvas.coords(line)[1] > h:
                canvas.coords(line, 0, -thickness, w, 0)
        overlay.after(40, animate_lines)

    def glitch():
        for _ in range(random.randint(3, 6)):
            x = random.randint(0, w)
            y = random.randint(0, h)
            rw = random.randint(80, 200)
            rh = random.randint(4, 12)
            r = canvas.create_rectangle(x, y, x + rw, y + rh, fill="white", outline="")
            overlay.after(80, lambda r=r: canvas.delete(r))
        overlay.after(random.randint(120, 250), glitch)

    animate_lines()
    glitch()

    overlay.after(duration * 1000, overlay.destroy)
    overlay.mainloop()

# ---------- BSOD ----------
# Faux écran bleu Windows avec progression aléatoire
def fake_bsod():
    duration = random.randint(8, 16)
    start = time.time()
    root = tk.Tk()
    enable_kill_switch(root)
    root.overrideredirect(True)
    root.lift() 
    root.focus_force()
    root.attributes("-topmost", True)

    w = root.winfo_screenwidth()
    h = root.winfo_screenheight()
    root.geometry(f"{w}x{h}+0+0")
    root.configure(bg="#0078D7")

    emoji = tk.Label(root, text=":(", fg="white", bg="#0078D7", font=("Segoe UI", 120))
    emoji.place(x=100, y=80)

    text = tk.Label(root, fg="white", bg="#0078D7", font=("Segoe UI", 22), justify="left")
    text.place(x=100, y=260)

    percent = 0
    zero_hold = random.uniform(1, 2)
    reached_100 = False

    # Met à jour le texte du BSOD
    def render():
        text.config(text=(
            "Your PC ran into a problem and needs to restart.\n"
            "We're just collecting some error info, and then we'll restart for you.\n\n"
            f"{percent}% complete\n\n"
            "For more information about this issue and possible fixes, visit:\n"
            "https://www.windows.com/stopcode\n\n"
            "Stop code: CRITICAL_PROCESS_DIED"
        ))

    # Animation de la progression
    def update():
        nonlocal percent, reached_100
        elapsed = time.time() - start

        if elapsed >= zero_hold and percent < 100:
            if random.random() < 0.7:
                percent += random.randint(5, 15)
            percent = min(percent, 100)

        render()

        if percent < 100 and elapsed < duration:
            root.after(random.randint(300, 700), update)
        else:
            if not reached_100:
                reached_100 = True
                percent = 100
                render()
                root.after(5000, lambda: (root.destroy(), fake_reboot()))

    update()
    root.mainloop()


# ---------- REDÉMARRAGE ----------
# Faux écran de redémarrage Windows
def fake_reboot():
    root = tk.Tk()
    enable_kill_switch(root)
    root.overrideredirect(True)
    root.lift() 
    root.focus_force()
    root.attributes("-topmost", True)

    w = root.winfo_screenwidth()
    h = root.winfo_screenheight()
    root.geometry(f"{w}x{h}+0+0")
    root.configure(bg="black")

    # Texte "Redémarrage"
    label = tk.Label(
        root,
        text="Redémarrage",
        fg="white",
        bg="black",
        font=("Segoe UI", 26)
    )
    label.place(relx=0.5, rely=0.55, anchor="center")

    # Cercle de points animés
    canvas = tk.Canvas(root, width=120, height=120, bg="black", highlightthickness=0)
    canvas.place(relx=0.5, rely=0.45, anchor="center")

    dots = []
    center = 60
    radius = 35
    dot_radius = 4

    # Création des 8 points
    for i in range(8):
        angle = i * (360 / 8)
        x = center + radius * math.cos(math.radians(angle))
        y = center + radius * math.sin(math.radians(angle))
        dot = canvas.create_oval(
            x-dot_radius, y-dot_radius,
            x+dot_radius, y+dot_radius,
            fill="white", outline=""
        )
        dots.append(dot)

    # Animation du cercle
    step = 0
    def rotate():
        nonlocal step
        for i, dot in enumerate(dots):
            alpha = (i + step) % len(dots)
            intensity = max(120, 255 - alpha * 25)
            color = f"#{intensity:02x}{intensity:02x}{intensity:02x}"
            canvas.itemconfig(dot, fill=color)
        step = (step + 1) % len(dots)
        root.after(120, rotate)

    rotate()

    # Après 8 secondes → écran noir avec petites barres
    def end_sequence():
        root.destroy()
        black_screen_with_glitches(duration=10)

    root.after(8000, end_sequence)
    root.mainloop()


# ---------- ÉCRAN NOIR AVEC PETITES BARRES ----------
# Version corrigée : animation 10s, puis figée, puis popups AU-DESSUS
def black_screen_with_glitches(duration=10):
    win = tk.Tk()
    enable_kill_switch(win)
    win.overrideredirect(True)
    win.attributes("-topmost", True)
    win.configure(bg="black")

    w = win.winfo_screenwidth()
    h = win.winfo_screenheight()
    win.geometry(f"{w}x{h}+0+0")

    canvas = tk.Canvas(win, bg="black", highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    running = True

    def glitch():
        if not running:
            return
        if random.random() < 0.3:
            x = random.randint(0, w)
            y = random.randint(0, h)
            bar_w = random.randint(60, 200)
            bar_h = random.randint(2, 6)
            bar = canvas.create_rectangle(x, y, x + bar_w, y + bar_h, fill="white", outline="")
            win.after(80, lambda: canvas.delete(bar))
        win.after(200, glitch)

    glitch()

    def stop_and_popups():
        nonlocal running
        running = False

        canvas.delete("all")

        win.attributes("-topmost", False)
        win.lower()

        popup_info("STOP !", "Un gentil virus")
        popup_info("Je rigolais !", "Un gentil virus")

        hour = datetime.now().hour
        if 5 <= hour < 12:
            msg = "Allez, bonne matinée !"
        elif 12 <= hour < 18:
            msg = "Allez, bon après-midi !"
        else:
            msg = "Allez, bonne soirée !"

        popup_info(msg, "Un gentil virus")

        win.destroy()

    win.after(duration * 1000, stop_and_popups)
    win.mainloop()

# ---------- COMPTE À REBOURS ----------
# Petite fenêtre rouge/grise qui clignote et compte jusqu'à 0
def countdown(seconds):
    root = tk.Tk()
    enable_kill_switch(root)
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.geometry(f"200x120+{root.winfo_screenwidth()-220}+20")

    label = tk.Label(root, font=("Arial", 60, "bold"))
    label.pack(expand=True, fill="both")

    colors = [("red", "gray"), ("gray", "red")]
    idx = 0

    def blink():
        nonlocal idx
        bg, fg = colors[idx]
        label.config(bg=bg, fg=fg)
        root.config(bg=bg)
        idx = 1 - idx
        root.after(500, blink)

    def update(i):
        if i > 0:
            label.config(text=str(i))
            root.after(1000, update, i-1)
        else:
            root.destroy()
            go_to_desktop()
            desktop_glitch_overlay(10)
            fake_bsod()

    blink()
    update(seconds)
    root.mainloop()

# ---------- SCRIPT PRINCIPAL ----------
def main():
    popup("Bonjour !", "Un vilain virus")
    popup("Je suis ici pour détruire votre ordinateur.", "Un vilain virus")
    popup("Je vous laisse 10 secondes pour profiter des derniers instants de vie de votre ordinateur.", "Un vilain virus")
    popup_danger("Bonne destruction !", "Un vilain virus")

    countdown(10)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        # Affiche le MessageBox Windows d'erreur que tu as défini
        choix = popup_erreur()  # 6 = Oui, 7 = Non

        if choix == 6:
            # L'utilisateur a choisi "Oui"
            # Pour des raisons de sécurité et de bonnes pratiques, on n'implémente pas
            # de relance automatique. Indique au user comment relancer manuellement.
            ctypes.windll.user32.MessageBoxW(
                0,
                "Vous avez choisi de réessayer. Relancez le script manuellement pour réexécuter la simulation.",
                "Erreur",
                0x40 | 0x0000  # icône info, bouton OK
            )
            sys.exit()
        else:
            # L'utilisateur a choisi "Non" ou a fermé la boîte
            sys.exit()
