# 🍉 Hand Gesture Controlled Fruit Ninja

An interactive Fruit Ninja-inspired game controlled entirely using real-time hand gestures powered by Computer Vision. Players slice fruits with their index finger captured through a webcam, creating a touchless gaming experience.

This project ships **two playable versions**:
- 🌐 **Web Version** *(Recommended)* — HTML5 Canvas + TypeScript, runs in a modern browser, powered by on-device MediaPipe WebAssembly.
- 🐍 **Python Desktop Version** — OpenCV window, powered by MediaPipe Python SDK.

---

## 📸 Preview

<img width="720" height="406" alt="image" src="https://github.com/user-attachments/assets/b78474a9-3bd7-4138-821a-940f66281af2" />

---

## ✨ Features

- **🎮 Dual Game Modes (Web & Desktop):** Play via a modern HTML5 web app in your browser or the original Python/OpenCV window.
- **🖐️ Real-Time Hand Gesture Recognition:** Touchless controls — your index finger tip is tracked by MediaPipe and becomes the slice cursor.
- **🍎 34 Custom Fruit Textures:** Integrated a set of 34 high-resolution premium fruit sprites (1024×1024 → optimized 160×160) with full transparency preserved.
- **🔥 Dynamic Slice Combos:** Slice 3+ fruits within 350ms to trigger animated 3D golden floating combo text (e.g. `3 FRUIT COMBO +3`).
- **💣 Bomb Obstacles:** Slicing a black bomb triggers a red flash and camera shake, and ends the game.
- **❤️ Classic Arcade HUD:** Warm wood board background, outlined gold score text, and three charcoal "X" strike marks that animate red and shake on a life loss.
- **💥 Colour-Matched Juice Splatters:** Each fruit produces a juice particle burst and background splatter in its own RGB colour — mathematically derived from the actual image pixels.
- **🎵 Synthesized Audio:** Generated `.wav` sound effects for slicing, explosions, and a looping background music track.
- **📴 Fully Offline Operation:** The MediaPipe WASM runtime, model files and fonts are served by the app itself, so the running game makes no external requests. Installing dependencies or building the Docker image needs a network connection.
- **⚡ Optimised Performance:** 24 FPS hand-tracking loop (lightweight `modelComplexity: 0`, 320×240 downscaled capture) decoupled from the 60 FPS canvas render loop.
- **🔄 Instant Restart:** One-click retry from the game-over screen without a page reload.
- **🖱️ Mouse / Touch Fallback:** Play without a camera.
- **⏱️ Refresh-Rate Independent:** Motion is time-based, so game speed matches on 60 Hz and high-refresh displays.

---

## 🛠️ Tech Stack

### 🌐 Web Version (Recommended)
| Layer | Technology |
|---|---|
| Rendering | HTML5 Canvas 2D API |
| Game Logic | TypeScript (strict), ES modules |
| Build | Vite |
| Hand Tracking | MediaPipe Hands `0.4.1646424915` (UMD, local WASM) |
| Server | nginx in Docker, or the Vite dev server |
| Styling | Vanilla CSS3 (animations, glassmorphism) |
| Quality | ESLint, Vitest |

### 🐍 Python Desktop Version
| Layer | Technology |
|---|---|
| Window & Capture | OpenCV (`cv2`) |
| Hand Tracking | MediaPipe Python SDK (`HandLandmarker`) |
| Audio | Pygame mixer |
| Numerical Math | NumPy |

---

## 📋 Prerequisites

### For the Web Version
- **Docker** with Docker Compose, **or** **Node.js 20.19+** for local development
- A modern browser with WebAssembly SIMD support (current Chrome, Edge, Firefox or Safari)
- A webcam (optional: mouse and touch also work)

### For the Python Desktop Version
- **Python 3.11+**
- A webcam
- Install Python dependencies:

```bash
pip install opencv-python mediapipe numpy pygame
```

> [!NOTE]
> `mediapipe` requires Python ≤ 3.12. If you are on Python 3.13+, use the web version instead — it runs the same AI model via WebAssembly in your browser.

---

## 📥 Installation

```bash
# 1. Clone the repository
git clone https://github.com/nikhilrjz1711/Handgesture_Controlled_FruitNinja.git

# 2. Enter the project folder
cd Handgesture_Controlled_FruitNinja
```

Game assets and the MediaPipe runtime are already in the repository — **no additional asset generation is required**.

---

## 🐳 Run with Docker

```bash
docker compose up --build
```

Then open **http://localhost:8080**, click **READY?** and allow camera access. Move your **index finger** to slice. To play without a camera, choose **Play with mouse / touch**.

| Task | Command |
|---|---|
| Build the image | `npm run docker:build` |
| Build and start in the background | `npm run docker:up` |
| Stop and remove the container | `npm run docker:down` |
| Follow the logs | `npm run docker:logs` |

The `npm run docker:*` shortcuts only call `docker compose`, so they work without `npm install`.

The port is bound to `127.0.0.1`, so the game is reachable only from the same machine. Browsers allow webcam access only on HTTPS or `localhost`; serving it to other devices would need HTTPS.

---

## 💻 Local dev

```bash
npm install && npm run dev
```

Then open **http://localhost:5173**.

| Task | Command |
|---|---|
| Type check | `npm run typecheck` |
| Lint | `npm run lint` |
| Unit tests | `npm test` |
| Production build into `dist/` | `npm run build` |
| Serve the production build | `npm run preview` |

