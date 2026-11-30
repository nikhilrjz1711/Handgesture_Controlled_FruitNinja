const ASSETS = `${import.meta.env.BASE_URL}game_assets`;

export interface RGB {
  r: number;
  g: number;
  b: number;
}

/** Juice colour per fruit sprite, derived from the image pixels. */
const fruitColors = {
  fruit_01: { r: 64, g: 68, b: 71 },
  fruit_02: { r: 75, g: 66, b: 76 },
  fruit_03: { r: 55, g: 64, b: 75 },
  fruit_04: { r: 226, g: 137, b: 20 },
  fruit_05: { r: 210, g: 112, b: 51 },
  fruit_06: { r: 213, g: 134, b: 53 },
  fruit_07: { r: 204, g: 137, b: 36 },
  fruit_08: { r: 117, g: 118, b: 97 },
  fruit_09: { r: 195, g: 127, b: 67 },
  fruit_10: { r: 70, g: 99, b: 127 },
  fruit_11: { r: 182, g: 86, b: 65 },
  fruit_12: { r: 218, g: 99, b: 131 },
  fruit_13: { r: 153, g: 90, b: 117 },
  fruit_14: { r: 169, g: 88, b: 152 },
  fruit_15: { r: 167, g: 104, b: 136 },
  fruit_16: { r: 218, g: 162, b: 58 },
  fruit_17: { r: 112, g: 69, b: 159 },
  fruit_18: { r: 112, g: 75, b: 131 },
  fruit_19: { r: 166, g: 129, b: 36 },
  fruit_20: { r: 225, g: 152, b: 24 },
  fruit_21: { r: 85, g: 104, b: 151 },
  fruit_22: { r: 175, g: 36, b: 31 },
  fruit_23: { r: 153, g: 53, b: 54 },
  fruit_24: { r: 185, g: 48, b: 66 },
  fruit_25: { r: 187, g: 50, b: 62 },
  fruit_26: { r: 188, g: 106, b: 80 },
  fruit_27: { r: 207, g: 68, b: 56 },
  fruit_28: { r: 160, g: 47, b: 55 },
  fruit_29: { r: 209, g: 79, b: 44 },
  fruit_30: { r: 216, g: 112, b: 18 },
  fruit_31: { r: 198, g: 95, b: 112 },
  fruit_32: { r: 176, g: 72, b: 59 },
  fruit_33: { r: 126, g: 59, b: 78 },
  fruit_34: { r: 135, g: 92, b: 105 },
} satisfies Record<string, RGB>;

export type FruitType = keyof typeof fruitColors;

export const FRUIT_TYPES = Object.keys(fruitColors) as FruitType[];

export const CONFIG = {
  width: 1280,
  height: 720,
  gravity: 0.42, // px per 60 fps frame²
  spawnInterval: 1300, // ms
  bombChance: 0.22,
  fpsLimit: 60,
  lives: 3,

  /** Scale motion by elapsed time (normalised to 60 fps) instead of advancing once per frame. */
  timeBasedPhysics: true,
  /** Largest number of 60 fps frames one update may advance, so a stalled tab cannot teleport objects. */
  maxFrameStep: 4,

  spawn: {
    marginX: 150,
    offsetY: 100, // below the bottom edge
    velocityXRange: 8, // horizontal velocity is -4..4
  },
  fruit: {
    size: 90,
    hitRadius: 46,
    launchSpeedMin: 19,
    launchSpeedRange: 4,
  },
  bomb: {
    size: 85,
    hitRadius: 40,
    launchSpeedMin: 18,
    launchSpeedRange: 4,
  },
  /** An unsliced fruit this far below the bottom edge, and falling, counts as missed. */
  missOffsetY: 150,
  /** Falling objects this far below the bottom edge are discarded. */
  cleanupOffsetY: 180,

  multiplier: {
    max: 4,
    progressPerFruit: 10,
    progressPerCombo: 25,
    progressToLevelUp: 100,
  },
  combo: {
    windowMs: 350,
    minFruit: 3,
  },

  hands: {
    maxNumHands: 1,
    modelComplexity: 0, // 0 = lightweight model
    minDetectionConfidence: 0.55,
    minTrackingConfidence: 0.5,
  },
  camera: {
    width: 320,
    height: 240,
    minInferenceIntervalMs: 41, // about 24 inferences per second
  },
  mediapipePath: `${import.meta.env.BASE_URL}mediapipe`,

  bestScoreKey: "fruit_slicer_best",

  fruitImages: Object.fromEntries(
    FRUIT_TYPES.map((type) => [type, `${ASSETS}/fruits/${type}.png`]),
  ) as Record<FruitType, string>,
  bombImage: `${ASSETS}/bomb/bomb.png`,
  backgroundImage: `${ASSETS}/background/background_plain.png`,
  sounds: {
    slice: `${ASSETS}/sounds/slice.wav`,
    explosion: `${ASSETS}/sounds/explosion.wav`,
    bgmusic: `${ASSETS}/sounds/bgmusic.wav`,
  },
  volume: {
    music: 0.3,
    slice: 0.35,
    explosion: 0.75,
  },
  fruitColors,
};
