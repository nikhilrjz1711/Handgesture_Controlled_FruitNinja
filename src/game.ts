import { Blade } from "./blade";
import { CONFIG, FRUIT_TYPES } from "./config";
import { byId } from "./dom";
import { EffectsManager } from "./effects";
import { Bomb, Fruit } from "./fruits";
import { InputManager } from "./input";
import {
  NO_COMBO,
  awardCombo,
  extendCombo,
  frameStep,
  hitBomb,
  isBelowPlayfield,
  isComboExpired,
  isGameOver,
  isMissedFruit,
  missFruit,
  newRound,
  sliceFruit,
  type ComboState,
  type Point,
} from "./rules";
import { WoodBackground } from "./wood";

type GameStatus = "START" | "PLAYING" | "PAUSED" | "OVER";

interface FloatingText extends Point {
  title: string;
  points: string;
  life: number;
  vy: number;
  scale: number;
}

const TOAST_MS = 2500;
const PLAY_LABEL = "READY?";
const AGAIN_LABEL = "PLAY AGAIN";

function queryUI() {
  return {
    game: byId("game", HTMLDivElement),
    canvas: byId("stage", HTMLCanvasElement),
    video: byId("cam", HTMLVideoElement),
    flash: byId("flash", HTMLDivElement),
    score: byId("score", HTMLSpanElement),
    best: byId("best", HTMLSpanElement),
    lives: byId("lives", HTMLDivElement),
    multVal: byId("multVal", HTMLSpanElement),
    multFill: byId("multFill", HTMLDivElement),
    fps: byId("fps", HTMLDivElement),
    modeText: byId("modeText", HTMLSpanElement),
    startScreen: byId("startScreen", HTMLDivElement),
    overScreen: byId("overScreen", HTMLDivElement),
    pauseScreen: byId("pauseScreen", HTMLDivElement),
    finalScore: byId("finalScore", HTMLDivElement),
    finalBest: byId("finalBest", HTMLSpanElement),
    newRecord: byId("newRecord", HTMLDivElement),
    playBtn: byId("playBtn", HTMLButtonElement),
    camBtn: byId("camBtn", HTMLButtonElement),
    againBtn: byId("againBtn", HTMLButtonElement),
    menuBtn: byId("menuBtn", HTMLButtonElement),
    pauseBtn: byId("pauseBtn", HTMLButtonElement),
    pauseLabel: byId("pauseLabel", HTMLSpanElement),
    resumeBtn: byId("resumeBtn", HTMLButtonElement),
    soundBtn: byId("soundBtn", HTMLButtonElement),
  };
}

export class Game {
  private readonly ui = queryUI();
  private readonly ctx: CanvasRenderingContext2D;

  private readonly bg = new WoodBackground();
  private readonly input = new InputManager(this.ui.canvas, this.ui.video);
  private readonly effects = new EffectsManager(this.ui.game, this.ui.flash);
  private readonly blade = new Blade();
  private readonly bgMusic = new Audio(CONFIG.sounds.bgmusic);

  private fruits: Fruit[] = [];
  private bombs: Bomb[] = [];
  private floatingTexts: FloatingText[] = [];

  private status: GameStatus = "START";
  private round = newRound();
  private combo: ComboState = NO_COMBO;
  private best = Number(localStorage.getItem(CONFIG.bestScoreKey)) || 0;
  private soundMuted = false;

  private spawnTimer = 0;
  private lastTime = 0;
  private frameCount = 0;
  private fpsTimer = 0;

  constructor() {
    const ctx = this.ui.canvas.getContext("2d");
    if (!ctx) throw new Error("Canvas 2D is not supported");
    this.ctx = ctx;
  }

  init(): void {
    window.addEventListener("resize", () => this.resizeCanvas());
    this.resizeCanvas();

    this.input.init();

    this.bgMusic.loop = true;
    this.bgMusic.volume = CONFIG.volume.music;

    const { ui } = this;
    ui.playBtn.addEventListener("click", () => void this.startWithCamera());
    ui.againBtn.addEventListener("click", () => void this.startWithCamera());
    ui.menuBtn.addEventListener("click", () => this.goToMenu());
    ui.pauseBtn.addEventListener("click", () => this.togglePause());
    ui.resumeBtn.addEventListener("click", () => this.togglePause());
    ui.soundBtn.addEventListener("click", () => this.toggleSound());

    // Skip the camera and play with mouse or touch
    ui.camBtn.addEventListener("click", () => {
      this.setLoading(false);
      this.input.disableCamera();
      this.startGame();
    });

    ui.best.textContent = String(this.best);
    this.updateLivesHUD();

    requestAnimationFrame((t) => this.loop(t));
  }

