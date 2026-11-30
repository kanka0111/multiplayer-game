import socket
import json

HOST = "127.0.0.1"
PORT = 5556

client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
client.settimeout(3)

player = {
    "player_id": "player1",
    "x": 100,
    "y": 150
}

client.sendto(json.dumps(player).encode(), (HOST, PORT))

try:
    data, server = client.recvfrom(1024)
    print("Server response:")
    print(json.loads(data.decode()))
except socket.timeout:
    print("No response. Check that the UDP server is running.")

client.close()