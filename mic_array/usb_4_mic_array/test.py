import usb.core
import usb.util
import time
import socket
import json
import math
import os
from tuning import Tuning

QUEST_IP="192.168.0.122"
UDP_IP = "127.0.0.1"
UDP_PORT = 9090

# 1. ReSpeaker v3.0 연결 (Vendor/Product ID 확인)
dev = usb.core.find(idVendor=0x2886, idProduct=0x0018)

if not dev:
    print("ReSpeaker를 찾을 수 없습니다")
    exit()


sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

if dev:
    mic_tuning = Tuning(dev)
    print(f"DOA 전송 시작->{QUEST_IP}:{UDP_PORT}")
    
    try:
        while True:
            # 칩에서 직접 방향(각도)과 목소리 여부를 읽음
            angle = mic_tuning.direction # 0~359도
            rad=math.radians(angle)
            is_speech = mic_tuning.read('VOICEACTIVITY') # 1: 목소리, 0: 소음
            
            x=math.cos(rad)
            y=math.sin(rad)
            z=0.2
            
            payload = {
                "src": [
                    {
                "id":1,
                "x": x,
                "y": y,
                "z": z,
                "activity": 0.9
                }
            ]
            # "angle": angle,
            # "is_speech": is_speech,
            # "timestamp": time.time()
            }
            
            json_output = json.dumps(payload, indent=4)
            
            with open("latest_data.json", "w") as f:
                json.dump(payload, f, indent=4)
                
            json_data=json.dumps(payload)
            sock.sendto(json_data.encode(), (QUEST_IP, UDP_PORT))
            
            if is_speech:
                print(angle)
                # print(f"Detected Voice at: {angle}°")
                # Unity로 데이터 전송
            
            time.sleep(0.05) # 10Hz 업데이트
    
    except KeyboardInterrupt:
        print("종료합니다.")
else:
    print("장치를 찾을 수 없습니다.")
    