  /** Letterboxes the 16:9 stage in the window. Sized with CSS so the shake animation can use `transform`. */
  private resizeCanvas(): void {
    const { canvas } = this.ui;
    const scale = Math.min(window.innerWidth / CONFIG.width, window.innerHeight / CONFIG.height);

    canvas.width = CONFIG.width;
    canvas.height = CONFIG.height;
    canvas.style.width = `${CONFIG.width * scale}px`;
    canvas.style.height = `${CONFIG.height * scale}px`;
    canvas.style.left = `${(window.innerWidth - CONFIG.width * scale) / 2}px`;
    canvas.style.top = `${(window.innerHeight - CONFIG.height * scale) / 2}px`;
  }

  private showToast(message: string): void {
    let toast = document.getElementById("fs-toast");
    if (!toast) {
      toast = document.createElement("div");
      toast.id = "fs-toast";
      toast.setAttribute("role", "status");
      document.body.appendChild(toast);
    }
    toast.textContent = message;
    toast.classList.add("show");

    const shown = toast;
    setTimeout(() => shown.classList.remove("show"), TOAST_MS);
  }

  private updateScoreHUD(): void {
    this.ui.score.textContent = String(this.round.score);
  }

  private updateMultiplierHUD(): void {
    this.ui.multVal.textContent = `×${this.round.multiplier}`;
    this.ui.multFill.style.width = `${this.round.multiplierProgress}%`;
  }

  private updateLivesHUD(): void {
    this.ui.lives.setAttribute("aria-label", `Lives: ${Math.max(this.round.lives, 0)}`);
    this.ui.lives.querySelectorAll<HTMLElement>(".classic-x").forEach((el, index) => {
      if (index < this.round.lives) {
        el.classList.remove("lost", "losing");
        return;
      }
      if (el.classList.contains("lost")) return;

      // Play the pop animation, then settle into the lost state
      el.classList.remove("losing");
      void el.offsetWidth; // reflow to restart the animation
      el.classList.add("losing");
      el.addEventListener(
        "animationend",
        () => {
          el.classList.remove("losing");
          el.classList.add("lost");
        },
        { once: true },
      );
      if (this.status === "PLAYING") {
        this.effects.triggerShake();
      }
    });
  }

  private setLoading(loading: boolean): void {
    const { playBtn, againBtn } = this.ui;
    playBtn.textContent = loading ? "LOADING AI..." : PLAY_LABEL;
    againBtn.textContent = loading ? "LOADING AI..." : AGAIN_LABEL;
    playBtn.disabled = loading;
    againBtn.disabled = loading;
  }

  private async startWithCamera(): Promise<void> {
    this.setLoading(true);
    try {
      const active = await this.input.enableCamera((msg) => this.showToast(msg));
      if (!active) return; // The player chose mouse mode while the camera was starting
    } catch {
      this.showToast("Hand tracking failed! Starting with mouse/touch.");
    }
    this.setLoading(false);
    this.startGame();
  }

  private startGame(): void {
    this.round = newRound();
    this.combo = NO_COMBO;
    this.fruits = [];
    this.bombs = [];
    this.floatingTexts = [];
    this.status = "PLAYING";

    this.updateScoreHUD();
    this.updateLivesHUD();
    this.updateMultiplierHUD();
    this.setPauseLabel("Pause");

    this.ui.modeText.textContent = this.input.useCamera
      ? "Hand Tracking Active — wave to slice"
      : "Mouse Mode — hover to slice";

    this.ui.startScreen.classList.add("hidden");
    this.ui.overScreen.classList.add("hidden");
    this.ui.pauseScreen.classList.add("hidden");
    this.ui.game.classList.add("playing");

    this.playMusic();
    this.lastTime = performance.now();
  }

  private setPauseLabel(label: "Pause" | "Resume"): void {
    this.ui.pauseLabel.textContent = label;
  }

  private togglePause(): void {
    if (this.status === "PLAYING") {
      this.status = "PAUSED";
      this.ui.pauseScreen.classList.remove("hidden");
      this.setPauseLabel("Resume");
      this.bgMusic.pause();
    } else if (this.status === "PAUSED") {
      this.status = "PLAYING";
      this.ui.pauseScreen.classList.add("hidden");
      this.setPauseLabel("Pause");
      this.playMusic();
    }
  }

