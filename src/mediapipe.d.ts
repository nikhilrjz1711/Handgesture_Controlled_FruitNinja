/**
 * Types for the parts of the bundled MediaPipe UMD scripts that the game uses:
 * public/mediapipe/hands.js (0.4.1646424915) and camera_utils.js. Both are
 * loaded by <script> tags in index.html and attach themselves to `window`.
 */

interface HandLandmark {
  x: number;
  y: number;
  z: number;
}

interface HandsResults {
  multiHandLandmarks?: HandLandmark[][];
}

interface HandsOptions {
  maxNumHands: number;
  modelComplexity: number;
  minDetectionConfidence: number;
  minTrackingConfidence: number;
}

interface MediaPipeHands {
  setOptions(options: HandsOptions): void;
  onResults(listener: (results: HandsResults) => void): void;
  send(input: { image: HTMLVideoElement }): Promise<void>;
  close(): Promise<void>;
}

interface MediaPipeCamera {
  start(): Promise<void>;
  stop(): Promise<void>;
}

interface Window {
  Hands?: new (config: { locateFile: (file: string) => string }) => MediaPipeHands;
  Camera?: new (
    video: HTMLVideoElement,
    options: { onFrame: () => Promise<void>; width: number; height: number },
  ) => MediaPipeCamera;
}
