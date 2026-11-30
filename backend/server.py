import asyncio
import json
import websockets

from backend.game import (
    create_player,
    move_player,
    shoot_player,
    update_game,
    get_game_state,
    remove_player,
    players
)

connected_clients = {}
udp_transport = None


async def broadcast_game_state():
    if not connected_clients:
        return

    message = json.dumps({
        "type": "game_state",
        "state": get_game_state()
    })

    await asyncio.gather(
        *[
            client.send(message)
            for client in list(connected_clients)
        ],
        return_exceptions=True
    )


class GameUDPProtocol(asyncio.DatagramProtocol):

    def connection_made(self, transport):
        print("UDP game processor running on port 5556")

    def datagram_received(self, data, address):
        try:
            message = json.loads(data.decode())

            player_id = message["player_id"]
            direction = message["direction"]

            if direction not in ["up", "down", "left", "right"]:
                return

            if player_id not in players:
                return

            # Process movement through UDP.
            move_player(player_id, direction)

            # Broadcast updated game state.
            asyncio.create_task(broadcast_game_state())

        except (ValueError, KeyError, TypeError):
            print("Invalid UDP movement packet")


async def game_loop():
    while True:
        update_game()
        await broadcast_game_state()
        await asyncio.sleep(1 / 30)


async def handle_player(websocket):
    player = create_player("Player")
    player_id = player["id"]

    connected_clients[websocket] = player_id

    print(f"Player connected: {player_id}")

    await websocket.send(json.dumps({
        "type": "welcome",
        "player_id": player_id
    }))

    await broadcast_game_state()

    try:
        async for raw_message in websocket:
            try:
                message = json.loads(raw_message)
                message_type = message.get("type")

                if message_type == "move":
                    direction = message.get("direction")

                    if direction in ["up", "down", "left", "right"]:
                        # Forward movement to the UDP processor.
                        packet = json.dumps({
                            "player_id": player_id,
                            "direction": direction
                        }).encode()

                        udp_transport.sendto(
                            packet,
                            ("127.0.0.1", 5556)
                        )

                elif message_type == "shoot":
                    target_x = float(message.get("target_x", 0))
                    target_y = float(message.get("target_y", 0))

                    shoot_player(
                        player_id,
                        target_x,
                        target_y
                    )

                elif message_type == "name":
                    name = str(message.get("name", "Player"))[:20]
                    players[player_id]["name"] = name

                await broadcast_game_state()

            except (ValueError, TypeError, KeyError):
                print("Invalid WebSocket message")

    except websockets.exceptions.ConnectionClosed:
        pass

    finally:
        connected_clients.pop(websocket, None)
        remove_player(player_id)

        print(f"Player disconnected: {player_id}")

        await broadcast_game_state()


async def main():
    global udp_transport

    print("Starting Multiplayer Arena...")

    loop = asyncio.get_running_loop()

    # Start UDP processor.
    udp_transport, protocol = await loop.create_datagram_endpoint(
        GameUDPProtocol,
        local_addr=("127.0.0.1", 5556)
    )

    game_task = asyncio.create_task(game_loop())

    try:
        async with websockets.serve(
            handle_player,
            "0.0.0.0",
            8765
        ):
            print("TCP/WebSocket server running on port 8765")
            print("UDP movement processor running on port 5556")

            await asyncio.Future()

    finally:
        game_task.cancel()
        udp_transport.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Game server stopped.")
