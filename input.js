class InputManager {
    constructor() {
        this.pointer = null; // { x, y }
        this.isDown = false;
        
        this.useCamera = false;
        this.videoEl = document.getElementById("cam");
        this.hands = null;
        this.camera = null;
        this.modelLoaded = false;
        
        this.canvasWidth = CONFIG.width;
        this.canvasHeight = CONFIG.height;
        this.stageEl = document.getElementById("stage");
        this.trackedHandLandmarks = null;
    }
    
    init(canvasWidth, canvasHeight) {
        this.canvasWidth = canvasWidth;
        this.canvasHeight = canvasHeight;
        
        // Mouse Listeners — hover-to-slice (no click required on desktop)
        this.stageEl.addEventListener("mouseenter", (e) => this.handleMouseEnter(e));
        this.stageEl.addEventListener("mousemove", (e) => this.handleMouseMove(e));
        this.stageEl.addEventListener("mouseleave", () => this.handleMouseLeave());
        // Keep legacy mousedown/up for fallback
        this.stageEl.addEventListener("mousedown", (e) => this.handleMouseDown(e));
        window.addEventListener("mouseup", () => this.handleMouseUp());
        
        // Touch Listeners
        this.stageEl.addEventListener("touchstart", (e) => this.handleTouchStart(e), { passive: false });
        window.addEventListener("touchmove", (e) => this.handleTouchMove(e), { passive: false });
        window.addEventListener("touchend", () => this.handleMouseUp());
    }
    
    getGameCoordinates(clientX, clientY) {
        const rect = this.stageEl.getBoundingClientRect();
        // Convert screen client coordinates to scale of 1280x720
        const x = ((clientX - rect.left) / rect.width) * this.canvasWidth;
        const y = ((clientY - rect.top) / rect.height) * this.canvasHeight;
        return { x, y };
    }
    
    handleMouseEnter(e) {
        if (this.useCamera) return;
        this.isDown = true;
        this.pointer = this.getGameCoordinates(e.clientX, e.clientY);
    }
    
    handleMouseLeave() {
        if (this.useCamera) return;
        this.isDown = false;
        this.pointer = null;
    }
    
    handleMouseDown(e) {
        if (this.useCamera) return;
        this.isDown = true;
        this.pointer = this.getGameCoordinates(e.clientX, e.clientY);
    }
    
    handleMouseMove(e) {
        if (this.useCamera) return;
        // Always track mouse position on canvas (no click needed)
        this.pointer = this.getGameCoordinates(e.clientX, e.clientY);
        this.isDown = true;
    }
    
    handleMouseUp() {
        // No-op in hover mode — mouse stays active while on canvas
    }
    
    handleTouchStart(e) {
        if (this.useCamera) return;
        e.preventDefault();
        this.isDown = true;
        let t = e.touches[0];
        this.pointer = this.getGameCoordinates(t.clientX, t.clientY);
    }
    
    handleTouchMove(e) {
        if (this.useCamera || !this.isDown) return;
        e.preventDefault();
        let t = e.touches[0];
        this.pointer = this.getGameCoordinates(t.clientX, t.clientY);
    }
    
    async enableCamera(showToast) {
        if (this.useCamera) return;
        
        showToast("Requesting camera access...");
        try {
            if (typeof window.Hands === "undefined" || typeof window.Camera === "undefined") {
                throw new Error("MediaPipe libraries not loaded. Please check your internet connection.");
            }
            
            showToast("Initializing Hand Tracking AI...");
            
            this.hands = new window.Hands({
                locateFile: (file) => `libs/mediapipe/${file}`
            });
            
            this.hands.setOptions({
                maxNumHands: 1,
                modelComplexity: 0, // 0 = Lightweight model (3x to 5x faster, prevents main-thread lockups)
                minDetectionConfidence: 0.55,
                minTrackingConfidence: 0.5
            });
            
            this.hands.onResults((results) => {
                this.modelLoaded = true;
                if (results.multiHandLandmarks && results.multiHandLandmarks.length > 0) {
                    this.trackedHandLandmarks = results.multiHandLandmarks[0];
                    let indexFinger = this.trackedHandLandmarks[8]; // INDEX_FINGER_TIP
                    
                    let fx = (1 - indexFinger.x) * this.canvasWidth;
                    let fy = indexFinger.y * this.canvasHeight;
                    
                    this.pointer = { x: fx, y: fy };
                    this.isDown = true;
                } else {
                    this.pointer = null;
                    this.isDown = false;
                    this.trackedHandLandmarks = null;
                }
            });
            
            let lastProcessedTime = 0;
            this.camera = new window.Camera(this.videoEl, {
                onFrame: async () => {
                    if (this.useCamera && this.hands) {
                        const now = performance.now();
                        // Rate limit to 24 FPS (every 41ms) to reduce CPU overhead and ensure game runs at 60 FPS
                        if (now - lastProcessedTime >= 41) {
                            lastProcessedTime = now;
                            await this.hands.send({ image: this.videoEl });
                        }
                    }
                },
                width: 320,  // Downscale camera frame resolution to 320x240 for 75% faster AI processing
                height: 240
            });
            
            await this.camera.start();
            this.useCamera = true;
            this.videoEl.classList.add("live");
            showToast("Hand Tracking Active! Wave index finger to slice.");
            
        } catch (err) {
            console.error("Camera setup failed:", err);
            showToast("Failed to enable tracking: " + err.message);
            this.disableCamera();
            throw err;
        }
    }
    
    disableCamera() {
        this.useCamera = false;
        this.modelLoaded = false;
        if (this.camera) {
            this.camera.stop();
            this.camera = null;
        }
        if (this.hands) {
            this.hands.close();
            this.hands = null;
        }
        if (this.videoEl) {
            this.videoEl.srcObject = null;
            this.videoEl.classList.remove("live");
        }
        this.pointer = null;
        this.isDown = false;
        this.trackedHandLandmarks = null;
    }
    
    updateTracking() {
        // Handled automatically by legacy onResults callback!
    }
}
