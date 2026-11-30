import { CONFIG, type FruitType } from "./config";
import { areHalvesOffscreen, circleHit, stepBody, type Body } from "./rules";

/** One half of a sliced fruit. Position is an offset from where the fruit was cut. */
interface Half extends Body {
  rot: number;
  rotSpeed: number;
}

function loadImage(src: string): HTMLImageElement {
  const image = new Image();
  image.src = src;
  return image;
}

/** Picks a launch position and velocity below the bottom edge. */
function launch(
  width: number,
  height: number,
  speed: { launchSpeedMin: number; launchSpeedRange: number },
): Body {
  const { marginX, offsetY, velocityXRange } = CONFIG.spawn;
  return {
    x: Math.random() * (width - marginX * 2) + marginX,
    y: height + offsetY,
    vx: Math.random() * velocityXRange - velocityXRange / 2,
    vy: -(Math.random() * speed.launchSpeedRange + speed.launchSpeedMin),
  };
}

export class Fruit {
  readonly size = CONFIG.fruit.size;
  private readonly image: HTMLImageElement;

  x: number;
  y: number;
  vx: number;
  vy: number;
  sliced = false;

  private rotation = Math.random() * Math.PI * 2;
  private readonly rotationSpeed = (Math.random() - 0.5) * 0.12;
  private sliceAngle = 0;

  private half1: Half = { x: 0, y: 0, vx: -3.5, vy: -4, rot: 0, rotSpeed: -0.05 };
  private half2: Half = { x: 0, y: 0, vx: 3.5, vy: -5, rot: 0, rotSpeed: 0.05 };

  constructor(
    readonly type: FruitType,
    width: number,
    height: number,
  ) {
    this.image = loadImage(CONFIG.fruitImages[type]);
    const start = launch(width, height, CONFIG.fruit);
    this.x = start.x;
    this.y = start.y;
    this.vx = start.vx;
    this.vy = start.vy;
  }

  update(step: number): void {
    if (!this.sliced) {
      Object.assign(this, stepBody(this, CONFIG.gravity, step));
      this.rotation += this.rotationSpeed * step;
      return;
    }
    for (const half of [this.half1, this.half2]) {
      Object.assign(half, stepBody(half, CONFIG.gravity, step));
      half.rot += half.rotSpeed * step;
    }
  }

  draw(ctx: CanvasRenderingContext2D): void {
    const s = this.size;
    if (!this.sliced) {
      ctx.save();
      ctx.translate(this.x + s / 2, this.y + s / 2);
      ctx.rotate(this.rotation);
      ctx.drawImage(this.image, -s / 2, -s / 2, s, s);
      ctx.restore();
      return;
    }
    // Left half is clipped to x < 0, right half to x >= 0
    this.drawHalf(ctx, this.half1, -s / 2 - 10);
    this.drawHalf(ctx, this.half2, 0);
  }

  private drawHalf(ctx: CanvasRenderingContext2D, half: Half, clipX: number): void {
    const s = this.size;
    ctx.save();
    ctx.translate(this.x + s / 2 + half.x, this.y + s / 2 + half.y);
    ctx.rotate(this.rotation + this.sliceAngle + half.rot);
    ctx.beginPath();
    ctx.rect(clipX, -s / 2 - 10, s / 2 + 10, s + 20);
    ctx.clip();
    ctx.drawImage(this.image, -s / 2, -s / 2, s, s);
    ctx.restore();
  }

  /** Slices the fruit if the point is inside its hit circle. */
  collide(px: number, py: number): boolean {
    if (this.sliced) return false;
    const center = { x: this.x + this.size / 2, y: this.y + this.size / 2 };
    if (!circleHit({ x: px, y: py }, center, CONFIG.fruit.hitRadius)) return false;
    this.sliced = true;
    this.sliceAngle = Math.random() * Math.PI * 2;
    return true;
  }

  /** True when a sliced fruit has nothing left to show. */
  isSpent(height: number): boolean {
    return (
      this.sliced && areHalvesOffscreen(this.y, [this.half1, this.half2], this.size, height)
    );
  }
}

export class Bomb {
  readonly size = CONFIG.bomb.size;
  private readonly image = loadImage(CONFIG.bombImage);

  x: number;
  y: number;
  vx: number;
  vy: number;
  private hit = false;

  private rotation = 0;
  private readonly rotationSpeed = (Math.random() > 0.5 ? 1 : -1) * 0.04;
  private sparkTime = 0;

  constructor(width: number, height: number) {
    const start = launch(width, height, CONFIG.bomb);
    this.x = start.x;
    this.y = start.y;
    this.vx = start.vx;
    this.vy = start.vy;
  }

  update(step: number): void {
    Object.assign(this, stepBody(this, CONFIG.gravity, step));
    this.rotation += this.rotationSpeed * step;
    this.sparkTime += step;
  }

  draw(ctx: CanvasRenderingContext2D): void {
    const s = this.size;
    ctx.save();
    ctx.translate(this.x + s / 2, this.y + s / 2);
    ctx.rotate(this.rotation);
    ctx.drawImage(this.image, -s / 2, -s / 2, s, s);
    ctx.restore();

    if (this.hit) return;

    // Fuse spark; the fuse sits near the top of the sprite and rotates with it
    const fuseDistance = 26;
    const fuseAngle = this.rotation - Math.PI / 3;
    const fuseX = this.x + s / 2 + Math.cos(fuseAngle) * fuseDistance;
    const fuseY = this.y + s / 2 + Math.sin(fuseAngle) * fuseDistance;

    ctx.save();
    ctx.shadowBlur = 15;
    ctx.shadowColor = "#ff5500";

    // Outer glow
    ctx.beginPath();
    ctx.arc(fuseX, fuseY, 6 + Math.sin(this.sparkTime * 0.7) * 2, 0, Math.PI * 2);
    ctx.fillStyle = "#ffa31a";
    ctx.fill();

    // Inner hot core
    ctx.beginPath();
    ctx.arc(fuseX, fuseY, 3, 0, Math.PI * 2);
    ctx.fillStyle = "#ffffff";
    ctx.fill();

    ctx.restore();
  }

  collide(px: number, py: number): boolean {
    if (this.hit) return false;
    const center = { x: this.x + this.size / 2, y: this.y + this.size / 2 };
    if (!circleHit({ x: px, y: py }, center, CONFIG.bomb.hitRadius)) return false;
    this.hit = true;
    return true;
  }
}
