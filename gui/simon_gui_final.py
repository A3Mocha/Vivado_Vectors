import tkinter as tk
import serial
import winsound

PORT = "COM4"
ser = serial.Serial(PORT, 9600, timeout=0)

win = tk.Tk()
win.title("Simon Says")
win.geometry("400x450")

lvl = 1
scr = 0

txt = tk.Label(win, text="Level: 1   Score: 0", font=("Arial", 16))
txt.pack(pady=15)

status = tk.Label(win, text="press any button on fpga", font=("Arial", 12))
status.pack(pady=5)

frame = tk.Frame(win)
frame.pack(pady=20)

up = tk.Label(frame, text="UP", bg="#226622", fg="white", width=10, height=4)
left = tk.Label(frame, text="LEFT", bg="#772222", fg="white", width=10, height=4)
right = tk.Label(frame, text="RIGHT", bg="#222277", fg="white", width=10, height=4)
down = tk.Label(frame, text="DOWN", bg="#888822", fg="white", width=10, height=4)

up.grid(row=0, column=1, padx=5, pady=5)
left.grid(row=1, column=0, padx=5, pady=5)
right.grid(row=1, column=2, padx=5, pady=5)
down.grid(row=2, column=1, padx=5, pady=5)

def play_sound(fname):
    winsound.PlaySound(fname, winsound.SND_FILENAME | winsound.SND_ASYNC)

def reset_colors():
    up.config(bg="#226622")
    left.config(bg="#772222")
    right.config(bg="#222277")
    down.config(bg="#888822")

def handle_data(c):
    global lvl, scr
    if c == 'U':
        up.config(bg="#00ff00")
        play_sound("new_green.WAV")
        win.after(900, reset_colors)
    elif c == 'L':
        left.config(bg="#ff0000")
        play_sound("new_red.WAV")
        win.after(900, reset_colors)
    elif c == 'R':
        right.config(bg="#0000ff")
        play_sound("new_blue.WAV")
        win.after(900, reset_colors)
    elif c == 'D':
        down.config(bg="#ffff00")
        play_sound("new_yellow.WAV")
        win.after(900, reset_colors)
    elif c == 'W':
        lvl = lvl + 1
        scr = scr + 10
        txt.config(text="Level: " + str(lvl) + "   Score: " + str(scr))
        status.config(text="nice! next level")
    elif c == 'X':
        lvl = 1
        scr = 0
        txt.config(text="Level: 1   Score: 0")
        status.config(text="game over")
        play_sound("new_you_lose.WAV")

def check_uart():
    if ser.in_waiting > 0:
        c = ser.read(1).decode('ascii', errors='ignore')
        print("got:", c)
        handle_data(c)
    win.after(20, check_uart)

win.after(20, check_uart)
win.mainloop()
