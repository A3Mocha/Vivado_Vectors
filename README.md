# Vivado Vectors
Simon game for EC311 final project

Group Members: Jacob Yehuda, Alex Van Ess, Winson Guo

Demo Link: [insert youtube link here]

Instructions:
How to launch the game: Open the project in Vivado and encode your FPGA. Then in the folder that your code lives in run the command "python simon_gui_v3.py" in your command prompt.


Rules to play the game: We have created the game Simon like the old handheld memory game. Our Simon has 3D visuals. It is a memory game, you must repeat the colors that the game outputs in the same order in a certain amount of time.


Overview:

Our project recreates the classic game, Simon, a memory game using the Nexus A7 with a Python GUI on the PC. 

Each round, the FPGA selects a random move (Up, Down, left, or Right), to a sequence that grows per every level the user passes. The player must then repeat the sequence on the push buttons, with a proper sequence leveling the player up to the next round, while a wrong button ends the game.

In short, the FPGA runs the whole game's logic, while the PC handles the Python GUI through UART, showing the moves, level, score, and sound effect, which we recorded through the board's microphone.


