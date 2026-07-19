class JuiceSplash {
    constructor(x, y, color) {
        this.x = x;
        this.y = y;
        this.color = color;
        this.particles = [];
        
        // Generate juice splash particles
        for (let i = 0; i < 22; i++) {
            let angle = Math.random() * Math.PI * 2;
            let speed = Math.random() * 12 + 4;
            this.particles.push({
                x: x,
                y: y,
                vx: Math.cos(angle) * speed,
                vy: Math.sin(angle) * speed - 2.5,
                radius: Math.random() * 4.5 + 1.5,
                alpha: 1.0,
                gravity: 0.38
            });
        }
    }
    
    update() {
        for (let p of this.particles) {
            p.x += p.vx;
            p.y += p.vy;
            p.vy += p.gravity;
            p.alpha -= 0.038;
        }
        this.particles = this.particles.filter(p => p.alpha > 0);
    }
    
    draw(ctx) {
        for (let p of this.particles) {
            ctx.save();
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(${this.color.r}, ${this.color.g}, ${this.color.b}, ${p.alpha})`;
            // Juice glow
            ctx.shadowBlur = 4;
            ctx.shadowColor = `rgb(${this.color.r}, ${this.color.g}, ${this.color.b})`;
            ctx.fill();
            ctx.restore();
        }
    }
    
    alive() {
        return this.particles.length > 0;
    }
}

class Splatter {
    constructor(x, y, color) {
        this.x = x;
        this.y = y;
        this.color = color;
        this.radius = Math.random() * 22 + 8;
        this.alpha = 0.55;
        this.life = 240; // Stays on board for 4 seconds
    }
    
    update() {
        this.life--;
        if (this.life < 60) {
            this.alpha = (this.life / 60) * 0.55;
        }
    }
    
    draw(ctx) {
        ctx.save();
        ctx.beginPath();
        ctx.arc(this.x, this.y, this.radius, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(${this.color.r}, ${this.color.g}, ${this.color.b}, ${this.alpha})`;
        ctx.fill();
        
        // Minor drops around the splatter
        ctx.fillStyle = `rgba(${this.color.r}, ${this.color.g}, ${this.color.b}, ${this.alpha * 0.7})`;
        for (let i = 0; i < 3; i++) {
            let offset = this.radius * (0.8 + Math.random() * 0.5);
            let angle = Math.random() * Math.PI * 2;
            ctx.beginPath();
            ctx.arc(
                this.x + Math.cos(angle) * offset,
                this.y + Math.sin(angle) * offset,
                this.radius * 0.25,
                0, Math.PI * 2
            );
            ctx.fill();
        }
        ctx.restore();
    }
    
    alive() {
        return this.life > 0;
    }
}

class EffectsManager {
    constructor() {
        this.splatters = [];
        this.splashes = [];
        this.shakeTimer = 0;
    }
    
    triggerShake() {
        this.shakeTimer = 22;
        let gameEl = document.getElementById("game");
        gameEl.classList.add("shake");
    }
    
    triggerFlash() {
        let flash = document.getElementById("flash");
        flash.classList.remove("go");
        void flash.offsetWidth; // Reflow to reset CSS animation
        flash.classList.add("go");
    }
    
    addSplash(x, y, fruitType) {
        let color = CONFIG.fruitColors[fruitType] || { r: 255, g: 255, b: 255 };
        
        this.splashes.push(new JuiceSplash(x, y, color));
        
        // Add static splatters on background wood board
        if (Math.random() < 0.85) {
            this.splatters.push(new Splatter(x, y, color));
        }
    }
    
    update() {
        if (this.shakeTimer > 0) {
            this.shakeTimer--;
            if (this.shakeTimer === 0) {
                document.getElementById("game").classList.remove("shake");
            }
        }
        
        for (let s of this.splashes) s.update();
        for (let s of this.splatters) s.update();
        
        this.splashes = this.splashes.filter(s => s.alive());
        this.splatters = this.splatters.filter(s => s.alive());
    }
    
    drawBackgroundEffects(ctx) {
        for (let s of this.splatters) {
            s.draw(ctx);
        }
    }
    
    drawForegroundEffects(ctx) {
        for (let s of this.splashes) {
            s.draw(ctx);
        }
    }
}
