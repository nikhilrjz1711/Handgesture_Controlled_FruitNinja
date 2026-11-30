import type { Point } from "./rules";

interface TrailPoint extends Point {
  time: number;
}

const MAX_POINTS = 14;
const POINT_LIFETIME_MS = 140; // keeps the trail short and snappy

export class Blade {
  private points: TrailPoint[] = [];

  update(point: Point | null): void {
    const now = Date.now();
    if (point) {
      this.points.push({ x: point.x, y: point.y, time: now });
    }

    this.points = this.points.filter((p) => now - p.time < POINT_LIFETIME_MS);

    if (this.points.length > MAX_POINTS) {
      this.points.shift();
    }
  }

  draw(ctx: CanvasRenderingContext2D): void {
    if (this.points.length < 2) return;

    ctx.save();
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    // Steel-blue outline, then a bright white core
    this.stroke(ctx, 11, (ratio) => `rgba(110, 140, 180, ${ratio * 0.7})`);
    this.stroke(ctx, 5, (ratio) => `rgba(255, 255, 255, ${ratio * 0.95})`);

    ctx.restore();
  }

  /** Draws the trail as segments that widen and brighten towards the newest point. */
  private stroke(
    ctx: CanvasRenderingContext2D,
    width: number,
    color: (ratio: number) => string,
  ): void {
    let previous: TrailPoint | undefined;
    this.points.forEach((point, i) => {
      if (previous) {
        const ratio = i / this.points.length;
        ctx.beginPath();
        ctx.moveTo(previous.x, previous.y);
        ctx.lineTo(point.x, point.y);
        ctx.lineWidth = ratio * width;
        ctx.strokeStyle = color(ratio);
        ctx.stroke();
      }
      previous = point;
    });
  }
}
