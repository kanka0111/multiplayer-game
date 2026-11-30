const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");

const statusText = document.getElementById("status");
const playerIdText = document.getElementById("player-id");
const scoreboard = document.getElementById("scoreboard");

const wsHost = window.location.hostname.replace(
    /-\d+\.app\.github\.dev$/,
    "-8765.app.github.dev"
);

const socket = new WebSocket(`wss://${wsHost}`);

let myPlayerId = null;
let players = [];
let bullets = [];

socket.onopen = () => {
    statusText.textContent = "Connected";
    statusText.style.color = "#22c55e";
};

socket.onmessage = (event) => {
    const message = JSON.parse(event.data);

    if (message.type === "welcome") {
        myPlayerId = message.player_id;
        playerIdText.textContent = "Player: " + myPlayerId;

        socket.send(JSON.stringify({
            type: "name",
            name: "Player " + myPlayerId
        }));
    }

    if (message.type === "game_state") {
        players = message.state.players;
        bullets = message.state.bullets || [];

        drawGame();
        updateScoreboard();
    }
};

socket.onerror = () => {
    statusText.textContent = "Connection error";
};

socket.onclose = () => {
    statusText.textContent = "Disconnected";
};

function drawGame() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Arena grid
    ctx.strokeStyle = "#374151";

    for (let x = 0; x <= 800; x += 40) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, 600);
        ctx.stroke();
    }

    for (let y = 0; y <= 600; y += 40) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(800, y);
        ctx.stroke();
    }

    // Draw bullets
    bullets.forEach((bullet) => {
        ctx.beginPath();
        ctx.arc(bullet.x, bullet.y, 5, 0, Math.PI * 2);
        ctx.fillStyle = "#facc15";
        ctx.fill();
    });

    // Draw players
    players.forEach((player) => {
        ctx.beginPath();
        ctx.arc(player.x, player.y, 15, 0, Math.PI * 2);

        ctx.fillStyle =
            player.id === myPlayerId ? "#22c55e" : "#38bdf8";

        ctx.fill();

        // Player name
        ctx.fillStyle = "white";
        ctx.font = "13px Arial";
        ctx.textAlign = "center";
        ctx.fillText(player.name, player.x, player.y - 23);

        // Health bar
        ctx.fillStyle = "#ef4444";
        ctx.fillRect(player.x - 20, player.y + 21, 40, 5);

        ctx.fillStyle = "#22c55e";
        ctx.fillRect(
            player.x - 20,
            player.y + 21,
            40 * (player.health / 100),
            5
        );
    });
}

function updateScoreboard() {
    scoreboard.innerHTML = "";

    players.forEach((player) => {
        const item = document.createElement("li");

        item.textContent =
            `${player.name} | Health: ${player.health} | Score: ${player.score}`;

        scoreboard.appendChild(item);
    });
}

// Movement controls
const keys = {};

document.addEventListener("keydown", (event) => {
    const key = event.key.toLowerCase();

    if (["arrowup", "arrowdown", "arrowleft", "arrowright", " "].includes(key)) {
        event.preventDefault();
    }

    keys[key] = true;
});

document.addEventListener("keyup", (event) => {
    keys[event.key.toLowerCase()] = false;
});

setInterval(() => {
    if (socket.readyState !== WebSocket.OPEN) return;

    let direction = null;

    if (keys["w"] || keys["arrowup"]) {
        direction = "up";
    } else if (keys["s"] || keys["arrowdown"]) {
        direction = "down";
    } else if (keys["a"] || keys["arrowleft"]) {
        direction = "left";
    } else if (keys["d"] || keys["arrowright"]) {
        direction = "right";
    }

    if (direction) {
        socket.send(JSON.stringify({
            type: "move",
            direction: direction
        }));
    }
}, 50);

// Mouse shooting
canvas.addEventListener("click", (event) => {
    if (socket.readyState !== WebSocket.OPEN) return;

    const rect = canvas.getBoundingClientRect();

    const targetX =
        (event.clientX - rect.left) * canvas.width / rect.width;

    const targetY =
        (event.clientY - rect.top) * canvas.height / rect.height;

    socket.send(JSON.stringify({
        type: "shoot",
        target_x: targetX,
        target_y: targetY
    }));
});