Game constants are in `src/config.ts`. Set `timeBasedPhysics` to `false` to advance physics once per rendered frame instead of by elapsed time.

---

## 🐍 Python Desktop Version

```bash
python main.py
```

An OpenCV window titled **"Fruit Slicer"** will open and use your webcam. Move your index finger in front of the camera to slice fruits. The window can be resized and maximized freely.

---

## 🗄️ Legacy web version

The original JavaScript web game and its `server.py` are kept in `legacy/web/` for comparison. It does not run from that folder, because it expects `libs/` and `game_assets/` beside it, and it has a startup bug that stops the game loop. To run it as it was, check out the last commit before the port:

```bash
git checkout 81aeac4
python server.py    # then open http://localhost:8000/Fruit%20Slicer.html
```

---

## 📂 Project Structure

```text
Handgesture_Controlled_FruitNinja/
│
├── index.html               ← Web game page
├── src/
│   ├── main.ts              ← Entry point
│   ├── game.ts              ← Game loop, HUD, state machine
│   ├── rules.ts             ← Pure logic: scoring, combos, lives, hit test, motion
│   ├── config.ts            ← Game constants (playfield, gravity, fruit list, colours)
│   ├── fruits.ts            ← Fruit & Bomb entities
│   ├── effects.ts           ← Juice particles, splatters, shake, flash
│   ├── blade.ts             ← Blade trail
│   ├── input.ts             ← MediaPipe hand tracking, mouse and touch
│   ├── wood.ts              ← Wood background
│   ├── dom.ts               ← Typed element lookup
│   ├── mediapipe.d.ts       ← Types for the MediaPipe scripts
│   └── styles.css
├── tests/                   ← Vitest unit tests
├── public/
│   ├── mediapipe/           ← WASM runtime & TFLite models served to the browser
│   └── game_assets/         ← Background, fruit sprites, bomb, sounds
│
├── Dockerfile               ← Builds with Node, serves with nginx
├── docker-compose.yml
├── nginx.conf
├── package.json
│
├── main.py                  ← Python desktop entry point
├── gestures/                ← MediaPipe HandLandmarker wrapper (Python)
├── game/                    ← Python game logic
├── utils/                   ← Python helpers
├── game_assets/             ← Assets for the Python version
│
├── libs/mediapipe/          ← Original copy of the MediaPipe files
├── legacy/web/              ← Original JavaScript web version
├── scratch/                 ← Developer utility scripts (not required to play)
│
└── README.md
```

---

## 🎮 Controls

### Web Version

| Action | Control |
|---|---|
| Slice Fruit / Bomb | Move your index finger in front of the webcam, hover the mouse, or drag on a touch screen |
| Start with Hand Tracking | Click **READY?** (falls back to mouse/touch if the camera is unavailable) |
| Start without Camera | Click **Play with mouse / touch** |
| Pause / Resume | **Pause** and **RESUME** buttons |
| Mute | Speaker button |
| Restart After Game Over | Click **PLAY AGAIN** |
| Back to Start Screen | Click **MENU** |

### Python Desktop Version

| Action | Control |
|---|---|
| Slice Fruit / Bomb | Move Index Finger in front of webcam |
| Restart Game | `R` key (only after game over) |
| Quit Game | `Q` key |

---

## 🍎 Gameplay

- **Random Fruit Spawns:** Fruits arc up from the bottom of the screen with random velocities, angles, and spin.
- **Gesture Slicing:** Your index finger tip is tracked in real-time. Move it quickly through a fruit to slice it.
- **Slice Combos:** Cutting multiple fruits within 350ms triggers a golden combo text popup and awards bonus points.
- **Avoid Bombs:** Black bombs appear among the fruits — slicing one triggers an explosion and ends the game.
- **Missed Fruits Cost Lives:** Any fruit that falls past the bottom boundary without being sliced deducts a life.
- **Game Over:** The game ends when all 3 lives are lost.

---

## 🔧 Regenerating Game Assets (Optional)

The game comes with pre-generated assets. These scripts only need to be run if you want to regenerate them from scratch.

**Generate background + sounds:**
```bash
python scratch/generate_assets.py
```

**Re-process custom fruit textures (requires the `34 v6.1 Fruits 1024x1024` folder):**
```bash
python scratch/copy_and_resize_fruits.py
python scratch/analyze_fruit_colors.py
```

> [!NOTE]
> The scripts write to `game_assets/`. For the web version, also copy the changed files into `public/game_assets/`, and after `analyze_fruit_colors.py` copy the RGB values from `game_assets/fruit_colors.json` into `fruitColors` in `src/config.ts`.

---

## 🔮 Future Enhancements

- 📈 **Difficulty Modes:** Arcade, Zen, and Time Attack variants with progressive speed scaling.
- 👥 **Multiplayer:** Cooperative local play with dual-hand gesture tracking.
- 🏆 **Leaderboards:** Online/local high-score panel.
- ⚙️ **Settings Menu:** Audio levels, camera source selection, gesture sensitivity calibration.
- 💎 **Power-Ups:** Freeze time, double score, and shield items.
- 📱 **Mobile Support:** Portrait layout and HTTPS hosting for phones.

---

## 👨‍💻 Author

**Nikhil Raj**

B.Tech – Artificial Intelligence & Data Science

GitHub: https://github.com/nikhilrjz1711

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

## ⭐ Support

If you found this project useful, please consider giving it a ⭐ on GitHub.
