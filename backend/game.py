import uuid
import math
import time

players = {}
bullets = {}

ARENA_WIDTH = 800
ARENA_HEIGHT = 600
PLAYER_SPEED = 5
PLAYER_RADIUS = 15
BULLET_SPEED = 9
BULLET_RADIUS = 5
BULLET_DAMAGE = 25
RESPAWN_TIME = 2

last_shot = {}


def create_player(name):
    player_id = str(uuid.uuid4())[:8]

    # Give each player a different starting position.
    index = len(players)

    players[player_id] = {
        "id": player_id,
        "name": name,
        "x": 100 + (index % 5) * 120,
        "y": 100 + (index // 5) * 100,
        "health": 100,
        "score": 0,
        "respawn_at": 0
    }

    return players[player_id]


def move_player(player_id, direction):
    if player_id not in players:
        return

    player = players[player_id]

    if player["health"] <= 0:
        return

    if direction == "up":
        player["y"] -= PLAYER_SPEED
    elif direction == "down":
        player["y"] += PLAYER_SPEED
    elif direction == "left":
        player["x"] -= PLAYER_SPEED
    elif direction == "right":
        player["x"] += PLAYER_SPEED

    player["x"] = max(
        PLAYER_RADIUS,
        min(ARENA_WIDTH - PLAYER_RADIUS, player["x"])
    )

    player["y"] = max(
        PLAYER_RADIUS,
        min(ARENA_HEIGHT - PLAYER_RADIUS, player["y"])
    )


def shoot_player(player_id, target_x, target_y):
    if player_id not in players:
        return

    player = players[player_id]

    if player["health"] <= 0:
        return

    now = time.time()

    # Limit firing rate.
    if now - last_shot.get(player_id, 0) < 0.3:
        return

    dx = target_x - player["x"]
    dy = target_y - player["y"]
    distance = math.hypot(dx, dy)

    if distance == 0:
        return

    dx /= distance
    dy /= distance

    bullet_id = str(uuid.uuid4())[:8]

    bullets[bullet_id] = {
        "id": bullet_id,
        "owner": player_id,
        "x": player["x"],
        "y": player["y"],
        "vx": dx * BULLET_SPEED,
        "vy": dy * BULLET_SPEED,
        "created": now
    }

    last_shot[player_id] = now


def update_game():
    now = time.time()

    # Move bullets and check collisions.
    for bullet_id in list(bullets):
        bullet = bullets[bullet_id]

        bullet["x"] += bullet["vx"]
        bullet["y"] += bullet["vy"]

        # Remove bullets that leave the arena or expire.
        if (
            bullet["x"] < 0
            or bullet["x"] > ARENA_WIDTH
            or bullet["y"] < 0
            or bullet["y"] > ARENA_HEIGHT
            or now - bullet["created"] > 3
        ):
            bullets.pop(bullet_id, None)
            continue

        # Check whether the bullet hits another player.
        for player_id, player in players.items():

            if player_id == bullet["owner"]:
                continue

            if player["health"] <= 0:
                continue

            distance = math.hypot(
                bullet["x"] - player["x"],
                bullet["y"] - player["y"]
            )

            if distance < PLAYER_RADIUS + BULLET_RADIUS:
                player["health"] -= BULLET_DAMAGE

                if player["health"] <= 0:
                    player["health"] = 0

                    attacker = players.get(bullet["owner"])

                    if attacker:
                        attacker["score"] += 1

                    player["respawn_at"] = now + RESPAWN_TIME

                bullets.pop(bullet_id, None)
                break

    # Respawn eliminated players.
    for index, player in enumerate(players.values()):
        if player["health"] == 0 and now >= player["respawn_at"]:
            player["health"] = 100
            player["x"] = 100 + (index % 5) * 120
            player["y"] = 100 + (index // 5) * 100


def get_game_state():
    return {
        "players": list(players.values()),
        "bullets": list(bullets.values()),
        "arena": {
            "width": ARENA_WIDTH,
            "height": ARENA_HEIGHT
        }
    }


def remove_player(player_id):
    players.pop(player_id, None)
    last_shot.pop(player_id, None)

    # Remove bullets belonging to disconnected players.
    for bullet_id in list(bullets):
        if bullets[bullet_id]["owner"] == player_id:
            bullets.pop(bullet_id, None)
