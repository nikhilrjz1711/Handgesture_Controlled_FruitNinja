import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { InputManager } from "../src/input";

/** Stand-ins for the DOM: the stage is displayed at the playfield's own size. */
const makeStage = () =>
  Object.assign(new EventTarget(), {
    getBoundingClientRect: () => ({ left: 0, top: 0, width: 1280, height: 720 }),
  });

describe("touch input", () => {
  let win: EventTarget;
  let stage: ReturnType<typeof makeStage>;
  let input: InputManager;

  const finger = (x: number, y: number, target: EventTarget = stage) => ({
    clientX: x,
    clientY: y,
    target,
  });

  const fire = (on: EventTarget, type: string, touches: ReturnType<typeof finger>[]) => {
    on.dispatchEvent(Object.assign(new Event(type, { cancelable: true }), { touches }));
  };

  beforeEach(() => {
    win = new EventTarget();
    vi.stubGlobal("window", win);
    stage = makeStage();
    input = new InputManager(
      stage as unknown as HTMLCanvasElement,
      {} as unknown as HTMLVideoElement,
    );
    input.init();
  });

  afterEach(() => vi.unstubAllGlobals());

  it("follows a finger while it is down", () => {
    fire(stage, "touchstart", [finger(100, 200)]);
    fire(win, "touchmove", [finger(300, 400)]);
    expect(input.isDown).toBe(true);
    expect(input.pointer).toEqual({ x: 300, y: 400 });
  });

  it.each(["touchend", "touchcancel"])("removes the blade on %s", (type) => {
    fire(stage, "touchstart", [finger(100, 200)]);
    fire(win, type, []);
    expect(input.isDown).toBe(false);
    expect(input.pointer).toBeNull();
  });

  it("ignores movement after the finger lifts, until the next touch", () => {
    fire(stage, "touchstart", [finger(100, 200)]);
    fire(win, "touchend", []);
    fire(win, "touchmove", [finger(300, 400)]);
    expect(input.pointer).toBeNull();

    fire(stage, "touchstart", [finger(500, 600)]);
    expect(input.pointer).toEqual({ x: 500, y: 600 });
  });

  it("moves to a finger that is still on the stage when another lifts", () => {
    fire(stage, "touchstart", [finger(100, 200)]);
    fire(win, "touchend", [finger(700, 300)]);
    expect(input.isDown).toBe(true);
    expect(input.pointer).toEqual({ x: 700, y: 300 });
  });

  it("removes the blade if the only finger left is on a button", () => {
    fire(stage, "touchstart", [finger(100, 200)]);
    fire(win, "touchend", [finger(900, 50, new EventTarget())]);
    expect(input.pointer).toBeNull();
  });
});