  private toggleSound(): void {
    this.soundMuted = !this.soundMuted;
    this.ui.soundBtn.classList.toggle("muted", this.soundMuted);
    this.ui.soundBtn.setAttribute("aria-pressed", String(this.soundMuted));
    if (this.soundMuted) {
      this.bgMusic.pause();
    } else if (this.status === "PLAYING") {
      this.playMusic();
    }
  }

  private playMusic(): void {
    if (this.soundMuted) return;
    this.bgMusic.play().catch((err) => console.log("Audio play blocked by browser:", err));
  }

  private playSound(name: "slice" | "explosion"): void {
    if (this.soundMuted) return;
    const audio = new Audio(CONFIG.sounds[name]);
    audio.volume = CONFIG.volume[name];
    // Browsers may block playback; a silent effect is acceptable
    audio.play().catch(() => {});
  }

  private gameOver(): void {
    this.status = "OVER";
    this.ui.overScreen.classList.remove("hidden");
    this.ui.finalScore.textContent = String(this.round.score);
    this.ui.game.classList.remove("playing");

    const isRecord = this.round.score > this.best;
    if (isRecord) {
      this.best = this.round.score;
      localStorage.setItem(CONFIG.bestScoreKey, String(this.best));
      this.ui.best.textContent = String(this.best);
    }
    this.ui.newRecord.classList.toggle("show", isRecord);
    this.ui.finalBest.textContent = String(this.best);
    this.bgMusic.pause();
  }

  private goToMenu(): void {
    this.status = "START";
    this.ui.overScreen.classList.add("hidden");
    this.ui.startScreen.classList.remove("hidden");
    this.ui.game.classList.remove("playing");
    this.ui.newRecord.classList.remove("show");
    this.ui.modeText.textContent = "Choose how to play";
    this.bgMusic.pause();
  }

  private spawnObjects(): void {
    const type = FRUIT_TYPES[Math.floor(Math.random() * FRUIT_TYPES.length)];
    if (type) {
      this.fruits.push(new Fruit(type, CONFIG.width, CONFIG.height));
    }

    if (Math.random() < CONFIG.bombChance) {
      this.bombs.push(new Bomb(CONFIG.width, CONFIG.height));
    }
  }

  private update(deltaTime: number): void {
    if (this.status !== "PLAYING") return;

    const step = frameStep(deltaTime);
    const cutter = this.input.isDown ? this.input.pointer : null;

    this.blade.update(this.input.pointer);

    this.spawnTimer += deltaTime;
    if (this.spawnTimer >= CONFIG.spawnInterval) {
      this.spawnTimer = 0;
      this.spawnObjects();
    }

    for (const fruit of this.fruits) {
      fruit.update(step);
      if (cutter && fruit.collide(cutter.x, cutter.y)) {
        this.onFruitSliced(fruit, cutter);
      }
    }

    // Close the combo once its window has passed
    if (isComboExpired(this.combo, performance.now())) {
      this.finishCombo(this.combo);
      this.combo = NO_COMBO;
    }

    this.updateFloatingTexts(deltaTime);

    for (const bomb of this.bombs) {
      bomb.update(step);
      if (cutter && bomb.collide(cutter.x, cutter.y)) {
        this.onBombHit();
        return;
      }
    }

    // Unsliced fruit that fell off the bottom cost a life
    for (let i = this.fruits.length - 1; i >= 0; i--) {
      const fruit = this.fruits[i];
      if (!fruit || !isMissedFruit(fruit, CONFIG.height)) continue;

      this.round = missFruit(this.round);
      this.updateLivesHUD();
      this.updateMultiplierHUD();
      this.showToast("Missed a fruit!");

      if (isGameOver(this.round)) {
        this.gameOver();
        return;
      }
      this.fruits.splice(i, 1);
    }

    // Discard objects that can no longer be seen
    this.fruits = this.fruits.filter(
      (f) => !f.isSpent(CONFIG.height) && !isBelowPlayfield(f, CONFIG.height),
    );
    this.bombs = this.bombs.filter((b) => !isBelowPlayfield(b, CONFIG.height));

    this.effects.update(step);
  }

  private onFruitSliced(fruit: Fruit, at: Point): void {
    this.playSound("slice");
    this.effects.addSplash(at.x, at.y, fruit.type);

    const { state, leveledUp } = sliceFruit(this.round);
    this.round = state;
    this.updateScoreHUD();
    this.updateMultiplierHUD();
    if (leveledUp) {
      this.showToast(`Multiplier ×${this.round.multiplier}!`);
    }

    const { combo, ended } = extendCombo(this.combo, { x: at.x, y: at.y }, performance.now());
    this.combo = combo;
    if (ended) this.finishCombo(ended);
  }

