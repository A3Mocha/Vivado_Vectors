import tkinter as tk
import math
import random
import time
import os
import json
import platform

try:
    import serial
    import serial.tools.list_ports
    HAS_SERIAL = True
except ImportError:
    HAS_SERIAL = False

IS_WINDOWS = platform.system() == "Windows"
if IS_WINDOWS:
    try:
        import winsound
        HAS_WINSOUND = True
    except ImportError:
        HAS_WINSOUND = False
else:
    HAS_WINSOUND = False

# --- Configuration ---
DEFAULT_PORT = "COM5"
BAUD_RATE = 9600
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SCORE_FILE = os.path.join(SCRIPT_DIR, "simon_highscores.json")

SOUND_FILES = {
    "U": "new_green.WAV",
    "L": "new_red.WAV",
    "R": "new_blue.WAV",
    "D": "new_yellow.WAV",
    "X": "new_you_lose.WAV",
    "T": "new_you_lose.WAV",
}

PAD_CONFIG = {
    "U": {
        "label": "UP",
        "color_name": "GREEN",
        "pos": (0.0, 1.35),
        "idle_top": (26, 92, 54),
        "idle_side": (14, 52, 30),
        "lit_top": (55, 255, 130),
        "lit_side": (20, 175, 80),
        "glow_hex": "#39ff88",
        "key": "Up",
    },
    "L": {
        "label": "LEFT",
        "color_name": "RED",
        "pos": (-1.35, 0.0),
        "idle_top": (115, 28, 36),
        "idle_side": (65, 14, 20),
        "lit_top": (255, 65, 85),
        "lit_side": (185, 25, 45),
        "glow_hex": "#ff4257",
        "key": "Left",
    },
    "R": {
        "label": "RIGHT",
        "color_name": "BLUE",
        "pos": (1.35, 0.0),
        "idle_top": (26, 58, 128),
        "idle_side": (14, 32, 74),
        "lit_top": (65, 165, 255),
        "lit_side": (25, 105, 210),
        "glow_hex": "#45a6ff",
        "key": "Right",
    },
    "D": {
        "label": "DOWN",
        "color_name": "YELLOW",
        "pos": (0.0, -1.35),
        "idle_top": (122, 105, 22),
        "idle_side": (68, 58, 12),
        "lit_top": (255, 232, 55),
        "lit_side": (195, 165, 18),
        "glow_hex": "#ffe838",
        "key": "Down",
    },
}


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def lerp(a, b, t):
    return a + (b - a) * t


def rgb_to_hex(rgb):
    return "#%02x%02x%02x" % (
        int(clamp(rgb[0], 0, 255)),
        int(clamp(rgb[1], 0, 255)),
        int(clamp(rgb[2], 0, 255)),
    )


def lerp_rgb(c1, c2, t):
    return (
        lerp(c1[0], c2[0], t),
        lerp(c1[1], c2[1], t),
        lerp(c1[2], c2[2], t),
    )


def level_on_time(lvl):
    # Matches simon_top.v: 1.00s down to 0.30s (-0.07s per level)
    idx = max(0, lvl - 1)
    return 0.30 if idx >= 10 else (1.00 - idx * 0.07)


def level_off_time(lvl):
    # Matches simon_top.v: 0.50s down to 0.15s (-0.03s per level)
    idx = max(0, lvl - 1)
    return 0.15 if idx >= 11 else (0.50 - idx * 0.03)


def level_input_limit(lvl):
    # Matches simon_top.v: 5.00s down to 2.00s (-0.25s per level)
    idx = max(0, lvl - 1)
    return 2.00 if idx >= 12 else (5.00 - idx * 0.25)


def resolve_sound_path(filename):
    p1 = os.path.join(SCRIPT_DIR, filename)
    if os.path.exists(p1):
        return p1
    if os.path.exists(filename):
        return filename
    return None


def play_wav(code, enabled=True):
    if not enabled or not HAS_WINSOUND:
        return
    fname = SOUND_FILES.get(code)
    if not fname:
        return
    path = resolve_sound_path(fname)
    if path:
        try:
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
        except Exception:
            pass


def load_high_score():
    try:
        if os.path.exists(SCORE_FILE):
            with open(SCORE_FILE, "r") as f:
                data = json.load(f)
                return int(data.get("high_score", 0)), int(data.get("best_level", 1))
    except Exception:
        pass
    return 0, 1


def save_high_score(high_score, best_level):
    try:
        with open(SCORE_FILE, "w") as f:
            json.dump({"high_score": high_score, "best_level": best_level}, f)
    except Exception:
        pass


def get_available_ports():
    if not HAS_SERIAL:
        return [DEFAULT_PORT]
    ports = [p.device for p in serial.tools.list_ports.comports()]
    if DEFAULT_PORT not in ports:
        ports.insert(0, DEFAULT_PORT)
    return ports


class Particle3D:
    def __init__(self, x, y, z, color_rgb):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(0.8, 2.6)
        self.x = x + random.uniform(-0.35, 0.35)
        self.y = y + random.uniform(-0.35, 0.35)
        self.z = z
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.vz = random.uniform(2.2, 5.0)
        self.life = 1.0
        self.decay = random.uniform(1.1, 2.0)
        self.size = random.uniform(2.5, 6.0)
        self.color = color_rgb

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.z += self.vz * dt
        self.vz -= 9.5 * dt
        self.life -= self.decay * dt
        return self.life > 0


class Shockwave3D:
    def __init__(self, x, y, z, color_rgb, max_r=1.8):
        self.x = x
        self.y = y
        self.z = z
        self.r = 0.45
        self.max_r = max_r
        self.life = 1.0
        self.color = color_rgb

    def update(self, dt):
        self.r += (self.max_r - 0.45) * 1.9 * dt
        self.life -= 1.7 * dt
        return self.life > 0


