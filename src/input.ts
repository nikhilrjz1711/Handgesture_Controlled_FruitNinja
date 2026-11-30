import { CONFIG } from "./config";
import type { Point } from "./rules";

const INDEX_FINGER_TIP = 8;

export class InputManager {
  /** Blade position in playfield coordinates, or null when there is none. */
  pointer: Point | null = null;
  isDown = false;
  useCamera = false;

  private hands: MediaPipeHands | null = null;
  private camera: MediaPipeCamera | null = null;
  /** Bumped on every enable/disable, so an abandoned camera start can be detected. */
  private session = 0;

  constructor(
    private readonly stageEl: HTMLCanvasElement,
    private readonly videoEl: HTMLVideoElement,
  ) {}

  init(): void {
    // Mouse: hover to slice, no click needed
    this.stageEl.addEventListener("mouseenter", (e) => this.trackMouse(e));
    this.stageEl.addEventListener("mousemove", (e) => this.trackMouse(e));
    this.stageEl.addEventListener("mousedown", (e) => this.trackMouse(e));
    this.stageEl.addEventListener("mouseleave", () => this.handleMouseLeave());

    // Touch
    this.stageEl.addEventListener("touchstart", (e) => this.handleTouchStart(e), {
      passive: false,
    });
    window.addEventListener("touchmove", (e) => this.handleTouchMove(e), { passive: false });
    window.addEventListener("touchend", (e) => this.handleTouchEnd(e));
    window.addEventListener("touchcancel", (e) => this.handleTouchEnd(e));
  }

  private toGameCoordinates(clientX: number, clientY: number): Point {
    const rect = this.stageEl.getBoundingClientRect();
    return {
      x: ((clientX - rect.left) / rect.width) * CONFIG.width,
      y: ((clientY - rect.top) / rect.height) * CONFIG.height,
    };
  }

  private trackMouse(e: MouseEvent): void {
    if (this.useCamera) return;
    this.isDown = true;
    this.pointer = this.toGameCoordinates(e.clientX, e.clientY);
  }

  private handleMouseLeave(): void {
    if (this.useCamera) return;
    this.isDown = false;
    this.pointer = null;
  }

  private handleTouchStart(e: TouchEvent): void {
    const touch = e.touches[0];
    if (this.useCamera || !touch) return;
    e.preventDefault();
    this.isDown = true;
    this.pointer = this.toGameCoordinates(touch.clientX, touch.clientY);
  }

  private handleTouchMove(e: TouchEvent): void {
    const touch = e.touches[0];
    if (this.useCamera || !this.isDown || !touch) return;
    e.preventDefault();
    this.pointer = this.toGameCoordinates(touch.clientX, touch.clientY);
  }

  /** Lifts the blade once no finger that started on the stage is still down. */
  private handleTouchEnd(e: TouchEvent): void {
    if (this.useCamera) return;
    const held = Array.from(e.touches).find((t) => t.target === this.stageEl);
    this.isDown = held !== undefined;
    this.pointer = held ? this.toGameCoordinates(held.clientX, held.clientY) : null;
  }

  /**
   * Starts webcam hand tracking. Resolves true once tracking is active, or false
   * if disableCamera() was called while it was starting. Rejects if it fails.
   */
  async enableCamera(showToast: (message: string) => void): Promise<boolean> {
    if (this.useCamera) return true;

    const session = ++this.session;
    showToast("Requesting camera access...");
    try {
      const { Hands, Camera } = window;
      if (!Hands || !Camera) {
        throw new Error("MediaPipe libraries not loaded.");
      }

      showToast("Initializing Hand Tracking AI...");

      const hands = new Hands({
        locateFile: (file) => `${CONFIG.mediapipePath}/${file}`,
      });
      this.hands = hands;
      hands.setOptions(CONFIG.hands);
      hands.onResults((results) => this.handleResults(results));

      let lastProcessedTime = 0;
      const camera = new Camera(this.videoEl, {
        onFrame: async () => {
          if (this.useCamera && this.hands) {
            const now = performance.now();
            // Rate limit inference to keep the game loop smooth
            if (now - lastProcessedTime >= CONFIG.camera.minInferenceIntervalMs) {
              lastProcessedTime = now;
              await this.hands.send({ image: this.videoEl });
            }
          }
        },
        width: CONFIG.camera.width,
        height: CONFIG.camera.height,
      });
      this.camera = camera;

      await camera.start();
      if (session !== this.session) {
        void camera.stop();
        if (!this.camera) this.videoEl.srcObject = null;
        return false;
      }
      this.useCamera = true;
      this.videoEl.classList.add("live");
      showToast("Hand Tracking Active! Wave index finger to slice.");
      return true;
    } catch (err) {
      if (session !== this.session) return false;
      console.error("Camera setup failed:", err);
      const reason = err instanceof Error ? err.message : String(err);
      showToast(`Failed to enable tracking: ${reason}`);
      this.disableCamera();
      throw err;
    }
  }

  private handleResults(results: HandsResults): void {
    if (!this.useCamera) return;
    const tip = results.multiHandLandmarks?.[0]?.[INDEX_FINGER_TIP];
    if (tip) {
      // Mirror x so the blade moves the same way as the player's hand
      this.pointer = { x: (1 - tip.x) * CONFIG.width, y: tip.y * CONFIG.height };
      this.isDown = true;
    } else {
      this.pointer = null;
      this.isDown = false;
    }
  }

  disableCamera(): void {
    this.session++;
    this.useCamera = false;
    if (this.camera) {
      void this.camera.stop();
      this.camera = null;
    }
    if (this.hands) {
      void this.hands.close();
      this.hands = null;
    }
    this.videoEl.srcObject = null;
    this.videoEl.classList.remove("live");
    this.pointer = null;
    this.isDown = false;
  }
}
