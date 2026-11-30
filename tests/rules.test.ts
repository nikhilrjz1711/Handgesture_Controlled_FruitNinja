import { describe, expect, it } from "vitest";
import { CONFIG } from "../src/config";
import {
  NO_COMBO,
  areHalvesOffscreen,
  awardCombo,
  circleHit,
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
  stepBody,
  type Body,
  type ComboState,
  type RoundState,
} from "../src/rules";

const round = (overrides: Partial<RoundState> = {}): RoundState => ({
  ...newRound(),
  ...overrides,
});

const sliceTimes = (state: RoundState, times: number): RoundState => {
  for (let i = 0; i < times; i++) state = sliceFruit(state).state;
  return state;
};

/** Builds a combo from slice timestamps that all fall inside the window. */
const comboOf = (...times: number[]): ComboState =>
  times.reduce<ComboState>(
    (combo, t, i) => extendCombo(combo, { x: i * 100, y: i * 10 }, t).combo,
    NO_COMBO,
  );

describe("scoring and multiplier", () => {
  it("starts a round with 3 lives at ×1", () => {
    expect(newRound()).toEqual({ score: 0, lives: 3, multiplier: 1, multiplierProgress: 0 });
  });

  it("scores the current multiplier and adds 10 progress per fruit", () => {
    const { state } = sliceFruit(round({ score: 5, multiplier: 3 }));
    expect(state.score).toBe(8);
    expect(state.multiplierProgress).toBe(10);
  });

  it("levels up on the tenth fruit, scoring it at the old multiplier", () => {
    const nine = sliceTimes(newRound(), 9);
    expect(nine).toMatchObject({ score: 9, multiplier: 1, multiplierProgress: 90 });

    const { state, leveledUp } = sliceFruit(nine);
    expect(leveledUp).toBe(true);
    expect(state).toMatchObject({ score: 10, multiplier: 2, multiplierProgress: 0 });
  });

  it("caps the multiplier at ×4 while the bar keeps cycling", () => {
    const maxed = sliceTimes(newRound(), 30);
    expect(maxed.multiplier).toBe(4);

    const { state, leveledUp } = sliceFruit({ ...maxed, multiplierProgress: 90 });
    expect(leveledUp).toBe(false);
    expect(state).toMatchObject({ multiplier: 4, multiplierProgress: 0 });
  });

  it("does not mutate the state it is given", () => {
    const state = Object.freeze(newRound());
    sliceFruit(state);
    missFruit(state);
    hitBomb(state);
    expect(state).toEqual(newRound());
  });
});

describe("combos", () => {
  it("counts slices that are each within 350 ms of the previous one", () => {
    // 900 ms from first to last, but never 350 ms between neighbours
    expect(comboOf(1000, 1300, 1600, 1900).count).toBe(4);
  });

  it("starts a new combo after a 350 ms gap and returns the old one", () => {
    const first = comboOf(1000, 1100, 1200);
    const { combo, ended } = extendCombo(first, { x: 0, y: 0 }, 1550);
    expect(ended).toBe(first);
    expect(combo.count).toBe(1);
    expect(combo.positions).toHaveLength(1);
  });

  it("expires exactly 350 ms after the last slice", () => {
    const combo = comboOf(1000);
    expect(isComboExpired(combo, 1349)).toBe(false);
    expect(isComboExpired(combo, 1350)).toBe(true);
    expect(isComboExpired(NO_COMBO, 5000)).toBe(false);
  });

  it("awards nothing for fewer than 3 fruit", () => {
    const state = round({ score: 7 });
    expect(awardCombo(state, comboOf(1000, 1100))).toEqual({ state, award: null });
  });

  it("awards 1 point per fruit and 25 multiplier progress", () => {
    const { state, award } = awardCombo(
      round({ score: 7, multiplier: 3 }),
      comboOf(1000, 1100, 1200),
    );
    // The bonus is not multiplied
    expect(state).toMatchObject({ score: 10, multiplier: 3, multiplierProgress: 25 });
    expect(award).toEqual({ count: 3, bonus: 3, center: { x: 100, y: 10 } });
  });

  it("can level up the multiplier, discarding overflow progress", () => {
    const { state } = awardCombo(round({ multiplierProgress: 90 }), comboOf(1000, 1100, 1200));
    expect(state).toMatchObject({ multiplier: 2, multiplierProgress: 0 });
  });
});

