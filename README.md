# Vivado Vectors
**Simon Game EC311**

## Overview

Our project recreates the classic memory game Simon on the Nexys A7 FPGA, with a Python GUI on the PC.

Each round, the FPGA adds a random move (Up, Down, Left, or Right) to a sequence that grows with every level the player passes. The player must repeat the sequence on the push buttons. A correct sequence levels the player up to the next round, while a wrong button or running out of time ends the game. Each level, the game also gets faster and the time limit gets shorter.

In short, the FPGA runs the whole game's logic, while the PC runs the Python GUI through UART, showing the moves, level, score, and sound effects, which we recorded through the board's microphone.

## Features
- Random sequence that grows by one per level, up to 16 levels
- Difficulty increases per level, getting faster every level with less time to press each button
- Reverse mode (SW0), which shifts the rule and makes it more challenging by requiring user to repeat the sequence backwards
- Lose the game by either pressing the wrong button, or running out of time
- Sound effects recorded by us using the board's microphone
- 3D Python GUI, which displays score, high score, and countdown timer.

## Group Members
Jacob Yehuda, Alex Van Ess, Winson Guo

## Demo Link
[insert youtube link here]

## How to Run
**Requirements:**
- Nexys A7 FPGA board
- Vivado
- Python 3 with pyserial (`pip install pyserial`)
- Windows PC (for sound)

**1) Program the FPGA**
Open Vivado, go to Hardware Manager → Program Device, and select `bitstream/simon_top.bit`.
OR
Build it yourself by creating a Vivado project with part `xc7a100tcsg324-1`. Add `src/simon_top.v`, `src/debounce.v`, and `src/uart_tx.v` as design sources and `constraints/nexys_a7.xdc` as the constraint file. Set `simon_top` as the top module, then select Generate Bitstream.

**2) Start the GUI**
Run `python simon_gui_v3.py` from the `gui/` folder. Click Play on FPGA, and choose the board's COM port in the Settings menu if needed (default is COM5). There's also a Demo mode to play with the keyboard without the FPGA.

**3) Play**
- SW0: Off = Classic mode, On = Reverse mode (set before starting the game)
- Any direction button: start a game
- BTNU / BTND / BTNL / BTNR: Up / Down / Left / Right
- BTNC: Reset

Displays:
- LD0–LD3 show the sequence and your inputs
- LD4 is on when Reverse mode is active

## How the Game Works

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
| `tools/save_wav_audio.py` | Saves mic recordings as WAV files |

## Testing
