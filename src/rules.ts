/** Pure game logic: no DOM, canvas, audio or clocks, so it can be unit tested. */
import { CONFIG } from "./config";

export interface Point {
  x: number;
  y: number;
}

export interface Body extends Point {
  vx: number;
  vy: number;
}

export interface RoundState {
  readonly score: number;
  readonly lives: number;
  readonly multiplier: number;
  readonly multiplierProgress: number;
}

export interface ComboState {
  readonly count: number;
  readonly lastSliceTime: number;
  readonly positions: readonly Point[];
}

export interface ComboAward {
  readonly count: number;
  readonly bonus: number;
  readonly center: Point;
}

export const NO_COMBO: ComboState = { count: 0, lastSliceTime: 0, positions: [] };

const FRAME_MS = 1000 / 60;

// ---- Collision and motion ----

export function circleHit(point: Point, center: Point, radius: number): boolean {
  return Math.hypot(point.x - center.x, point.y - center.y) < radius;
}

/** Number of 60 fps frames that an update covering `deltaMs` should advance. */
export function frameStep(deltaMs: number, timeBased: boolean = CONFIG.timeBasedPhysics): number {
  if (!timeBased) return 1;
  return Math.min(Math.max(deltaMs / FRAME_MS, 0), CONFIG.maxFrameStep);
}

/**
 * Advances a projectile by `step` frames. At step = 1 this is exactly
 * "position += velocity; velocity += gravity". The step·(step−1)/2 term keeps
 * the trajectory the same however the elapsed time is divided up.
 */
export function stepBody(body: Body, gravity: number, step: number): Body {
  return {
    x: body.x + body.vx * step,
    y: body.y + body.vy * step + (gravity * step * (step - 1)) / 2,
    vx: body.vx,
    vy: body.vy + gravity * step,
  };
}

export function isMissedFruit(
  fruit: { y: number; vy: number; sliced: boolean },
  height: number,
): boolean {
  return !fruit.sliced && fruit.vy > 0 && fruit.y > height + CONFIG.missOffsetY;
}

export function isBelowPlayfield(body: { y: number; vy: number }, height: number): boolean {
  return body.vy >= 0 && body.y >= height + CONFIG.cleanupOffsetY;
}

/** True once both halves of a sliced fruit are falling and fully below the bottom edge. */
export function areHalvesOffscreen(
  originY: number,
  halves: readonly { y: number; vy: number }[],
  size: number,
  height: number,
): boolean {
  // A margin of one fruit size covers the rotated sprite.
  return halves.every((half) => half.vy > 0 && originY + half.y > height + size);
}

// ---- Scoring ----

export function newRound(): RoundState {
  return { score: 0, lives: CONFIG.lives, multiplier: 1, multiplierProgress: 0 };
}

export function addMultiplierProgress(
  state: RoundState,
  amount: number,
): { state: RoundState; leveledUp: boolean } {
  const progress = state.multiplierProgress + amount;
  if (progress < CONFIG.multiplier.progressToLevelUp) {
    return { state: { ...state, multiplierProgress: progress }, leveledUp: false };
  }
  const leveledUp = state.multiplier < CONFIG.multiplier.max;
  return {
    state: {
      ...state,
      multiplier: leveledUp ? state.multiplier + 1 : state.multiplier,
      multiplierProgress: 0,
    },
    leveledUp,
  };
}

/** A sliced fruit scores the current multiplier, then fills the multiplier bar. */
export function sliceFruit(state: RoundState): { state: RoundState; leveledUp: boolean } {
  return addMultiplierProgress(
    { ...state, score: state.score + state.multiplier },
    CONFIG.multiplier.progressPerFruit,
  );
}

export function missFruit(state: RoundState): RoundState {
  return { ...state, lives: state.lives - 1, multiplier: 1, multiplierProgress: 0 };
}

export function hitBomb(state: RoundState): RoundState {
  return { ...state, lives: 0 };
}

export function isGameOver(state: RoundState): boolean {
  return state.lives <= 0;
}

// ---- Combos ----

/**
 * Records a slice. If it falls outside the combo window, the previous combo is
 * returned as `ended` and a new one starts with this slice.
 */
export function extendCombo(
  combo: ComboState,
  position: Point,
  now: number,
): { combo: ComboState; ended: ComboState | null } {
  const continues = now - combo.lastSliceTime < CONFIG.combo.windowMs;
  const base = continues ? combo : NO_COMBO;
  return {
    combo: {
      count: base.count + 1,
      lastSliceTime: now,
      positions: [...base.positions, position],
    },
    ended: continues ? null : combo,
  };
}

export function isComboExpired(combo: ComboState, now: number): boolean {
  return combo.count > 0 && now - combo.lastSliceTime >= CONFIG.combo.windowMs;
}

/** Applies the reward for a finished combo, if it was long enough to earn one. */
export function awardCombo(
  state: RoundState,
  combo: ComboState,
): { state: RoundState; award: ComboAward | null } {
  if (combo.count < CONFIG.combo.minFruit) return { state, award: null };

  const bonus = combo.count;
  const { state: next } = addMultiplierProgress(
    { ...state, score: state.score + bonus },
    CONFIG.multiplier.progressPerCombo,
  );
  const sum = combo.positions.reduce((acc, p) => ({ x: acc.x + p.x, y: acc.y + p.y }), {
    x: 0,
    y: 0,
  });
  const center = { x: sum.x / combo.positions.length, y: sum.y / combo.positions.length };
  return { state: next, award: { count: combo.count, bonus, center } };
}
