import { CONFIG, type FruitType, type RGB } from "./config";
import { stepBody, type Body } from "./rules";

interface Particle extends Body {
  radius: number;
  alpha: number;
}

const PARTICLE_GRAVITY = 0.38;
const SPLATTER_FRAMES = 240; // 4 seconds at 60 fps
const SPLATTER_ALPHA = 0.55;
const SHAKE_FRAMES = 22;

class JuiceSplash {
  private particles: Particle[];

  constructor(
    x: number,
    y: number,
    private readonly color: RGB,
  ) {
    this.particles = Array.from({ length: 22 }, () => {
      const angle = Math.random() * Math.PI * 2;
      const speed = Math.random() * 12 + 4;
      return {
        x,
        y,
        vx: Math.cos(angle) * speed,
        vy: Math.sin(angle) * speed - 2.5,
        radius: Math.random() * 4.5 + 1.5,
        alpha: 1.0,
      };
    });
  }

  update(step: number): void {
    for (const p of this.particles) {
      Object.assign(p, stepBody(p, PARTICLE_GRAVITY, step));
      p.alpha -= 0.038 * step;
    }
    this.particles = this.particles.filter((p) => p.alpha > 0);
  }

  draw(ctx: CanvasRenderingContext2D): void {
    const { r, g, b } = this.color;
    for (const p of this.particles) {
      ctx.save();
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(${r}, ${g}, ${b}, ${p.alpha})`;
      // Juice glow
      ctx.shadowBlur = 4;
      ctx.shadowColor = `rgb(${r}, ${g}, ${b})`;
      ctx.fill();
      ctx.restore();
    }
  }

  alive(): boolean {
    return this.particles.length > 0;
  }
}

class Splatter {
  private readonly radius = Math.random() * 22 + 8;
  private alpha = SPLATTER_ALPHA;
  private life = SPLATTER_FRAMES;

  constructor(
    private readonly x: number,
    private readonly y: number,
    private readonly color: RGB,
  ) {}

  update(step: number): void {
    this.life -= step;
    if (this.life < 60) {
      this.alpha = (Math.max(this.life, 0) / 60) * SPLATTER_ALPHA;
    }
  }

  draw(ctx: CanvasRenderingContext2D): void {
    const { r, g, b } = this.color;
    ctx.save();
    ctx.beginPath();
    ctx.arc(this.x, this.y, this.radius, 0, Math.PI * 2);
    ctx.fillStyle = `rgba(${r}, ${g}, ${b}, ${this.alpha})`;
    ctx.fill();

    // Minor drops around the splatter
    ctx.fillStyle = `rgba(${r}, ${g}, ${b}, ${this.alpha * 0.7})`;
    for (let i = 0; i < 3; i++) {
      const offset = this.radius * (0.8 + Math.random() * 0.5);
      const angle = Math.random() * Math.PI * 2;
      ctx.beginPath();
      ctx.arc(
        this.x + Math.cos(angle) * offset,
        this.y + Math.sin(angle) * offset,
        this.radius * 0.25,
        0,
        Math.PI * 2,
      );
      ctx.fill();
    }
    ctx.restore();
  }

  alive(): boolean {
    return this.life > 0;
  }
}

export class EffectsManager {
  private splatters: Splatter[] = [];
  private splashes: JuiceSplash[] = [];
  private shakeTimer = 0;

  constructor(
    private readonly gameEl: HTMLElement,
    private readonly flashEl: HTMLElement,
  ) {}

  triggerShake(): void {
    this.shakeTimer = SHAKE_FRAMES;
    this.gameEl.classList.add("shake");
  }

  triggerFlash(): void {
    this.flashEl.classList.remove("go");
    void this.flashEl.offsetWidth; // Reflow to restart the CSS animation
    this.flashEl.classList.add("go");
  }

  addSplash(x: number, y: number, fruitType: FruitType): void {
    const color = CONFIG.fruitColors[fruitType];

    this.splashes.push(new JuiceSplash(x, y, color));

    // Static splatter left on the wood board
    if (Math.random() < 0.85) {
      this.splatters.push(new Splatter(x, y, color));
    }
  }

  update(step: number): void {
    if (this.shakeTimer > 0) {
      this.shakeTimer -= step;
      if (this.shakeTimer <= 0) {
        this.gameEl.classList.remove("shake");
      }
    }

    for (const s of this.splashes) s.update(step);
    for (const s of this.splatters) s.update(step);

    this.splashes = this.splashes.filter((s) => s.alive());
    this.splatters = this.splatters.filter((s) => s.alive());
  }

  drawBackgroundEffects(ctx: CanvasRenderingContext2D): void {
    for (const s of this.splatters) s.draw(ctx);
  }

  drawForegroundEffects(ctx: CanvasRenderingContext2D): void {
    for (const s of this.splashes) s.draw(ctx);
  }
}
