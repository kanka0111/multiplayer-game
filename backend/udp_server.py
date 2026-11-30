import socket
import json

HOST = "0.0.0.0"
PORT = 5556

udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
udp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
udp_socket.bind((HOST, PORT))

print(f"UDP server running on port {PORT}")

player_positions = {}

while True:
    data, address = udp_socket.recvfrom(1024)

    try:
        message = json.loads(data.decode())
        player_id = message["player_id"]

        player_positions[player_id] = {
            "x": message["x"],
            "y": message["y"]
        }

        response = json.dumps(player_positions).encode()
        udp_socket.sendto(response, address)

    except (ValueError, KeyError) as error:
        print("Invalid message:", error)