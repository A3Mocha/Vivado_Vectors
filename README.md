# Vivado Vectors
Simon game for EC311 final project

## Overview:

Our project recreates the classic game, Simon, a memory game using the Nexys A7 with a Python GUI on the PC. 

Each round, the FPGA selects a random move (Up, Down, left, or Right), to a sequence that grows per every level the user passes. The player must then repeat the sequence on the push buttons, with a proper sequence leveling the player up to the next round, while a wrong button ends the game.

In short, the FPGA runs the whole game's logic, while the PC handles the Python GUI through UART, showing the moves, level, score, and sound effect, which we recorded through the board's microphone.

## Group Members: Jacob Yehuda, Alex Van Ess, Winson Guo

## Demo Link: [insert youtube link here]

## How to Run: 
**Requirements:**
- Nexys A7 FPGA Board
- Vivado
- Python 3
- Windows PC

**1) Programming the FPGA**
Open Vivado and select bitstream/simon.top.bit
OR
Build it yourself by creating a Vivado project with part: xc7a100tcsg324-1, adding all the files in /src as design sources and the constraints/nexys_a7.xdc as the constraint file. Select generate bitsream after setting simon_top as the top module.

**2) Start the GUI** 
Set PORT in gui/simon_gui_final.py to the board's COM port. Then run python simon_gui_final.py from the gui/ folder.

**3) To play:**
SW0 - Off (Classic Mode), On (Reverse mode, which you must set before starting the game). 

BTNU / BTND / BTNL / BTNR --> Up/Down/Left/Right

BTNC --> Reset

Displays:
LD0-LD3 Displays the sequences and your inputs
LD4 is on when reverse mode is active

# Code Structure
```
src/
  simon_top.v
  debounce.v
  uart_tx.v
tb/
  tb_debounce.v
  tb_uart_tx.v
constraints/
  nexys_a7.xdc
gui/
  simon_gui_final.py
  simon_gui.py
bitstream/
  simon_top.bit
audio_recorder/
  src/
  constraints/
  audio_top.bit
  save_wav_audio.py
```

`simon_top` runs the game using `debounce` for the buttons, and `uart_tx` to connect it to the PC. The test benches in `tb/` verifies the debounce and UART files, and `audio_recorder/` was used to store our sound effects.
