# 🍉 Hand Gesture Controlled Fruit Ninja

An interactive Fruit Ninja-inspired game controlled entirely using real-time hand gestures powered by Computer Vision. Players slice fruits with their index finger captured through a webcam, creating a touchless gaming experience.

This project ships **two playable versions**:
- 🌐 **Web Version** *(Recommended)* — HTML5 Canvas + JavaScript, runs in any browser, powered by on-device MediaPipe WebAssembly.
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
- **💣 Bomb Obstacles:** Slicing a black bomb triggers a shockwave animation, camera shake, and a life deduction.
- **❤️ Classic Arcade HUD:** Warm wood board background, outlined gold score text, and three charcoal "X" strike marks that animate red and shake on a life loss.
- **💥 Colour-Matched Juice Splatters:** Each fruit produces a juice particle burst and background splatter in its own RGB colour — mathematically derived from the actual image pixels.
- **🎵 Synthesized Audio:** Generated `.wav` sound effects for slicing, explosions, and a looping background music track.
- **📴 Fully Offline Operation:** MediaPipe WASM runtimes and model files are bundled locally in `libs/mediapipe/` — no internet required after cloning.
- **⚡ Optimised Performance:** 24 FPS hand-tracking loop (lightweight `modelComplexity: 0`, 320×240 downscaled capture) decoupled from the 60 FPS canvas render loop.
- **🔄 Instant Restart:** One-click retry from the game-over screen without a page reload.

---

## 🛠️ Tech Stack

### 🌐 Web Version (Recommended)
| Layer | Technology |
|---|---|
| Rendering | HTML5 Canvas 2D API |
| Game Logic | JavaScript ES6 Classes |
| Hand Tracking | MediaPipe Hands (UMD, local WASM) |
| Server | Python `http.server` with custom MIME types |
| Styling | Vanilla CSS3 (animations, glassmorphism) |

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
- **Python 3.8+** (only needed to run the local HTTP server)
- A modern browser: Chrome 90+, Firefox 88+, or Edge 90+
- A webcam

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

The `game_assets/` folder (backgrounds, fruit sprites, sounds) and the `libs/mediapipe/` folder (WebAssembly runtime) are already bundled in the repository — **no additional asset generation is required**.

---

## 🚀 How to Run

### ▶️ Option 1 — Web Version (Recommended)

The web version requires a proper HTTP server due to browser security policies for WebAssembly. **Do NOT open `Fruit Slicer.html` directly as a `file://` URL** — the WASM modules will fail to load.

**Step 1: Start the custom server**

```bash
python server.py
```

You should see:
```
Hosting Fruit Slicer on http://localhost:8000
WebAssembly (.wasm) MIME type configuration loaded successfully.
```

**Step 2: Open the game in your browser**

Navigate to:
```
http://localhost:8000/Fruit%20Slicer.html
```

**Step 3: Grant camera permission**

When the browser prompts for webcam access, click **Allow**.

**Step 4: Play!**

Click **READY?** on the start screen. Hold your hand in view of the camera and move your **index finger** to slice fruits.

> [!IMPORTANT]
> Always use `python server.py` — **not** `python -m http.server`. The default Python server does not set the correct `application/wasm` MIME type on Windows, which causes the hand-tracking WebAssembly module to fail silently.

---

### ▶️ Option 2 — Python Desktop Version

```bash
python main.py
```

An OpenCV window titled **"Virtual Fruit Ninja"** will open, capturing your webcam. Move your index finger in front of the camera to slice fruits. The window can be resized and maximized freely.

---

## 📂 Project Structure

```text
Virtual-Game-Controller/
│
├── Fruit Slicer.html        ← Web game entry point (open via server)
├── server.py                ← Custom HTTP server (required for WASM MIME types)
│
├── blade.js                 ← Sword-trail drawing (tapered metallic core)
├── config.js                ← All game constants (canvas size, gravity, fruit list, colors)
├── effects.js               ← JuiceSplash / Splatter / EffectsManager classes
├── fruits.js                ← Fruit & Bomb physics, slice animation, collision detection
├── game.js                  ← Main game loop, HUD, combos, state machine
├── input.js                 ← MediaPipe WASM hand tracking, 24 FPS rate-limiter
├── wood.js                  ← Procedural wood background renderer
│
├── main.py                  ← Python desktop entry point
├── gestures/
│   └── detector.py          ← MediaPipe HandLandmarker wrapper (Python)
├── game/
│   ├── game_engine.py       ← Python game loop & fruit spawner
│   ├── fruit.py             ← Python Fruit entity
│   ├── bomb.py              ← Python Bomb entity
│   ├── score.py             ← Lives & score tracker
│   └── sound.py             ← Pygame audio manager
├── utils/
│   ├── fps.py               ← FPS counter helper
│   └── image_loader.py      ← Asset loading helper
│
├── libs/
│   └── mediapipe/           ← Locally bundled WASM runtime & TFLite models
│       ├── hands.js
│       ├── hand_landmark_full.tflite
│       ├── hand_landmark_lite.tflite
│       └── *.wasm           ← WebAssembly binary modules
│
├── game_assets/
│   ├── background/
│   │   └── background_plain.png         ← Procedurally generated wood board
│   ├── fruits/
│   │   └── fruit_01.png … fruit_34.png  ← 34 custom fruit sprites (160×160)
│   ├── bomb/
│   │   └── bomb.png
│   └── sounds/
│       ├── slice.wav
│       ├── explosion.wav
│       └── bgmusic.wav
│
├── scratch/                 ← Developer utility scripts (not required to play)
│   ├── generate_assets.py          ← Procedural asset generator (background, sounds)
│   ├── copy_and_resize_fruits.py   ← Batch-resize 1024×1024 → 160×160 fruit textures
│   └── analyze_fruit_colors.py     ← Auto-derive juice RGB colors from fruit pixels
│
└── README.md
```

---

## 🎮 Controls

### Web Version

| Action | Control |
|---|---|
| Slice Fruit / Bomb | Move Index Finger in front of webcam |
| Start Game | Click **READY?** on the start screen |
| Restart After Game Over | Click **PLAY AGAIN** on the game-over screen |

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
- **Avoid Bombs:** Black bombs appear among the fruits — slicing one triggers an explosion and removes a life.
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
> After running `analyze_fruit_colors.py`, copy the resulting RGB values from `game_assets/fruit_colors.json` into the `fruitColors` object inside `config.js`.

---

## 🔮 Future Enhancements

- 📈 **Difficulty Modes:** Arcade, Zen, and Time Attack variants with progressive speed scaling.
- 👥 **Multiplayer:** Cooperative local play with dual-hand gesture tracking.
- 🏆 **Leaderboards:** Online/local high-score panel.
- ⚙️ **Settings Menu:** Audio levels, camera source selection, gesture sensitivity calibration.
- 💎 **Power-Ups:** Freeze time, double score, and shield items.
- 📱 **Mobile Support:** Touch-based slicing fallback for mobile browsers.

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