class Simon3DApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SIMON SAYS 3D // NEXYS A7 FPGA")
        self.root.geometry("1060x740")
        self.root.minsize(920, 660)
        self.root.configure(bg="#070b14")

        # Game & hardware state
        self.screen = "MENU"    # MENU, PLAY, SETTINGS, HELP, GAMEOVER
        self.mode = "FPGA"      # FPGA or DEMO
        self.game_mode = "CLASSIC"  # CLASSIC or REVERSE
        self.port_name = DEFAULT_PORT
        self.ser = None
        self.connected = False
        self.sound_enabled = True

        self.lvl = 1
        self.scr = 0
        self.score_accum = 0.0  # Fractional score accumulator for time-based scoring
        self.game_active = False
        self.high_score, self.best_level = load_high_score()
        self.last_byte = "--"
        self.rx_count = 0
        self.status_text = "PRESS ANY BUTTON ON FPGA"
        self.gameover_reason = "WRONG SEQUENCE"
        self.banner_text = ""
        self.banner_color = "#39ff88"
        self.banner_timer = 0.0
        self.shake_timer = 0.0
        self.lose_flash = 0.0
        self.win_flash = 0.0
        self.new_record = False

        # Input countdown timer state (synced with FPGA 'I' signal)
        self.in_input_phase = False
        self.input_time_limit = level_input_limit(1)
        self.input_time_left = self.input_time_limit

        # Demo mode playable engine state
        self.demo_seq = []
        self.demo_idx = 0
        self.demo_showing = False
        self.demo_after_id = None

        # Per-pad animation state
        self.pad_glow = {k: 0.0 for k in PAD_CONFIG}
        self.pad_press = {k: 0.0 for k in PAD_CONFIG}
        self.particles = []
        self.shockwaves = []

        # Camera & animation timing
        self.start_time = time.time()
        self.last_frame = self.start_time
        self.cam_yaw = 0.0
        self.cam_pitch = 0.78
        self.mouse_nx = 0.0
        self.mouse_ny = 0.0

        # Background stars
        self.stars = [
            (random.uniform(0, 1), random.uniform(0, 0.55), random.uniform(0.8, 2.2), random.uniform(0, math.tau))
            for _ in range(70)
        ]

        self.canvas = tk.Canvas(self.root, bg="#070b14", highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)

        self.hitboxes = []
        self.hovered_btn = None

        self.canvas.bind("<Motion>", self.on_mouse_move)
        self.canvas.bind("<Button-1>", self.on_mouse_click)
        self.root.bind("<Key>", self.on_key_press)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.poll_uart()
        self.animate()

    # ---------------- Serial / Hardware ----------------
    def connect_serial(self):
        self.disconnect_serial()
        if not HAS_SERIAL:
            self.connected = False
            self.status_text = "pyserial not installed (use Demo Mode)"
            return False
        try:
            self.ser = serial.Serial(self.port_name, BAUD_RATE, timeout=0)
            self.ser.reset_input_buffer()
            self.connected = True
            self.status_text = "CONNECTED TO " + self.port_name + " — SET SW0 FOR MODE & PRESS ANY BUTTON"
            return True
        except Exception:
            self.ser = None
            self.connected = False
            self.status_text = "COULD NOT OPEN " + self.port_name + " (CHECK SETTINGS)"
            return False

    def disconnect_serial(self):
        if self.ser is not None:
            try:
                self.ser.close()
            except Exception:
                pass
        self.ser = None
        self.connected = False

    def poll_uart(self):
        if self.mode == "FPGA" and self.ser is not None and self.connected:
            try:
                while self.ser.in_waiting > 0:
                    raw = self.ser.read(1)
                    c = raw.decode("ascii", errors="ignore").upper()
                    if c in ("U", "L", "R", "D", "W", "X", "T", "I", "C", "V"):
                        print("got:", c)
                        self.last_byte = c
                        self.rx_count += 1
                        self.handle_data(c)
            except Exception:
                self.connected = False
                self.status_text = "UART DISCONNECTED — RECONNECT IN SETTINGS"
        self.root.after(15, self.poll_uart)

    # ---------------- Demo Mode Playable Engine ----------------
    def cancel_demo_timers(self):
        if self.demo_after_id is not None:
            try:
                self.root.after_cancel(self.demo_after_id)
            except Exception:
                pass
            self.demo_after_id = None

    def demo_start_round(self):
        self.cancel_demo_timers()
        self.demo_seq.append(random.choice(["U", "L", "R", "D"]))
        self.demo_idx = 0
        self.demo_showing = True
        self.in_input_phase = False
        self.game_active = True
        self.status_text = "WATCH THE SEQUENCE..." + (" (REVERSE!)" if self.game_mode == "REVERSE" else "")
        self.demo_after_id = self.root.after(450, lambda: self.demo_play_step(0))

    def demo_play_step(self, step):
        if self.screen != "PLAY" or self.mode != "DEMO":
            return
        if step < len(self.demo_seq):
            c = self.demo_seq[step]
            self.last_byte = c
            self.rx_count += 1
            self.handle_data(c)
            delay_ms = int((level_on_time(self.lvl) + level_off_time(self.lvl)) * 1000)
            self.demo_after_id = self.root.after(delay_ms, lambda: self.demo_play_step(step + 1))
        else:
            self.demo_showing = False
            self.demo_idx = 0
            self.handle_data("I")

    def demo_handle_key(self, c):
        if self.demo_showing or not self.in_input_phase:
            return
        self.last_byte = c
        self.rx_count += 1
        self.handle_data(c)

        expected = (
            self.demo_seq[len(self.demo_seq) - 1 - self.demo_idx]
            if self.game_mode == "REVERSE"
            else self.demo_seq[self.demo_idx]
        )
        if c == expected:
            if self.demo_idx + 1 == len(self.demo_seq):
                self.in_input_phase = False
                self.demo_showing = True
                self.demo_after_id = self.root.after(250, self.demo_win_round)
            else:
                self.demo_idx += 1
        else:
            self.in_input_phase = False
            self.demo_after_id = self.root.after(200, lambda: self.handle_data("X"))

    def demo_win_round(self):
        if self.screen != "PLAY" or self.mode != "DEMO":
            return
        self.handle_data("W")
        self.demo_after_id = self.root.after(950, self.demo_start_round)

    # ---------------- Game Logic ----------------
    def start_game(self, mode, game_mode=None):
        self.cancel_demo_timers()
        self.mode = mode
        if game_mode is not None:
            self.game_mode = game_mode
        self.lvl = 1
        self.scr = 0
        self.score_accum = 0.0
        self.game_active = False
        self.in_input_phase = False
        self.input_time_limit = level_input_limit(1)
        self.input_time_left = self.input_time_limit
        self.new_record = False
        self.banner_text = ""
        self.banner_timer = 0.0
        self.lose_flash = 0.0
        self.win_flash = 0.0
        self.demo_seq = []
        self.screen = "PLAY"

        if mode == "FPGA":
            ok = self.connect_serial()
            if ok:
                self.trigger_banner("FPGA LINK READY", "#38bdf8", 1.8)
            else:
                self.trigger_banner("PORT " + self.port_name + " OFFLINE", "#ff5566", 2.2)
        else:
            self.disconnect_serial()
            badge = "REVERSE DEMO (2X PTS)" if self.game_mode == "REVERSE" else "CLASSIC DEMO"
            col = "#f97316" if self.game_mode == "REVERSE" else "#a855f7"
            self.trigger_banner(badge, col, 1.5)
            self.demo_start_round()

    def trigger_banner(self, text, color, duration=1.5):
        self.banner_text = text
        self.banner_color = color
        self.banner_timer = duration

    def handle_data(self, c):
        # Mode selection bytes from FPGA (SW0: 'C' = Classic, 'V' = Reverse)
        if c == "C":
            self.game_mode = "CLASSIC"
            self.game_active = True
            self.in_input_phase = False
            if self.screen == "GAMEOVER":
                self.reset_for_new_fpga_run()
            self.trigger_banner("CLASSIC MODE", "#38bdf8", 1.5)
            self.status_text = "CLASSIC MODE — WATCH THE SEQUENCE!"
            return

        if c == "V":
            self.game_mode = "REVERSE"
            self.game_active = True
            self.in_input_phase = False
            if self.screen == "GAMEOVER":
                self.reset_for_new_fpga_run()
            self.trigger_banner("REVERSE MODE  (2X SCORE)", "#f97316", 1.8)
            self.status_text = "REVERSE MODE — REPEAT THE SEQUENCE BACKWARDS!"
            return

        # Input phase start byte from FPGA (starts countdown timer)
        if c == "I":
            self.game_active = True
            self.in_input_phase = True
            self.input_time_limit = level_input_limit(self.lvl)
            self.input_time_left = self.input_time_limit
            if self.game_mode == "REVERSE":
                self.status_text = "YOUR TURN! ENTER SEQUENCE IN REVERSE!"
            else:
                self.status_text = "YOUR TURN! REPEAT THE SEQUENCE!"
            return

        # If on Game Over screen, any directional press jumps right back into playing
        if self.screen == "GAMEOVER" and c in ("U", "L", "R", "D"):
            self.reset_for_new_fpga_run()

        if c in PAD_CONFIG:
            self.game_active = True
            cfg = PAD_CONFIG[c]
            self.pad_glow[c] = 1.0
            self.pad_press[c] = 1.0
            px, py = cfg["pos"]
            self.shockwaves.append(Shockwave3D(px, py, 0.05, cfg["lit_top"]))
            for _ in range(18):
                self.particles.append(Particle3D(px, py, 0.45, cfg["lit_top"]))
            play_wav(c, self.sound_enabled)

            # Reset per-input countdown when player presses a button during input phase
            if self.in_input_phase:
                self.input_time_left = self.input_time_limit

            if self.screen == "PLAY":
                self.status_text = "SIGNAL: " + cfg["color_name"] + " (" + cfg["label"] + ")"

        elif c == "W":
            self.in_input_phase = False
            mode_mult = 2 if self.game_mode == "REVERSE" else 1
            level_bonus = (10 * self.lvl) * mode_mult
            speed_bonus = int(self.input_time_left * 2) * mode_mult
            total_gain = level_bonus + speed_bonus

            self.lvl += 1
            self.scr += total_gain
            if self.scr > self.high_score:
                self.high_score = self.scr
                self.new_record = True
            if self.lvl > self.best_level:
                self.best_level = self.lvl
            save_high_score(self.high_score, self.best_level)

            self.win_flash = 1.0
            spd = 1.0 / level_on_time(self.lvl)
            self.status_text = (
                "LEVEL CLEARED! +" + str(total_gain) + " PTS  |  SPEED: " + ("%.1fx" % spd)
            )
            self.trigger_banner("LEVEL " + str(self.lvl) + "  (+" + str(total_gain) + " PTS)", "#39ff88", 1.6)
            self.shockwaves.append(Shockwave3D(0.0, 0.0, 0.1, (55, 255, 160), max_r=3.2))
            for _ in range(36):
                col = random.choice([PAD_CONFIG[k]["lit_top"] for k in PAD_CONFIG])
                self.particles.append(Particle3D(0.0, 0.0, 0.5, col))

        elif c in ("X", "T"):
            self.in_input_phase = False
            self.game_active = False
            self.gameover_reason = "TIME'S UP!" if c == "T" else "WRONG BUTTON!"
            final_scr = self.scr
            final_lvl = self.lvl
            if final_scr > self.high_score:
                self.high_score = final_scr
                self.new_record = True
            save_high_score(self.high_score, self.best_level)
            self.final_scr = final_scr
            self.final_lvl = final_lvl
            self.lvl = 1
            self.scr = 0
            self.score_accum = 0.0
            self.shake_timer = 0.55
            self.lose_flash = 1.0
            self.status_text = self.gameover_reason + " — PRESS ANY BUTTON TO RETRY"
            play_wav(c, self.sound_enabled)
            self.shockwaves.append(Shockwave3D(0.0, 0.0, 0.1, (255, 50, 70), max_r=3.4))
            for _ in range(40):
                self.particles.append(Particle3D(0.0, 0.0, 0.4, (255, 65, 85)))
            if self.screen == "PLAY":
                self.screen = "GAMEOVER"

    def reset_for_new_fpga_run(self):
        self.screen = "PLAY"
        self.lvl = 1
        self.scr = 0
        self.score_accum = 0.0
        self.new_record = False
        self.in_input_phase = False
        self.game_active = True

    # ---------------- Input Handlers ----------------
    def on_key_press(self, event):
        k = event.keysym
        if k == "Escape":
            self.cancel_demo_timers()
            if self.screen in ("SETTINGS", "HELP"):
                self.screen = "MENU"
            elif self.screen in ("PLAY", "GAMEOVER"):
                self.disconnect_serial()
                self.screen = "MENU"
            return

        if self.mode == "DEMO" and self.screen == "PLAY":
            mapping = {"Up": "U", "Left": "L", "Right": "R", "Down": "D"}
            if k in mapping:
                self.demo_handle_key(mapping[k])
        elif self.mode == "DEMO" and self.screen == "GAMEOVER":
            if k in ("Up", "Left", "Right", "Down", "Return", "space"):
                self.start_game("DEMO", self.game_mode)

    def on_mouse_move(self, event):
        w = max(self.canvas.winfo_width(), 1)
        h = max(self.canvas.winfo_height(), 1)
        self.mouse_nx = (event.x / w - 0.5) * 2.0
        self.mouse_ny = (event.y / h - 0.5) * 2.0

        hovered = None
        for x1, y1, x2, y2, cb, bid in self.hitboxes:
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                hovered = bid
                break
        self.hovered_btn = hovered
        self.canvas.config(cursor="hand2" if hovered else "")

    def on_mouse_click(self, event):
        for x1, y1, x2, y2, cb, bid in self.hitboxes:
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                cb()
                return

    def on_close(self):
        self.cancel_demo_timers()
        self.disconnect_serial()
        self.root.destroy()

    # ---------------- 3D Projection Math ----------------
    def project(self, x, y, z, w, h, shake_x=0.0, shake_y=0.0):
        cy = math.cos(self.cam_yaw)
        sy = math.sin(self.cam_yaw)
        xr = x * cy - y * sy
        yr = x * sy + y * cy
        zr = z

        cp = math.cos(self.cam_pitch)
        sp = math.sin(self.cam_pitch)
        y2 = yr * cp - zr * sp
        z2 = yr * sp + zr * cp

        cam_dist = 7.4
        depth = cam_dist + y2
        if depth < 0.5:
            depth = 0.5
        fov = min(w, h) * 0.92
        scale = fov / depth

        sx = w * 0.5 + xr * scale + shake_x
        sy = h * 0.56 - z2 * scale + shake_y
        return sx, sy, depth

    # ---------------- Drawing Helpers ----------------
    def draw_rounded_rect(self, x1, y1, x2, y2, r=12, **kwargs):
        pts = [
            x1 + r, y1,
            x2 - r, y1,
            x2, y1,
            x2, y1 + r,
            x2, y2 - r,
            x2, y2,
            x2 - r, y2,
            x1 + r, y2,
            x1, y2,
            x1, y2 - r,
            x1, y1 + r,
            x1, y1,
        ]
        return self.canvas.create_polygon(pts, smooth=True, **kwargs)

    def draw_ui_button(self, bid, cx, cy, bw, bh, text, accent, callback, subtext=None):
        x1, y1 = cx - bw / 2, cy - bh / 2
        x2, y2 = cx + bw / 2, cy + bh / 2
        is_hover = (self.hovered_btn == bid)

        fill = "#162238" if not is_hover else "#1f3252"
        outline = accent if is_hover else "#2a3b5c"
        width = 2.5 if is_hover else 1.5

        if is_hover:
            self.draw_rounded_rect(x1 - 3, y1 - 3, x2 + 3, y2 + 3, r=14, fill="", outline=accent, width=1)

        self.draw_rounded_rect(x1, y1, x2, y2, r=12, fill=fill, outline=outline, width=width)

        if subtext:
            self.canvas.create_text(
                cx, cy - 8, text=text, fill="#ffffff" if is_hover else "#e2e8f0",
                font=("Segoe UI", 11, "bold")
            )
            self.canvas.create_text(
                cx, cy + 11, text=subtext, fill=accent if is_hover else "#8899b5",
                font=("Consolas", 8)
            )
        else:
            self.canvas.create_text(
                cx, cy, text=text, fill="#ffffff" if is_hover else "#e2e8f0",
                font=("Segoe UI", 11, "bold")
            )

        self.hitboxes.append((x1, y1, x2, y2, callback, bid))

    # ---------------- 3D Scene Rendering ----------------
    def draw_background(self, w, h, t, shake_x, shake_y):
        is_rev = (self.game_mode == "REVERSE" and self.screen in ("PLAY", "GAMEOVER"))
        bands = [
            (0.00, 0.25, "#0b0612" if is_rev else "#050811"),
            (0.25, 0.48, "#130a1e" if is_rev else "#080d1c"),
            (0.48, 0.72, "#190d29" if is_rev else "#0b1226"),
            (0.72, 1.00, "#12091c" if is_rev else "#090e1d"),
        ]
        for y0, y1, col in bands:
            self.canvas.create_rectangle(0, h * y0, w, h * y1, fill=col, outline="")

        for sx_n, sy_n, sz, phase in self.stars:
            twinkle = 0.5 + 0.5 * math.sin(t * 2.2 + phase)
            c = int(70 + 130 * twinkle)
            col = "#%02x%02x%02x" % (c, c + 15 if c + 15 < 255 else 255, 255)
            px = sx_n * w
            py = sy_n * h
            self.canvas.create_oval(px - sz, py - sz, px + sz, py + sz, fill=col, outline="")

        grid_z = -0.55
        grid_speed = 0.6 + (self.lvl - 1) * 0.12 if self.screen == "PLAY" else 0.6
        scroll = (t * grid_speed) % 1.0
        grid_col = "#2b1640" if is_rev else "#13213d"
        for gx in range(-6, 7):
            p1 = self.project(gx * 1.1, -6.5, grid_z, w, h, shake_x, shake_y)
            p2 = self.project(gx * 1.1, 6.5, grid_z, w, h, shake_x, shake_y)
            self.canvas.create_line(p1[0], p1[1], p2[0], p2[1], fill=grid_col, width=1)
        for gy in range(-6, 7):
            yy = (gy + scroll) * 1.1
            p1 = self.project(-6.6, yy, grid_z, w, h, shake_x, shake_y)
            p2 = self.project(6.6, yy, grid_z, w, h, shake_x, shake_y)
            self.canvas.create_line(p1[0], p1[1], p2[0], p2[1], fill=grid_col, width=1)

    def draw_3d_prism(self, cx, cy, z_bot, z_top, radius, sides, angle_offset,
                      top_col, side_col, rim_col, w, h, shake_x, shake_y, label=None, label_col="#ffffff"):
        top_pts = []
        bot_pts = []
        for i in range(sides):
            ang = angle_offset + i * (math.tau / sides)
            px = cx + math.cos(ang) * radius
            py = cy + math.sin(ang) * radius
            top_pts.append(self.project(px, py, z_top, w, h, shake_x, shake_y))
            bot_pts.append(self.project(px, py, z_bot, w, h, shake_x, shake_y))

        faces = []
        for i in range(sides):
            j = (i + 1) % sides
            avg_d = (top_pts[i][2] + top_pts[j][2] + bot_pts[i][2] + bot_pts[j][2]) / 4.0
            shade = 0.85 + 0.25 * math.sin(angle_offset + i * (math.tau / sides) + 0.6)
            s_col = rgb_to_hex((side_col[0] * shade, side_col[1] * shade, side_col[2] * shade))
            poly = [
                bot_pts[i][0], bot_pts[i][1],
                bot_pts[j][0], bot_pts[j][1],
                top_pts[j][0], top_pts[j][1],
                top_pts[i][0], top_pts[i][1],
            ]
            faces.append((avg_d, poly, s_col))

        faces.sort(key=lambda item: item[0], reverse=True)
        for _, poly, s_col in faces:
            self.canvas.create_polygon(poly, fill=s_col, outline="#0a0f1c", width=1)

        top_poly = []
        for pt in top_pts:
            top_poly.extend([pt[0], pt[1]])
        self.canvas.create_polygon(top_poly, fill=rgb_to_hex(top_col), outline=rim_col, width=2)

        inner_poly = []
        for i in range(sides):
            ang = angle_offset + i * (math.tau / sides)
            px = cx + math.cos(ang) * (radius * 0.72)
            py = cy + math.sin(ang) * (radius * 0.72)
            pt = self.project(px, py, z_top + 0.01, w, h, shake_x, shake_y)
            inner_poly.extend([pt[0], pt[1]])
        hi_col = rgb_to_hex((top_col[0] + 35, top_col[1] + 35, top_col[2] + 35))
        self.canvas.create_polygon(inner_poly, fill="", outline=hi_col, width=1)

        if label:
            center_pt = self.project(cx, cy, z_top + 0.02, w, h, shake_x, shake_y)
            self.canvas.create_text(
                center_pt[0], center_pt[1],
                text=label,
                fill=label_col,
                font=("Segoe UI", 11, "bold"),
            )

    def draw_console_3d(self, w, h, t, shake_x, shake_y):
        shadow_pts = []
        for i in range(16):
            ang = i * (math.tau / 16)
            pt = self.project(math.cos(ang) * 2.75, math.sin(ang) * 2.75, -0.52, w, h, shake_x, shake_y)
            shadow_pts.extend([pt[0], pt[1]])
        self.canvas.create_polygon(shadow_pts, fill="#03050a", outline="")

        is_rev = (self.game_mode == "REVERSE" and self.screen in ("PLAY", "GAMEOVER"))
        base_rim = (
            "#2dd4bf" if self.win_flash > 0.1
            else ("#ff4257" if self.lose_flash > 0.1
                  else ("#f97316" if is_rev else "#243b61"))
        )
        self.draw_3d_prism(
            0.0, 0.0, -0.35, 0.02,
            radius=2.55, sides=8, angle_offset=math.pi / 8,
            top_col=(20, 29, 48), side_col=(11, 16, 28), rim_col=base_rim,
            w=w, h=h, shake_x=shake_x, shake_y=shake_y
        )

        for sw in self.shockwaves:
            pts = []
            for i in range(24):
                ang = i * (math.tau / 24)
                px = sw.x + math.cos(ang) * sw.r
                py = sw.y + math.sin(ang) * sw.r
                pt = self.project(px, py, sw.z, w, h, shake_x, shake_y)
                pts.extend([pt[0], pt[1]])
            faded = lerp_rgb((15, 23, 42), sw.color, clamp(sw.life, 0.0, 1.0))
            self.canvas.create_polygon(pts, fill="", outline=rgb_to_hex(faded), width=max(1, int(3.5 * sw.life)))

        drawables = []
        core_depth = self.project(0.0, 0.0, 0.15, w, h, shake_x, shake_y)[2]
        drawables.append((core_depth, "CORE", None))

        for code, cfg in PAD_CONFIG.items():
            px, py = cfg["pos"]
            d = self.project(px, py, 0.2, w, h, shake_x, shake_y)[2]
            drawables.append((d, "PAD", code))

        drawables.sort(key=lambda item: item[0], reverse=True)

        for _, kind, code in drawables:
            if kind == "CORE":
                pulse = 0.5 + 0.5 * math.sin(t * 3.0)
                if self.lose_flash > 0.05:
                    core_top = lerp_rgb((30, 40, 65), (255, 55, 75), self.lose_flash)
                    core_rim = "#ff4257"
                elif self.win_flash > 0.05:
                    core_top = lerp_rgb((30, 40, 65), (55, 255, 150), self.win_flash)
                    core_rim = "#39ff88"
                elif is_rev:
                    core_top = lerp_rgb((48, 22, 56), (130, 50, 25), pulse * 0.5)
                    core_rim = "#f97316"
                else:
                    core_top = lerp_rgb((22, 36, 62), (38, 95, 145), pulse * 0.5)
                    core_rim = "#38bdf8"
                hub_text = ("REV " if is_rev else "LVL ") + str(self.lvl) if self.screen == "PLAY" else "SIMON"
                self.draw_3d_prism(
                    0.0, 0.0, 0.02, 0.24,
                    radius=0.62, sides=12, angle_offset=0.0,
                    top_col=core_top, side_col=(12, 20, 35), rim_col=core_rim,
                    w=w, h=h, shake_x=shake_x, shake_y=shake_y,
                    label=hub_text, label_col="#e0f2fe"
                )
            else:
                cfg = PAD_CONFIG[code]
                px, py = cfg["pos"]
                glow = self.pad_glow[code]
                press = self.pad_press[code]

                z_top = 0.42 - 0.16 * press
                top_c = lerp_rgb(cfg["idle_top"], cfg["lit_top"], glow)
                side_c = lerp_rgb(cfg["idle_side"], cfg["lit_side"], glow)
                rim_c = cfg["glow_hex"] if glow > 0.15 else "#334155"

                if glow > 0.08:
                    halo_pts = []
                    for i in range(4):
                        ang = math.pi / 4 + i * (math.tau / 4)
                        hx = px + math.cos(ang) * (0.86 + 0.12 * glow)
                        hy = py + math.sin(ang) * (0.86 + 0.12 * glow)
                        pt = self.project(hx, hy, 0.03, w, h, shake_x, shake_y)
                        halo_pts.extend([pt[0], pt[1]])
                    self.canvas.create_polygon(halo_pts, fill="", outline=cfg["glow_hex"], width=max(1, int(3 * glow)))

                self.draw_3d_prism(
                    px, py, 0.02, z_top,
                    radius=0.78, sides=4, angle_offset=math.pi / 4,
                    top_col=top_c, side_col=side_c, rim_col=rim_c,
                    w=w, h=h, shake_x=shake_x, shake_y=shake_y,
                    label=cfg["label"],
                    label_col="#ffffff" if glow > 0.3 else "#cbd5e1"
                )

        for p in self.particles:
            sx, sy, depth = self.project(p.x, p.y, p.z, w, h, shake_x, shake_y)
            r = max(1.0, p.size * p.life * (7.0 / depth))
            col = rgb_to_hex(lerp_rgb((15, 25, 45), p.color, clamp(p.life, 0.0, 1.0)))
            self.canvas.create_oval(sx - r, sy - r, sx + r, sy + r, fill=col, outline="")

    # ---------------- HUD & Screen Overlays ----------------
    def draw_hud(self, w, h):
        self.draw_rounded_rect(20, 16, w - 20, 86, r=14, fill="#0d1424", outline="#1e2d4a", width=1.5)

        spd = 1.0 / level_on_time(self.lvl)
        mode_col = "#f97316" if self.game_mode == "REVERSE" else "#38bdf8"
        mode_lbl = "REV 2X" if self.game_mode == "REVERSE" else "CLASSIC"

        stats = [
            ("LEVEL", str(self.lvl), "#38bdf8", 75),
            ("SCORE", str(self.scr), "#39ff88", 180),
            ("BEST", str(self.high_score), "#facc15", 290),
            ("SPEED", "%.1fx" % spd, "#c084fc", 395),
            ("MODE", mode_lbl, mode_col, 505),
        ]
        for title, val, col, cx in stats:
            self.canvas.create_text(cx, 35, text=title, fill="#64748b", font=("Consolas", 9, "bold"))
            self.canvas.create_text(cx, 60, text=val, fill=col, font=("Segoe UI", 17, "bold"))

        # UART Telemetry badge
        badge_x1 = w - 345
        badge_x2 = w - 140
        self.draw_rounded_rect(badge_x1, 28, badge_x2, 74, r=10, fill="#090f1c", outline="#1e293b", width=1)

        if self.mode == "FPGA":
            dot_col = "#39ff88" if self.connected else "#ff4257"
            link_txt = self.port_name + " ONLINE" if self.connected else self.port_name + " OFFLINE"
        else:
            dot_col = "#a855f7"
            link_txt = "KEYBOARD DEMO"

        self.canvas.create_oval(badge_x1 + 14, 45, badge_x1 + 24, 55, fill=dot_col, outline="")
        self.canvas.create_text(
            badge_x1 + 32, 43, anchor="w", text=link_txt,
            fill="#e2e8f0", font=("Consolas", 9, "bold")
        )
        self.canvas.create_text(
            badge_x1 + 32, 60, anchor="w",
            text="LAST RX: '" + self.last_byte + "'  (#" + str(self.rx_count) + ")",
            fill="#64748b", font=("Consolas", 9)
        )

        def go_menu():
            self.cancel_demo_timers()
            self.disconnect_serial()
            self.screen = "MENU"

        self.draw_ui_button("hud_menu", w - 78, 51, 98, 44, "MENU", "#38bdf8", go_menu)

        # Input Countdown Timer Bar (visible during input phase)
        if self.in_input_phase and self.screen == "PLAY":
            frac = clamp(self.input_time_left / max(0.01, self.input_time_limit), 0.0, 1.0)
            bar_w = 420
            bx1 = w * 0.5 - bar_w / 2
            bx2 = w * 0.5 + bar_w / 2
            by1 = 98
            by2 = 122

            if frac > 0.5:
                bar_col = "#39ff88"
            elif frac > 0.25:
                bar_col = "#facc15"
            else:
                bar_col = "#ff4257"

            self.draw_rounded_rect(bx1, by1, bx2, by2, r=8, fill="#0b1222", outline="#1e2d4a", width=1.5)
            fill_x2 = bx1 + max(12, bar_w * frac)
            self.draw_rounded_rect(bx1 + 2, by1 + 2, fill_x2 - 2, by2 - 2, r=6, fill=bar_col, outline="")
            self.canvas.create_text(
                w * 0.5, (by1 + by2) / 2,
                text="INPUT TIMER: %.1fs" % max(0.0, self.input_time_left),
                fill="#070b14" if frac > 0.35 else "#ffffff",
                font=("Consolas", 9, "bold")
            )

        # Bottom status bar
        self.draw_rounded_rect(w * 0.5 - 290, h - 54, w * 0.5 + 290, h - 18, r=10, fill="#0d1424", outline="#1e2d4a", width=1)
        self.canvas.create_text(
            w * 0.5, h - 36, text=self.status_text,
            fill="#cbd5e1", font=("Consolas", 10, "bold")
        )

        # Floating banner
        if self.banner_timer > 0 and self.banner_text:
            alpha_scale = min(1.0, self.banner_timer * 2.0)
            by = 148 - (1.0 - alpha_scale) * 12
            self.draw_rounded_rect(w * 0.5 - 185, by - 20, w * 0.5 + 185, by + 20, r=12, fill="#0f172a", outline=self.banner_color, width=2)
            self.canvas.create_text(
                w * 0.5, by, text=self.banner_text,
                fill=self.banner_color, font=("Segoe UI", 13, "bold")
            )

    def draw_menu_overlay(self, w, h, t):
        pulse = 0.5 + 0.5 * math.sin(t * 2.5)
        self.canvas.create_text(
            w * 0.5, 64, text="SIMON SAYS",
            fill="#ffffff", font=("Segoe UI", 40, "bold")
        )
        sub_col = rgb_to_hex(lerp_rgb((56, 189, 248), (57, 255, 136), pulse))
        self.canvas.create_text(
            w * 0.5, 104, text="NEXYS A7 FPGA  //  3D ARCADE PRO",
            fill=sub_col, font=("Consolas", 12, "bold")
        )

        card_w = 600
        card_h = 185
        cx = w * 0.5
        cy = h - 118
        self.draw_rounded_rect(
            cx - card_w / 2, cy - card_h / 2, cx + card_w / 2, cy + card_h / 2,
            r=16, fill="#0b1120", outline="#1e3a5f", width=2
        )

        self.draw_ui_button(
            "btn_fpga", cx - 190, cy - 36, 182, 56,
            "PLAY ON FPGA", "#39ff88",
            lambda: self.start_game("FPGA"),
            subtext="SW0: CLASSIC / REV"
        )
        self.draw_ui_button(
            "btn_demo_c", cx, cy - 36, 178, 56,
            "DEMO: CLASSIC", "#a855f7",
            lambda: self.start_game("DEMO", "CLASSIC"),
            subtext="FORWARD ORDER"
        )
        self.draw_ui_button(
            "btn_demo_r", cx + 190, cy - 36, 182, 56,
            "DEMO: REVERSE", "#f97316",
            lambda: self.start_game("DEMO", "REVERSE"),
            subtext="BACKWARDS (2X PTS)"
        )
        self.draw_ui_button(
            "btn_settings", cx - 142, cy + 38, 264, 46,
            "SETTINGS & AUDIO", "#38bdf8",
            lambda: self.set_screen("SETTINGS")
        )
        self.draw_ui_button(
            "btn_help", cx + 142, cy + 38, 264, 46,
            "HOW TO PLAY", "#facc15",
            lambda: self.set_screen("HELP")
        )

        self.draw_rounded_rect(w - 195, 20, w - 20, 62, r=10, fill="#0d1424", outline="#2a3b5c", width=1)
        self.canvas.create_text(
            w - 108, 41, text="HIGH SCORE: " + str(self.high_score),
            fill="#facc15", font=("Consolas", 11, "bold")
        )

    def draw_settings_overlay(self, w, h):
        cx, cy = w * 0.5, h * 0.5
        cw, ch = 540, 420
        self.draw_rounded_rect(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2, r=18, fill="#0b1120", outline="#38bdf8", width=2)
        self.canvas.create_text(cx, cy - 170, text="SETTINGS & HARDWARE", fill="#ffffff", font=("Segoe UI", 20, "bold"))

        self.canvas.create_text(cx, cy - 115, text="SERIAL PORT (NEXYS A7 USB-UART)", fill="#94a3b8", font=("Consolas", 10, "bold"))
        ports = get_available_ports()

        def cycle_port():
            idx = ports.index(self.port_name) if self.port_name in ports else 0
            self.port_name = ports[(idx + 1) % len(ports)]

        self.draw_ui_button(
            "set_port", cx, cy - 72, 320, 46,
            "PORT: " + self.port_name + "  (CLICK TO SWITCH)", "#38bdf8", cycle_port
        )

        self.canvas.create_text(cx, cy - 18, text="VOICE AUDIO PLAYBACK", fill="#94a3b8", font=("Consolas", 10, "bold"))

        def toggle_sound():
            self.sound_enabled = not self.sound_enabled

        snd_txt = "SOUND: ON" if self.sound_enabled else "SOUND: MUTED"
        snd_col = "#39ff88" if self.sound_enabled else "#ff4257"
        self.draw_ui_button("set_snd", cx, cy + 22, 240, 44, snd_txt, snd_col, toggle_sound)

        self.canvas.create_text(cx, cy + 72, text="TEST WAV FILES", fill="#94a3b8", font=("Consolas", 10, "bold"))
        test_btns = [
            ("U", "GRN", "#39ff88", -160),
            ("L", "RED", "#ff4257", -80),
            ("R", "BLU", "#45a6ff", 0),
            ("D", "YLW", "#ffe838", 80),
            ("X", "LOSE", "#f97316", 160),
        ]
        for code, lbl, col, dx in test_btns:
            self.draw_ui_button(
                "tst_" + code, cx + dx, cy + 108, 70, 38, lbl, col,
                lambda c=code: self.test_pad_preview(c)
            )

        self.draw_ui_button("set_back", cx, cy + 170, 180, 42, "BACK TO MENU", "#cbd5e1", lambda: self.set_screen("MENU"))

    def test_pad_preview(self, code):
        if code in PAD_CONFIG:
            self.pad_glow[code] = 1.0
            self.pad_press[code] = 1.0
        play_wav(code, self.sound_enabled)

    def draw_help_overlay(self, w, h):
        cx, cy = w * 0.5, h * 0.5
        cw, ch = 620, 440
        self.draw_rounded_rect(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2, r=18, fill="#0b1120", outline="#facc15", width=2)
        self.canvas.create_text(cx, cy - 180, text="HOW TO PLAY", fill="#ffffff", font=("Segoe UI", 20, "bold"))

        lines = [
            ("1. TWO GAME MODES (FPGA SWITCH SW0)", "#f97316"),
            ("SW0 DOWN = CLASSIC: Repeat the sequence in forward order.", "#cbd5e1"),
            ("SW0 UP   = REVERSE: Repeat the sequence BACKWARDS for 2X points!", "#cbd5e1"),
            ("", "#ffffff"),
            ("2. DYNAMIC SPEED & INPUT TIMER", "#38bdf8"),
            ("Sequence playback speeds up every level (1.0x up to 3.3x).", "#cbd5e1"),
            ("Beat the countdown timer between each button press (5.0s -> 2.0s)!", "#cbd5e1"),
            ("", "#ffffff"),
            ("3. DYNAMIC SCORING", "#39ff88"),
            ("Score ticks up live over time + escalating level bonus (10 x Level) + speed bonus.", "#cbd5e1"),
            ("", "#ffffff"),
            ("4. UART PROTOCOL (9600 BAUD)", "#a855f7"),
            ("'U'/'L'/'R'/'D' Colors | 'C'/'V' Mode | 'I' Input Timer | 'W' Win | 'X'/'T' Lose", "#cbd5e1"),
        ]
        y_pos = cy - 135
        for text, col in lines:
            if text:
                is_hdr = text[0].isdigit()
                self.canvas.create_text(
                    cx, y_pos, text=text, fill=col,
                    font=("Consolas", 10, "bold") if is_hdr else ("Segoe UI", 10)
                )
            y_pos += 22

        self.draw_ui_button("help_back", cx, cy + 175, 180, 42, "BACK TO MENU", "#facc15", lambda: self.set_screen("MENU"))

    def draw_gameover_overlay(self, w, h):
        cx, cy = w * 0.5, h * 0.5
        cw, ch = 450, 310
        self.draw_rounded_rect(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2, r=18, fill="#120912", outline="#ff4257", width=2.5)
        self.canvas.create_text(cx, cy - 105, text="GAME OVER", fill="#ff4257", font=("Segoe UI", 28, "bold"))
        self.canvas.create_text(cx, cy - 68, text=self.gameover_reason, fill="#fca5a5", font=("Consolas", 12, "bold"))

        f_scr = getattr(self, "final_scr", 0)
        f_lvl = getattr(self, "final_lvl", 1)
        self.canvas.create_text(
            cx, cy - 30,
            text="FINAL SCORE: " + str(f_scr) + "   |   LEVEL: " + str(f_lvl) + "   |   " + self.game_mode,
            fill="#f8fafc", font=("Consolas", 11, "bold")
        )
        if self.new_record and f_scr > 0:
            self.canvas.create_text(cx, cy + 4, text="NEW HIGH SCORE!", fill="#facc15", font=("Segoe UI", 13, "bold"))
        else:
            self.canvas.create_text(cx, cy + 4, text="HIGH SCORE: " + str(self.high_score), fill="#94a3b8", font=("Consolas", 11))

        self.canvas.create_text(
            cx, cy + 40,
            text="Press any FPGA button or click Play Again",
            fill="#cbd5e1", font=("Segoe UI", 10)
        )

        self.draw_ui_button("go_retry", cx - 95, cy + 100, 165, 44, "PLAY AGAIN", "#39ff88", lambda: self.start_game(self.mode, self.game_mode))
        self.draw_ui_button("go_menu", cx + 95, cy + 100, 165, 44, "MAIN MENU", "#38bdf8", lambda: self.set_screen("MENU"))

    def set_screen(self, name):
        self.screen = name

    # ---------------- Main 60 FPS Loop ----------------
    def animate(self):
        now = time.time()
        dt = clamp(now - self.last_frame, 0.001, 0.05)
        self.last_frame = now
        t = now - self.start_time

        # Time-based survival score ticking during active play
        if self.screen == "PLAY" and self.game_active:
            rate = 2.0 if self.game_mode == "REVERSE" else 1.0
            self.score_accum += dt * rate
            if self.score_accum >= 1.0:
                gained = int(self.score_accum)
                self.scr += gained
                self.score_accum -= gained
                if self.scr > self.high_score:
                    self.high_score = self.scr
                    self.new_record = True

        # Input countdown timer update
        if self.screen == "PLAY" and self.in_input_phase:
            self.input_time_left -= dt
            if self.input_time_left <= 0.0:
                self.input_time_left = 0.0
                if self.mode == "DEMO":
                    self.handle_data("T")

        # Update camera smoothly
        if self.screen == "MENU":
            target_yaw = math.sin(t * 0.45) * 0.42
            target_pitch = 0.80 + math.sin(t * 0.6) * 0.05
        else:
            target_yaw = self.mouse_nx * 0.16
            target_pitch = 0.76 + self.mouse_ny * 0.06
        self.cam_yaw = lerp(self.cam_yaw, target_yaw, min(1.0, dt * 6.0))
        self.cam_pitch = lerp(self.cam_pitch, target_pitch, min(1.0, dt * 6.0))

        # Decay pad glows faster at higher levels to stay crisp with FPGA speedup
        glow_decay = 1.0 / max(0.28, level_on_time(self.lvl))
        for k in PAD_CONFIG:
            if self.pad_glow[k] > 0:
                self.pad_glow[k] = max(0.0, self.pad_glow[k] - dt * glow_decay)
            if self.pad_press[k] > 0:
                self.pad_press[k] = max(0.0, self.pad_press[k] - dt * 3.8)

        if self.banner_timer > 0:
            self.banner_timer = max(0.0, self.banner_timer - dt)
        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)
        if self.lose_flash > 0:
            self.lose_flash = max(0.0, self.lose_flash - dt * 1.8)
        if self.win_flash > 0:
            self.win_flash = max(0.0, self.win_flash - dt * 1.6)

        self.particles = [p for p in self.particles if p.update(dt)]
        self.shockwaves = [sw for sw in self.shockwaves if sw.update(dt)]

        shake_x = 0.0
        shake_y = 0.0
        if self.shake_timer > 0:
            mag = self.shake_timer * 22.0
            shake_x = random.uniform(-mag, mag)
            shake_y = random.uniform(-mag, mag)

        w = max(self.canvas.winfo_width(), 920)
        h = max(self.canvas.winfo_height(), 660)
        self.canvas.delete("all")
        self.hitboxes = []

        self.draw_background(w, h, t, shake_x, shake_y)
        self.draw_console_3d(w, h, t, shake_x, shake_y)

        if self.screen == "MENU":
            self.draw_menu_overlay(w, h, t)
        elif self.screen == "PLAY":
            self.draw_hud(w, h)
        elif self.screen == "SETTINGS":
            self.draw_settings_overlay(w, h)
        elif self.screen == "HELP":
            self.draw_help_overlay(w, h)
        elif self.screen == "GAMEOVER":
            self.draw_hud(w, h)
            self.draw_gameover_overlay(w, h)

        self.root.after(16, self.animate)


if __name__ == "__main__":
    root = tk.Tk()
    app = Simon3DApp(root)
    root.mainloop()