  private onBombHit(): void {
    this.playSound("explosion");
    this.effects.triggerFlash();
    this.effects.triggerShake();
    this.round = hitBomb(this.round);
    this.updateLivesHUD();
    this.gameOver();
  }

  private finishCombo(combo: ComboState): void {
    const { state, award } = awardCombo(this.round, combo);
    if (!award) return;

    this.round = state;
    this.updateScoreHUD();
    this.updateMultiplierHUD();
    this.floatingTexts.push({
      x: award.center.x,
      y: award.center.y,
      title: `${award.count} FRUIT COMBO`,
      points: `+${award.bonus}`,
      life: 1.0,
      vy: -1.2,
      scale: 0.5,
    });
  }

  private updateFloatingTexts(deltaTime: number): void {
    const frames = deltaTime / 16;
    for (const text of this.floatingTexts) {
      text.y += text.vy * frames;
      text.life -= 0.018 * frames;
      if (text.scale < 1.0) {
        text.scale += 0.1 * frames;
      }
    }
    this.floatingTexts = this.floatingTexts.filter((text) => text.life > 0);
  }

  private drawFloatingTexts(): void {
    const { ctx } = this;
    ctx.save();
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";

    for (const text of this.floatingTexts) {
      ctx.save();
      ctx.globalAlpha = text.life;
      ctx.translate(text.x, text.y);
      ctx.scale(text.scale, text.scale);

      ctx.font = "bold 28px 'Titan One', sans-serif";
      ctx.strokeStyle = "#462203";
      ctx.lineWidth = 6;
      ctx.strokeText(text.title, 0, -15);

      const titleFill = ctx.createLinearGradient(0, -30, 0, 0);
      titleFill.addColorStop(0, "#ffe066");
      titleFill.addColorStop(0.5, "#ffb300");
      titleFill.addColorStop(1, "#ff6f00");
      ctx.fillStyle = titleFill;
      ctx.fillText(text.title, 0, -15);

      ctx.font = "bold 44px 'Titan One', sans-serif";
      ctx.strokeStyle = "#462203";
      ctx.lineWidth = 8;
      ctx.strokeText(text.points, 0, 20);

      const pointsFill = ctx.createLinearGradient(0, 0, 0, 40);
      pointsFill.addColorStop(0, "#ffffff");
      pointsFill.addColorStop(0.3, "#ffe066");
      pointsFill.addColorStop(1, "#ffb300");
      ctx.fillStyle = pointsFill;
      ctx.fillText(text.points, 0, 20);

      ctx.restore();
    }

    ctx.restore();
  }

  private draw(): void {
    const { ctx } = this;
    ctx.clearRect(0, 0, CONFIG.width, CONFIG.height);

    // Back to front: board, splatters, objects, juice, blade, combo text, cursor
    this.bg.draw(ctx, CONFIG.width, CONFIG.height);
    this.effects.drawBackgroundEffects(ctx);
    for (const fruit of this.fruits) fruit.draw(ctx);
    for (const bomb of this.bombs) bomb.draw(ctx);
    this.effects.drawForegroundEffects(ctx);
    this.blade.draw(ctx);
    this.drawFloatingTexts();
    this.drawHandCursor();
  }

  private drawHandCursor(): void {
    const p = this.input.pointer;
    if (!this.input.useCamera || !p) return;

    const { ctx } = this;
    ctx.save();
    ctx.shadowBlur = 10;
    ctx.shadowColor = "#ff00ff";

    ctx.beginPath();
    ctx.arc(p.x, p.y, 14, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(255, 0, 255, 0.35)";
    ctx.fill();

    ctx.beginPath();
    ctx.arc(p.x, p.y, 5, 0, Math.PI * 2);
    ctx.fillStyle = "#ffffff";
    ctx.fill();

    ctx.restore();
  }

  private loop(timestamp: number): void {
    const deltaTime = timestamp - this.lastTime;
    this.lastTime = timestamp;

    this.update(deltaTime);
    this.draw();

    this.frameCount++;
    this.fpsTimer += deltaTime;
    if (this.fpsTimer >= 1000) {
      this.ui.fps.textContent = String(this.frameCount);
      this.frameCount = 0;
      this.fpsTimer = 0;
    }

    requestAnimationFrame((t) => this.loop(t));
  }
}
