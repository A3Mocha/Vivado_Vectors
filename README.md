# Vivado Vectors
**Simon Game EC311**

## Overview:

Our project recreates the classic game, Simon, a memory game using the Nexys A7 with a Python GUI on the PC.

Each round, the FPGA adds a random move (Up, Down, Left, or Right) to a sequence that grows with every level the player passes. The player must then repeat the sequence on the push buttons, with a proper sequence leveling the player up to the next round, while a wrong button or running out of time ends the game. The game also speeds up every level.

In short, the FPGA runs the whole game's logic, while the PC handles the Python GUI through UART, showing the moves, level, score, and sound effects, which we recorded through the board's microphone.

## Group Members: Jacob Yehuda, Alex Van Ess, Winson Guo

## Demo Link: https://youtu.be/1spxHQOuviM?is=oOz_N90Z6ez2xh5m
## Google Drive Video Link: https://drive.google.com/file/d/1fGuXxD4U75XdacIxClNVUFr9NqR14Wt9/view?usp=sharing

## How to Run:
**Requirements:**
- Nexys A7-100T FPGA board (the supplied bitstream targets `xc7a100tcsg324-1`)
- USB data cable to connect the board to the PC
- Vivado
- Python 3 with pyserial (`python -m pip install pyserial`)
- Windows PC (the game sounds use `winsound`, which only works on Windows)

**Files to download:**
The easiest way is to download the whole repo (green Code button --> Download ZIP) and unzip it, so the folders stay organized.

If you only want the files needed to play, download these and keep them organized like this:
```
bitstream/
  simon_top.bit
gui/
  simon_gui_v3.py
  new_blue.WAV
  new_green.WAV
  new_red.WAV
  new_yellow.WAV
  new_you_lose.WAV
```
The audio files must be in the same `gui/` folder as `simon_gui_v3.py`, or the game will run without sound.

**1) Program the FPGA**

Connect the board to the PC with a USB data cable and turn the board on. In Vivado, open **Hardware Manager --> Open Target --> Auto Connect**. Select **Program Device**, choose `bitstream/simon_top.bit` from the extracted repository, and program the board.

To build the bitstream yourself instead, create a Vivado RTL project targeting `xc7a100tcsg324-1`. Add `src/simon_top.v`, `src/debounce.v`, and `src/uart_tx.v` as design sources and `constraints/nexys_a7.xdc` as the constraint file. Set `simon_top` as the top module, then select **Generate Bitstream**. Use the generated bitstream to program the board.

**2) Start the GUI**

Open a terminal in the extracted repository's `gui/` folder and run:

```bash
python -m pip install pyserial
python simon_gui_v3.py
```

The install command is only needed the first time. Keep the WAV files in this same folder.

In Windows **Device Manager --> Ports (COM & LPT)**, find the board's COM port. In the GUI's **Settings**, click the port until it matches, then go back and click **Play on FPGA**. Close any other serial terminal using that COM port before connecting.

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

## Created vs. Implemented
**Implemented (existing ideas we built ourselves):**
- The Simon memory game
- UART serial communication
- Button debouncing
- LFSR random number generation
- PDM-to-PCM conversion for the board's microphone

**Created (our own additions):**
- Reverse mode, switched with SW0
- Adaptive difficulty: our own formulas that shorten the LED time, gap, and press time each level
- Our letter protocol between the FPGA and the PC
- Custom sound effects recorded with the board's microphone
- The 3D Python GUI with a countdown timer, scoring, and demo mode

## AI Attribution

**Done mostly by AI:**

- The new 3D Python GUI (`simon_gui_v3.py`), including the exponential scoring: our original Python GUI was written without AI. The new 3D version was generated using AI.

**AI assisted us with:**

- Developing and debugging the Verilog (`simon_top.v`, `debounce.v`, `uart_tx.v`), including implementing additional features such as timing between inputs and reverse mode.
- Developing testbenches (`tb/`): we decided what to test, used AI for implementation assistance, then simplified the code and ran it in Vivado to verify our design.

**Done without AI:**

- Writing the original Python GUI.
- Choosing the game’s features and behavior.
- Recording our sound effects with the board’s microphone.
- Testing the system on the FPGA.
- Creating the presentation and demo video.

## Verification
- **Simulation:** testbenches for the debouncer, UART, and full game check that each press counts once, every letter is sent correctly, and that wins, wrong presses, timeouts, reverse mode, and reset all work. All checks pass.
- **Checking the testbench:** we confirmed the full-game testbench fails when the sequence is entered in the wrong order in reverse mode, so it actually catches mistakes.
- **On the board:** we played the game on the Nexys A7 in both modes and checked that the LEDs, buttons, GUI, and sounds all matched.
- **GUI:** we checked that the GUI's timing formulas match the FPGA's, and tested it in demo mode without the board.
