import serial
import wave
from datetime import datetime


PORT = 'COM5'
BAUD = 1000000
SAMPLE_RATE = 15625


ser = serial.Serial(PORT, BAUD, timeout=0.1)
ser.reset_input_buffer()


print("Ready! Hold BTNU to record, release BTNU to auto-save. Press Ctrl+C to exit.\n")


audio_bytes = bytearray()


try:
    while True:
        data = ser.read(2048)
        if data:
            if not audio_bytes:
                print("Recording...", end="", flush=True)
            audio_bytes.extend(data)
        elif audio_bytes:
            # When BTNU is released, data stops arriving (timeout hits) -> save file
            filename = f"rec_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
            with wave.open(filename, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(1)
                wf.setframerate(SAMPLE_RATE)
                wf.writeframes(audio_bytes)
           
            duration = len(audio_bytes) / SAMPLE_RATE
            print(f" Saved {filename} ({duration:.2f}s)")
            audio_bytes.clear()


except KeyboardInterrupt:
    print("\nExited recorder.")
finally:
    ser.close()
