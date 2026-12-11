# Vivado Vectors
**Simon Game EC311**

## Overview:

Our project recreates the classic game, Simon, a memory game using the Nexys A7 with a Python GUI on the PC.

Each round, the FPGA selects a random move (Up, Down, Left, or Right), to a sequence that grows per every level the user passes. The player must then repeat the sequence on the push buttons, with a proper sequence leveling the player up to the next round, while a wrong button or running out of time ends the game. The game also speeds up every level.

In short, the FPGA runs the whole game's logic, while the PC handles the Python GUI through UART, showing the moves, level, score, and sound effects, which we recorded through the board's microphone.

## Group Members: Jacob Yehuda, Alex Van Ess, Winson Guo

## Demo Link: https://youtu.be/1spxHQOuviM?is=oOz_N90Z6ez2xh5m

## How to Run:
**Requirements:**
- Nexys A7 FPGA Board
- Vivado
- Python 3 with pyserial (`pip install pyserial`)
- Windows PC

**1) Programming the FPGA**
Open Vivado, go to Hardware Manager --> Program Device, and select `bitstream/simon_top.bit`.
OR
Build it yourself by creating a Vivado project with part: xc7a100tcsg324-1, adding `simon_top.v`, `debounce.v`, and `uart_tx.v` from /src as design sources and `constraints/nexys_a7.xdc` as the constraint file. Select Generate Bitstream after setting simon_top as the top module.

**2) Start the GUI**
Run `python simon_gui_v3.py` from the gui/ folder. In Settings, click the port until it shows your board's COM port (found in Device Manager), then go back and click Play on FPGA.

No FPGA? Click Demo: Classic or Demo: Reverse to play with the arrow keys.

**3) To play:**
SW0 - Off (Classic Mode), On (Reverse Mode, which you must set before starting the game).

Press any button to start, watch the sequence, then repeat it with the buttons (backwards in Reverse Mode).

BTNU / BTND / BTNL / BTNR --> Up/Down/Left/Right

BTNC --> Reset

Displays:
- LD0-LD3 Displays the sequences and your inputs
- LD4 is on when reverse mode is active

## How the Game Works
| State | What it does |
|---|---|
| IDLE | Waits for a button press |
| MODE_TX | Sends the mode to the PC |
| ADD | Adds a random move |
| SHOW_ON / SHOW_OFF | Plays the sequence on the LEDs |
| INPUT | Checks your presses |
| WIN | Next level |
| LOSE | Game over, back to IDLE |

**Letters sent to the PC:**
- U / D / L / R --> a move
- C / V --> Classic / Reverse mode
- I --> your turn
- W --> round won
- X / T --> wrong button / out of time

## Code Structure
| File | Description |
|---|---|
| `src/simon_top.v` | Main game logic, runs the whole game |
| `src/debounce.v` | Cleans up button presses so each one counts once |
| `src/uart_tx.v` | Sends letters from the FPGA to the PC |
| `src/audio_recorder/top.v` | Top module for the mic recorder |
| `src/audio_recorder/pdm_to_pcm.v` | Turns the mic signal into audio samples |
| `src/audio_recorder/uart_tx.v` | Faster UART for sending audio to the PC |
| `tb/tb_debounce.v` | Tests the debouncer |
| `tb/tb_uart_tx.v` | Tests the UART |
| `tb/tb_simon_top.v` | Tests the full game |
| `constraints/nexys_a7.xdc` | Pin mapping for the game |
| `constraints/mic.xdc` | Pin mapping for the mic recorder |
| `gui/simon_gui_v3.py` | The 3D Python GUI |
| `gui/*.WAV` | Our sound effects |
| `bitstream/simon_top.bit` | Ready to program bitstream for the game |
| `bitstream/audio_top.bit` | Ready to program bitstream for the mic recorder |
| `src/audio_recorder/save_wav_audio.py` | Saves mic recordings as WAV files |

## Testing
Each testbench in `tb/` prints Passed or Failed for every check. To run one in Vivado, set it as the simulation top, run the simulation, and type `run all` in the Tcl console.