describe("missed fruit", () => {
  const height = CONFIG.height;
  const falling = { y: height + 151, vy: 5, sliced: false };

  it("counts only unsliced fruit falling past 150 px below the edge", () => {
    expect(isMissedFruit(falling, height)).toBe(true);
    expect(isMissedFruit({ ...falling, y: height + 150 }, height)).toBe(false);
    expect(isMissedFruit({ ...falling, vy: -5 }, height)).toBe(false);
    expect(isMissedFruit({ ...falling, sliced: true }, height)).toBe(false);
  });

  it("does not count a fruit that has just spawned", () => {
    const spawned = { y: height + CONFIG.spawn.offsetY, vy: -20, sliced: false };
    expect(isMissedFruit(spawned, height)).toBe(false);
  });

  it("costs one life and resets the multiplier", () => {
    const state = missFruit(round({ score: 20, multiplier: 3, multiplierProgress: 60 }));
    expect(state).toEqual({ score: 20, lives: 2, multiplier: 1, multiplierProgress: 0 });
    expect(isGameOver(state)).toBe(false);
  });

  it("ends the game on the third miss", () => {
    const twice = missFruit(missFruit(newRound()));
    expect(isGameOver(twice)).toBe(false);
    expect(isGameOver(missFruit(twice))).toBe(true);
  });
});

describe("bombs", () => {
  it("ends the game immediately and keeps the score", () => {
    const state = hitBomb(round({ score: 42 }));
    expect(state).toMatchObject({ lives: 0, score: 42 });
    expect(isGameOver(state)).toBe(true);
  });
});

describe("circle hit test", () => {
  const center = { x: 100, y: 100 };

  it("hits inside the radius, including diagonally", () => {
    expect(circleHit(center, center, 46)).toBe(true);
    expect(circleHit({ x: 145.9, y: 100 }, center, 46)).toBe(true);
    expect(circleHit({ x: 132, y: 132 }, center, 46)).toBe(true);
  });

  it("misses on or outside the radius", () => {
    expect(circleHit({ x: 146, y: 100 }, center, 46)).toBe(false);
    expect(circleHit({ x: 133, y: 133 }, center, 46)).toBe(false);
  });

  it("uses radius 46 for fruit and 40 for bombs", () => {
    const point = { x: 143, y: 100 };
    expect(circleHit(point, center, CONFIG.fruit.hitRadius)).toBe(true);
    expect(circleHit(point, center, CONFIG.bomb.hitRadius)).toBe(false);
  });
});

describe("motion", () => {
  const start: Body = { x: 640, y: 820, vx: 2, vy: -21 };

  const simulate = (step: number, frames: number): Body => {
    let body = start;
    for (let i = 0; i < Math.round(frames / step); i++) {
      body = stepBody(body, CONFIG.gravity, step);
    }
    return body;
  };

  it("matches the original per-frame update at 60 fps", () => {
    expect(stepBody(start, 0.42, 1)).toEqual({ x: 642, y: 799, vx: 2, vy: -20.58 });
  });

  it.each([2, 0.5, 60 / 144])("follows the same path with a step of %f frames", (step) => {
    const expected = simulate(1, 60);
    const actual = simulate(step, 60);
    expect(actual.x).toBeCloseTo(expected.x, 6);
    expect(actual.y).toBeCloseTo(expected.y, 6);
    expect(actual.vy).toBeCloseTo(expected.vy, 6);
  });

  it("converts elapsed time to 60 fps frames, clamped", () => {
    expect(frameStep(1000 / 60, true)).toBeCloseTo(1);
    expect(frameStep(1000 / 144, true)).toBeCloseTo(60 / 144);
    expect(frameStep(5000, true)).toBe(CONFIG.maxFrameStep);
    expect(frameStep(-3, true)).toBe(0);
  });

  it("advances one frame per update when time-based physics is off", () => {
    expect(frameStep(1000 / 144, false)).toBe(1);
    expect(frameStep(5000, false)).toBe(1);
  });
});

describe("off-screen cleanup", () => {
  const height = CONFIG.height;

  it("discards falling objects 180 px below the edge", () => {
    expect(isBelowPlayfield({ y: height + 180, vy: 1 }, height)).toBe(true);
    expect(isBelowPlayfield({ y: height + 179, vy: 1 }, height)).toBe(false);
    expect(isBelowPlayfield({ y: height + 500, vy: -1 }, height)).toBe(false);
  });

  it("discards a sliced fruit only once both halves have fallen off", () => {
    const gone = { y: 600, vy: 10 };
    expect(areHalvesOffscreen(300, [gone, gone], 90, height)).toBe(true);
    expect(areHalvesOffscreen(300, [gone, { y: 100, vy: 10 }], 90, height)).toBe(false);
    expect(areHalvesOffscreen(300, [gone, { y: 600, vy: -1 }], 90, height)).toBe(false);
  });
});
