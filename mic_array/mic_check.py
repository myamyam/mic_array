import pyaudio
import numpy as np

CHANNELS = 4
RATE = 16000
CHUNK = 1024

p = pyaudio.PyAudio()

device_index = -1
for i in range(p.get_device_count()):
    dev_info = p.get_device_info_by_index(i)
    if "ReSpeaker" in dev_info['name'] or "ArrayUAC10" in dev_info['name']:
        device_index = i
        print(f"[{i}] 장치를 찾았습니다: {dev_info['name']}")
        break

if device_index == -1:
    print("ReSpeaker 장치를 찾을 수 없습니다. arecord -l을 다시 확인하세요.")
    exit()

stream = p.open(format=pyaudio.paInt16,
                channels=CHANNELS,
                rate=RATE,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=CHUNK)

print("--- 실시간 마이크 입력 감지 중 (Ctrl+C 종료) ---")

try:
    while True:
        data = stream.read(CHUNK, exception_on_overflow=False)
        audio_array = np.frombuffer(data, dtype=np.int16)
        
        volume = np.linalg.norm(audio_array) / np.sqrt(len(audio_array))
        print(f"실시간 볼륨: {volume:.2f}")

except KeyboardInterrupt:
    print("\n중단되었습니다.")
finally:
    stream.stop_stream()
    stream.close()
    p.terminate()
