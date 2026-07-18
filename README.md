# 🍉 Hand Gesture Controlled Fruit Ninja

An interactive Fruit Ninja-inspired game controlled entirely using real-time hand gestures powered by Computer Vision. Players slice fruits with their index finger captured through a webcam, creating a touchless gaming experience without requiring a mouse or keyboard.

---

## 📸 Preview

<img width="720" height="406" alt="image" src="https://github.com/user-attachments/assets/b78474a9-3bd7-4138-821a-940f66281af2" />

---

## ✨ Features

- **🖐️ Real-Time Hand Gesture Recognition:** Responsive and seamless tracking of player hand gestures to control the blade.
- **📷 Webcam-Based Interaction:** Play the game touchlessly using any standard integrated or external webcam.
- **🤖 MediaPipe Hand Landmark Detection:** Utilizes high-precision machine learning models from Google MediaPipe to locate and track hand joints.
- **🍎 Fruit Slicing Animations:** Dynamic visual effects and animations triggered when a fruit is sliced.
- **💣 Bomb Detection:** Strategic obstacles; slicing a bomb triggers an explosion and costs lives.
- **❤️ Lives and Score Management:** Keep track of your performance with a real-time HUD displaying active lives and current score.
- **🎵 Sound Effects:** Relish custom audio feedback for fruit slicing, menu selections, and bomb explosions.
- **🎶 Background Music:** Engaging, upbeat theme music that enhances the arcade-style gameplay.
- **🖼️ Cartoon Game Assets:** Hand-picked, stylized high-quality fruit, bomb, background, and UI graphic assets.
- **🧩 Modular Architecture:** Clean, decoupled design separating game state, gestures, utility helpers, and visual assets.
- **⚡ Smooth Gameplay:** Optimized rendering and processing loop ensures minimal latency and maximum FPS.
- **🔄 Restart Functionality:** Seamlessly retry or restart the game directly from the game-over screen.
- **🛠️ Object-Oriented Implementation:** Pure Python OOP codebase built for readability, extensibility, and maintainability.

---

## 🛠️ Tech Stack

- **Python 3.11+** - Core programming language.
- **OpenCV** - Real-time computer vision processing and video capturing.
- **MediaPipe** - Machine learning pipeline for hand landmarker tracking.
- **NumPy** - Optimized array calculations for visual coordinate transformation.
- **Pygame** - Audio system management and multimedia control.
- **Computer Vision** - Gesture detection paradigm and camera input analysis.

---

## 📥 Installation

Follow these steps to clone the repository and set up the game environment:

```bash
git clone https://github.com/nikhilrjz1711/Handgesture_Controlled_FruitNinja.git

cd Handgesture_Controlled_FruitNinja

pip install -r requirements.txt

python main.py
```

> [!NOTE]  
> If `requirements.txt` does not exist in the root folder, you can install the required packages manually by running:
> ```bash
> pip install opencv-python mediapipe numpy pygame
> ```

---

## 📂 Project Structure

```text
Virtual-Game-Controller/
│
├── game/
│   ├── fruit.py
│   ├── bomb.py
│   ├── game_engine.py
│   ├── score.py
│   └── sound.py
│
├── gestures/
│   └── detector.py
│
├── utils/
│   ├── fps.py
│   └── image_loader.py
│
├── game_assets/
│   ├── background/
│   ├── fruits/
│   ├── bomb/
│   └── sounds/
│
├── countdown.py
├── effects.py
├── highscore.py
├── main.py
├── menu.py
├── particles.py
├── recognizer.py
├── splash.py
├── trail.py
├── ui.py
└── README.md
```

---

## 🚀 How to Run

1. **Connect a webcam** to your computer.
2. **Install dependencies** as shown in the [Installation](#-installation) section.
3. **Launch the game** by executing:
   ```bash
   python main.py
   ```
4. **Allow camera permissions** if prompted by your operating system.
5. **Use your index finger** in front of your camera to start slicing incoming fruits!

---

## 🎮 Controls

| Action | Control |
|---------|----------|
| Slice Fruit | Move Index Finger |
| Restart Game | R |
| Quit Game | Q |

---

## 🍎 Gameplay

- **Random Fruit Spawns:** Fruits appear randomly from the bottom of the screen with varying velocities and angles.
- **Gesture Slicing:** Slice fruits using your hand. The game tracks the path of your index finger to register slice paths.
- **Avoid Bombs:** Watch out for incoming bombs! Slicing them will trigger an explosion and cost lives.
- **Missing Fruits Costs Lives:** Letting fruits drop past the bottom screen boundary without slicing them reduces your lives.
- **Score increases with successful slices:** Slicing fruits increases your overall score. Track and set new records!
- **Game ends when lives reach zero:** Keep an eye on your remaining hearts.

---

## 🔮 Future Enhancements

- 📈 **Difficulty Levels:** Implement progressive speed levels, Arcade, or Zen modes.
- 💥 **Combo Scoring:** Reward players for slicing multiple fruits in a single motion.
- ⚡ **Power-Ups:** Add special items (e.g., freeze time, double score, shield).
- 👥 **Multiplayer Mode:** Enable cooperative local play with dual hand gesture tracking.
- 🏆 **Leaderboards:** Online local/global high scores panel to compete with other players.
- ⚙️ **Settings Menu:** In-game UI to calibrate audio levels, change window modes, or reset high scores.
- 🎯 **Gesture Calibration:** Allow players to customize gesture sensitivities.
- 🎆 **Better Particle Effects:** Dynamic physics-based fruit splatter effects on the background.
- 🍒 **New Fruit Types:** Add exotic fruit options with unique point multipliers or size.
- 📱 **Mobile Compatibility:** Integrate webcam feeds on portable devices.

---

## 🎓 Learning Outcomes

Mastered and implemented the following key concepts through this project:
- **Computer Vision:** Frame capturing, image alignment, and real-time color space manipulations.
- **Hand Gesture Recognition:** Extraction of coordinate joints and tracking finger trajectories.
- **MediaPipe:** Incorporating robust pre-trained deep learning landmarks on camera feeds.
- **OpenCV:** Drawing, overlay rendering, and raw frame pre-processing.
- **Real-time Image Processing:** Structuring low-latency pipelines to ensure visual and frame stability.
- **Object-Oriented Programming:** Modular class setups for game entities (fruits, bombs, managers).
- **Python Game Development:** Creating game loops, dealing with delta time, and integrating sound mixers.
- **Modular Software Design:** Organizing helper packages for clean code organization.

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
