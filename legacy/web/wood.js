class WoodBackground {
    constructor() {
        this.image = new Image();
        this.image.src = "game_assets/background/background_plain.png";
        this.loaded = false;
        this.image.onload = () => {
            this.loaded = true;
        };
    }
    
    draw(ctx, width, height) {
        if (this.loaded) {
            ctx.drawImage(this.image, 0, 0, width, height);
        } else {
            // High-quality fallback gradient
            let grad = ctx.createRadialGradient(width/2, height/2, 50, width/2, height/2, Math.max(width, height));
            grad.addColorStop(0, '#5a3a22');
            grad.addColorStop(1, '#1a0d06');
            ctx.fillStyle = grad;
            ctx.fillRect(0, 0, width, height);
            
            // Faint grid lines to make it look premium
            ctx.strokeStyle = "rgba(255, 255, 255, 0.05)";
            ctx.lineWidth = 1;
            for (let x = 0; x < width; x += 80) {
                ctx.beginPath();
                ctx.moveTo(x, 0);
                ctx.lineTo(x, height);
                ctx.stroke();
            }
            for (let y = 0; y < height; y += 80) {
                ctx.beginPath();
                ctx.moveTo(0, y);
                ctx.lineTo(width, y);
                ctx.stroke();
            }
        }
    }
}
