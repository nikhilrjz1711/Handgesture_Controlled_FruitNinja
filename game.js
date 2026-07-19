class Game {
    constructor() {
        this.canvas = document.getElementById("stage");
        this.ctx = this.canvas.getContext("2d");
        
        this.width = CONFIG.width;
        this.height = CONFIG.height;
        
        this.bg = new WoodBackground();
        this.input = new InputManager();
        this.effects = new EffectsManager();
        this.blade = new Blade();
        
        this.fruits = [];
        this.bombs = [];
        
        this.score = 0;
        this.best = parseInt(localStorage.getItem("fruit_slicer_best") || "0");
        this.lives = CONFIG.lives;
        this.state = "START"; // START, PLAYING, PAUSED, OVER
        
        this.spawnTimer = 0;
        this.lastTime = 0;
        this.frameCount = 0;
        this.fpsTimer = 0;
        this.fps = 60;
        
        this.soundMuted = false;
        this.bgMusic = null;
        
        // Multiplier system
        this.multiplier = 1;
        this.multiplierProgress = 0;
        
        // Combo system state
        this.currentComboCount = 0;
        this.comboLastSliceTime = 0;
        this.comboFruitTypes = [];
        this.comboPositions = [];
        this.floatingTexts = [];
    }
    
    init() {
        // Handle window resizing responsively
        window.addEventListener("resize", () => this.resizeCanvas());
        this.resizeCanvas();
        
        this.input.init(this.width, this.height);
        
        // Setup sound and music loops
        this.bgMusic = new Audio(CONFIG.sounds.bgmusic);
        this.bgMusic.loop = true;
        this.bgMusic.volume = 0.3;
        
        document.getElementById("playBtn").addEventListener("click", () => this.startWithCamera());
        document.getElementById("againBtn").addEventListener("click", () => this.startWithCamera());
        document.getElementById("menuBtn").addEventListener("click", () => this.goToMenu());
        document.getElementById("pauseBtn").addEventListener("click", () => this.togglePause());
        document.getElementById("resumeBtn").addEventListener("click", () => this.togglePause());
        document.getElementById("soundBtn").addEventListener("click", () => this.toggleSound());
        
        // Camera bypass button — play with mouse/hover instead
        document.getElementById("camBtn").addEventListener("click", () => {
            this.input.disableCamera();
            document.getElementById("modeText").innerText = "Mouse Mode — hover to slice";
            this.startGame();
        });
        
        // HUD defaults
        document.getElementById("best").innerText = this.best;
        this.updateLivesHUD();
        
        // Start game loop
        requestAnimationFrame((t) => this.loop(t));
    }
    
    resizeCanvas() {
        let windowWidth = window.innerWidth;
        let windowHeight = window.innerHeight;
        
        // Scale stage to fill the screen but preserve aspect ratio of 16:9
        let scale = Math.min(windowWidth / this.width, windowHeight / this.height);
        
        this.canvas.width = this.width;
        this.canvas.height = this.height;
        
        this.canvas.style.transform = `scale(${scale})`;
        this.canvas.style.transformOrigin = "center center";
        this.canvas.style.position = "absolute";
        this.canvas.style.left = `${(windowWidth - this.width * scale) / 2}px`;
        this.canvas.style.top = `${(windowHeight - this.height * scale) / 2}px`;
        this.canvas.style.right = "auto";
        this.canvas.style.bottom = "auto";
        this.canvas.style.width = `${this.width}px`;
        this.canvas.style.height = `${this.height}px`;
    }
    
    showToast(message) {
        let toast = document.getElementById("fs-toast");
        if (!toast) {
            toast = document.createElement("div");
            toast.id = "fs-toast";
            document.body.appendChild(toast);
        }
        toast.innerText = message;
        toast.classList.add("show");
        
        // Auto fadeout after 2.5 seconds
        setTimeout(() => {
            toast.classList.remove("show");
        }, 2500);
    }
    
    updateLivesHUD() {
        let container = document.getElementById("lives");
        if (!container) return;
        let heartEls = container.querySelectorAll(".life-heart");
        heartEls.forEach((el, index) => {
            const isLost = index >= this.lives;
            if (isLost) {
                if (!el.classList.contains("lost")) {
                    // Trigger pop animation then lock to lost state
                    el.classList.remove("losing");
                    void el.offsetWidth; // reflow to restart animation
                    el.classList.add("losing");
                    el.addEventListener("animationend", () => {
                        el.classList.remove("losing");
                        el.classList.add("lost");
                    }, { once: true });
                    if (this.state === "PLAYING") {
                        this.effects.triggerShake();
                    }
                }
            } else {
                el.classList.remove("lost", "losing");
            }
        });
    }
    
    async startWithCamera() {
        let playBtn = document.getElementById("playBtn");
        let againBtn = document.getElementById("againBtn");
        let originalPlayText = playBtn.innerText;
        let originalAgainText = againBtn.innerText;
        
        playBtn.innerText = "LOADING AI...";
        playBtn.disabled = true;
        againBtn.innerText = "LOADING AI...";
        againBtn.disabled = true;
        
        try {
            await this.input.enableCamera((msg) => this.showToast(msg));
            playBtn.innerText = originalPlayText;
            playBtn.disabled = false;
            againBtn.innerText = originalAgainText;
            againBtn.disabled = false;
            this.startGame();
        } catch (e) {
            console.error(e);
            this.showToast("Hand tracking failed! Starting with mouse/touch.");
            playBtn.innerText = originalPlayText;
            playBtn.disabled = false;
            againBtn.innerText = originalAgainText;
            againBtn.disabled = false;
            this.startGame();
        }
    }
    
    startGame() {
        this.score = 0;
        this.lives = CONFIG.lives;
        this.multiplier = 1;
        this.multiplierProgress = 0;
        this.fruits = [];
        this.bombs = [];
        this.state = "PLAYING";
        
        document.getElementById("score").innerText = "0";
        this.updateLivesHUD();
        this.updateMultiplierHUD();
        
        // Update mode badge
        const modeTextEl = document.getElementById("modeText");
        if (modeTextEl) {
            modeTextEl.innerText = this.input.useCamera
                ? "Hand Tracking Active — wave to slice"
                : "Mouse Mode — hover to slice";
        }
        
        document.getElementById("startScreen").classList.add("hidden");
        document.getElementById("overScreen").classList.add("hidden");
        document.getElementById("pauseScreen").classList.add("hidden");
        document.getElementById("game").classList.add("playing");
        
        if (!this.soundMuted) {
            this.bgMusic.play().catch(e => console.log("Audio play blocked by browser:", e));
        }
        this.lastTime = performance.now();
    }
    
    togglePause() {
        if (this.state === "PLAYING") {
            this.state = "PAUSED";
            document.getElementById("pauseScreen").classList.remove("hidden");
            document.getElementById("pauseBtn").innerHTML = '<span class="pause-glyph"><i></i><i></i></span><span class="pl">Resume</span>';
            this.bgMusic.pause();
        } else if (this.state === "PAUSED") {
            this.state = "PLAYING";
            document.getElementById("pauseScreen").classList.add("hidden");
            document.getElementById("pauseBtn").innerHTML = '<span class="pause-glyph"><i></i><i></i></span><span class="pl">Pause</span>';
            if (!this.soundMuted) this.bgMusic.play().catch(e => {});
        }
    }
    
    toggleSound() {
        this.soundMuted = !this.soundMuted;
        let btn = document.getElementById("soundBtn");
        if (this.soundMuted) {
            btn.classList.add("muted");
            this.bgMusic.pause();
        } else {
            btn.classList.remove("muted");
            if (this.state === "PLAYING") {
                this.bgMusic.play().catch(e => {});
            }
        }
    }
    
    playSound(soundName) {
        if (this.soundMuted) return;
        let audio = new Audio(CONFIG.sounds[soundName]);
        audio.volume = soundName === "explosion" ? 0.75 : 0.35;
        audio.play().catch(e => {});
    }
    
    gameOver() {
        this.state = "OVER";
        document.getElementById("overScreen").classList.remove("hidden");
        document.getElementById("finalScore").innerText = this.score;
        document.getElementById("game").classList.remove("playing");
        
        const newRecordEl = document.getElementById("newRecord");
        if (this.score > this.best) {
            this.best = this.score;
            localStorage.setItem("fruit_slicer_best", this.best);
            document.getElementById("best").innerText = this.best;
            if (newRecordEl) newRecordEl.classList.add("show");
        } else {
            if (newRecordEl) newRecordEl.classList.remove("show");
        }
        document.getElementById("finalBest").innerText = this.best;
        this.bgMusic.pause();
    }
    
    goToMenu() {
        this.state = "START";
        document.getElementById("overScreen").classList.add("hidden");
        document.getElementById("startScreen").classList.remove("hidden");
        document.getElementById("game").classList.remove("playing");
        this.bgMusic.pause();
        // Reset the newRecord badge
        const newRecordEl = document.getElementById("newRecord");
        if (newRecordEl) newRecordEl.classList.remove("show");
    }
    
    spawnObjects() {
        let types = Object.keys(CONFIG.fruitImages);
        let type = types[Math.floor(Math.random() * types.length)];
        this.fruits.push(new Fruit(type, this.width, this.height));
        
        if (Math.random() < CONFIG.bombChance) {
            this.bombs.push(new Bomb(this.width, this.height));
        }
    }
    
    updateMultiplierHUD() {
        document.getElementById("multVal").innerText = `×${this.multiplier}`;
        document.getElementById("multFill").style.width = `${this.multiplierProgress}%`;
    }
    
    update(deltaTime) {
        if (this.state !== "PLAYING") return;
        
        this.input.updateTracking();
        
        this.blade.update(this.input.pointer);
        
        this.spawnTimer += deltaTime;
        if (this.spawnTimer >= CONFIG.spawnInterval) {
            this.spawnTimer = 0;
            this.spawnObjects();
        }
        
        // Update & Slice Fruits
        for (let fruit of this.fruits) {
            fruit.update();
            
            if (this.input.pointer && this.input.isDown) {
                if (fruit.collide(this.input.pointer.x, this.input.pointer.y)) {
                    this.playSound("slice");
                    this.effects.addSplash(this.input.pointer.x, this.input.pointer.y, fruit.type);
                    
                    this.score += this.multiplier;
                    document.getElementById("score").innerText = this.score;
                    
                    // Increment multiplier progress
                    this.multiplierProgress += 10;
                    if (this.multiplierProgress >= 100) {
                        this.multiplierProgress = 0;
                        if (this.multiplier < 4) {
                            this.multiplier++;
                            this.showToast(`Multiplier ×${this.multiplier}!`);
                        }
                    }
                    this.updateMultiplierHUD();
                    
                    // COMBO TRACKING
                    const now = performance.now();
                    if (now - this.comboLastSliceTime < 350) {
                        this.currentComboCount++;
                    } else {
                        this.finalizeCombo();
                        this.currentComboCount = 1;
                        this.comboPositions = [];
                        this.comboFruitTypes = [];
                    }
                    this.comboLastSliceTime = now;
                    this.comboPositions.push({ x: this.input.pointer.x, y: this.input.pointer.y });
                    this.comboFruitTypes.push(fruit.type);
                }
            }
        }
        
        // Check if combo window has closed
        const now = performance.now();
        if (this.currentComboCount > 0 && now - this.comboLastSliceTime >= 350) {
            this.finalizeCombo();
        }
        
        // Update floating combo texts
        for (let i = this.floatingTexts.length - 1; i >= 0; i--) {
            let ft = this.floatingTexts[i];
            ft.y += ft.vy * (deltaTime / 16);
            ft.life -= 0.018 * (deltaTime / 16);
            if (ft.scale < 1.0) {
                ft.scale += 0.1 * (deltaTime / 16);
            }
            if (ft.life <= 0) {
                this.floatingTexts.splice(i, 1);
            }
        }
        
        // Update & Collision check Bombs
        for (let bomb of this.bombs) {
            bomb.update();
            
            if (this.input.pointer && this.input.isDown) {
                if (bomb.collide(this.input.pointer.x, this.input.pointer.y)) {
                    this.playSound("explosion");
                    this.effects.triggerFlash();
                    this.effects.triggerShake();
                    this.lives = 0;
                    this.updateLivesHUD();
                    this.gameOver();
                    return;
                }
            }
        }
        
        // Check for missed fruits (fallen off bottom)
        for (let i = this.fruits.length - 1; i >= 0; i--) {
            let fruit = this.fruits[i];
            if (!fruit.sliced && fruit.y > this.height + 150 && fruit.vy > 0) {
                this.lives--;
                this.updateLivesHUD();
                this.showToast("Missed a fruit!");
                
                // Reset combo multiplier
                this.multiplier = 1;
                this.multiplierProgress = 0;
                this.updateMultiplierHUD();
                
                if (this.lives <= 0) {
                    this.gameOver();
                    return;
                }
                this.fruits.splice(i, 1);
            }
        }
        
        // Clean up out of bounds objects
        this.fruits = this.fruits.filter(f => f.y < this.height + 180 || f.vy < 0);
        this.bombs = this.bombs.filter(b => b.y < this.height + 180 || b.vy < 0);
        
        this.effects.update();
    }
    
    finalizeCombo() {
        if (this.currentComboCount >= 3) {
            let comboScore = this.currentComboCount;
            this.score += comboScore;
            document.getElementById("score").innerText = this.score;
            
            let avgX = 0;
            let avgY = 0;
            for (let pos of this.comboPositions) {
                avgX += pos.x;
                avgY += pos.y;
            }
            avgX /= this.comboPositions.length;
            avgY /= this.comboPositions.length;
            
            this.spawnFloatingText(avgX, avgY, `${this.currentComboCount} FRUIT COMBO`, `+${comboScore}`);
            
            this.multiplierProgress = Math.min(100, this.multiplierProgress + 25);
            if (this.multiplierProgress >= 100) {
                this.multiplierProgress = 0;
                if (this.multiplier < 4) {
                    this.multiplier++;
                }
            }
            this.updateMultiplierHUD();
        }
        this.currentComboCount = 0;
        this.comboPositions = [];
        this.comboFruitTypes = [];
    }
    
    spawnFloatingText(x, y, text1, text2) {
        this.floatingTexts.push({
            x: x,
            y: y,
            text1: text1,
            text2: text2,
            life: 1.0,
            vy: -1.2,
            scale: 0.5
        });
    }
    
    drawFloatingTexts() {
        this.ctx.save();
        this.ctx.textAlign = "center";
        this.ctx.textBaseline = "middle";
        
        for (let ft of this.floatingTexts) {
            this.ctx.save();
            this.ctx.globalAlpha = ft.life;
            this.ctx.translate(ft.x, ft.y);
            this.ctx.scale(ft.scale, ft.scale);
            
            this.ctx.font = "bold 28px 'Titan One', sans-serif";
            this.ctx.strokeStyle = "#462203";
            this.ctx.lineWidth = 6;
            this.ctx.strokeText(ft.text1, 0, -15);
            
            let grad1 = this.ctx.createLinearGradient(0, -30, 0, 0);
            grad1.addColorStop(0, "#ffe066");
            grad1.addColorStop(0.5, "#ffb300");
            grad1.addColorStop(1, "#ff6f00");
            this.ctx.fillStyle = grad1;
            this.ctx.fillText(ft.text1, 0, -15);
            
            this.ctx.font = "bold 44px 'Titan One', sans-serif";
            this.ctx.strokeStyle = "#462203";
            this.ctx.lineWidth = 8;
            this.ctx.strokeText(ft.text2, 0, 20);
            
            let grad2 = this.ctx.createLinearGradient(0, 0, 0, 40);
            grad2.addColorStop(0, "#ffffff");
            grad2.addColorStop(0.3, "#ffe066");
            grad2.addColorStop(1, "#ffb300");
            this.ctx.fillStyle = grad2;
            this.ctx.fillText(ft.text2, 0, 20);
            
            this.ctx.restore();
        }
        
        this.ctx.restore();
    }
    
    draw() {
        this.ctx.clearRect(0, 0, this.width, this.height);
        
        // 1. Draw plain wood background
        this.bg.draw(this.ctx, this.width, this.height);
        
        // 2. Draw static splatters
        this.effects.drawBackgroundEffects(this.ctx);
        
        // 3. Draw game entities
        for (let fruit of this.fruits) fruit.draw(this.ctx);
        for (let bomb of this.bombs) bomb.draw(this.ctx);
        
        // 4. Draw juice splashes
        this.effects.drawForegroundEffects(this.ctx);
        
        // 5. Draw glowing blade trail
        this.blade.draw(this.ctx);
        
        // 5.5 Draw floating combo texts
        this.drawFloatingTexts();
        
        // 6. Draw hand cursor if tracking is active
        if (this.input.useCamera && this.input.pointer) {
            let p = this.input.pointer;
            
            this.ctx.save();
            this.ctx.shadowBlur = 10;
            this.ctx.shadowColor = "#ff00ff";
            
            this.ctx.beginPath();
            this.ctx.arc(p.x, p.y, 14, 0, Math.PI * 2);
            this.ctx.fillStyle = "rgba(255, 0, 255, 0.35)";
            this.ctx.fill();
            
            this.ctx.beginPath();
            this.ctx.arc(p.x, p.y, 5, 0, Math.PI * 2);
            this.ctx.fillStyle = "#ffffff";
            this.ctx.fill();
            
            this.ctx.restore();
        }
    }
    
    loop(timestamp) {
        let deltaTime = timestamp - this.lastTime;
        this.lastTime = timestamp;
        
        this.update(deltaTime);
        this.draw();
        
        // Calculate FPS
        this.frameCount++;
        this.fpsTimer += deltaTime;
        if (this.fpsTimer >= 1000) {
            this.fps = this.frameCount;
            document.getElementById("fps").innerText = this.fps;
            this.frameCount = 0;
            this.fpsTimer = 0;
        }
        
        requestAnimationFrame((t) => this.loop(t));
    }
}

// Instantiate and start
const gameInstance = new Game();
window.addEventListener("load", () => {
    gameInstance.init();
});
