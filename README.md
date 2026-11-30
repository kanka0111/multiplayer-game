# multiplayer-game
Real-time multiplayer game using TCP and UDP
# Multiplayer Arena

A real-time multiplayer arena shooter built with Python, JavaScript, TCP and UDP.

## Features
- Multiple simultaneous players
- WASD and arrow-key movement
- Mouse-controlled shooting
- Bullet collision and damage
- Health, scoring and respawning
- Real-time multiplayer synchronization

## Technologies
- Python
- JavaScript
- HTML5 Canvas and CSS
- WebSockets over TCP
- UDP sockets

## Network Architecture
- TCP/WebSocket (port 8765): browser connections, shooting commands and game-state updates.
- UDP (port 5556): backend movement datagrams and movement processing.

The browser communicates with the Python backend through WebSockets. The backend forwards movement commands to its UDP processor.

## Project Structure
- `backend/`: game engine and networking
- `frontend/`: browser interface and game controls
- `ai/`: AI-related project code
- `requirements.txt`: Python dependencies

## Installation

Requires Python 3.10 or newer.

Clone the repository:

```bash
git clone https://github.com/kanka0111/multiplayer-game.git
cd multiplayer-game
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Application

Start the backend from the project root:

```bash
python -m backend.server
```

In a second terminal, start the frontend:

```bash
python -m http.server 5500 --directory frontend
```

Open the forwarded port 5500 address in your browser. Ensure port 8765 is also accessible.

## Controls
- W / A / S / D: Move
- Arrow keys: Move
- Mouse click: Shoot

## Agentic AI Development

ChatGPT was used as an AI development partner to help plan the architecture, generate and improve code, debug networking issues, and test the application. The developer reviewed and ran the code in GitHub Codespaces.

## Repository

https://github.com/kanka0111/multiplayer-game