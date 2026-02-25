import socket
import json

def start_odas_listener(ip='127.0.0.1', port=9001):
    # TCP 소켓 설정
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((ip, port))
    server_socket.listen(1)
    
    print(f"Waiting for ODAS Core connection on {port}...")
    conn, addr = server_socket.accept()
    print(f"Connected by {addr}")
    
    buffer = ""
    try:
        while True:
            data = conn.recv(4096).decode('utf-8')
            if not data:
                break
            
            buffer += data
            # ODAS JSON은 각 객체가 \n 또는 특정 구분자로 나뉠 수 있습니다.
            if "}" in buffer:
                try:
                    # 완결된 JSON 객체 추출 시도
                    start_idx = buffer.find("{")
                    end_idx = buffer.find("}") + 1
                    json_str = buffer[start_idx:end_idx]
                    
                    obj = json.loads(json_str)
                    
                    # 'src' 필드에서 추적된 소스(Tracked sources) 찾기
                    if 'src' in obj:
                        for source in obj['src']:
                            # 소스 에너지가 일정 수준 이상인 경우만 출력 (ID 0이 아님)
                            if source['E'] > 0.5: 
                                x, y, z = source['x'], source['y'], source['z']
                                print(f"Source ID {source['id']} | x: {x:.2f}, y: {y:.2f}, z: {z:.2f}")
                    
                    buffer = buffer[end_idx:] # 처리한 데이터 삭제
                except json.JSONDecodeError:
                    continue
    except KeyboardInterrupt:
        print("Stopping...")
    finally:
        conn.close()
        server_socket.close()

if __name__ == "__main__":
    start_odas_listener()