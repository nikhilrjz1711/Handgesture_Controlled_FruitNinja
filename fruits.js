class Fruit {
    constructor(type, width, height) {
        this.type = type;
        this.size = 90;
        this.image = new Image();
        this.image.src = CONFIG.fruitImages[type];
        
        this.x = Math.random() * (width - 300) + 150;
        this.y = height + 100;
        
        this.vx = Math.random() * 8 - 4; // -4 to 4
        this.vy = -(Math.random() * 4 + 19); // -19 to -23 (initial upward velocity)
        this.rotation = Math.random() * Math.PI * 2;
        this.rotationSpeed = (Math.random() - 0.5) * 0.12;
        
        this.sliced = false;
        this.sliceTime = 0;
        this.sliceAngle = 0;
        this.gravity = CONFIG.gravity;
        
        // Physics for sliced halves flying apart
        this.half1 = { x: 0, y: 0, vx: -3.5, vy: -4, rot: 0, rotSpeed: -0.05 };
        this.half2 = { x: 0, y: 0, vx: 3.5, vy: -5, rot: 0, rotSpeed: 0.05 };
    }
    
    update() {
        if (!this.sliced) {
            this.x += this.vx;
            this.y += this.vy;
            this.vy += this.gravity;
            this.rotation += this.rotationSpeed;
        } else {
            // Half 1
            this.half1.x += this.half1.vx;
            this.half1.y += this.half1.vy;
            this.half1.vy += this.gravity;
            this.half1.rot += this.half1.rotSpeed;
            
            // Half 2
            this.half2.x += this.half2.vx;
            this.half2.y += this.half2.vy;
            this.half2.vy += this.gravity;
            this.half2.rot += this.half2.rotSpeed;
            
            this.sliceTime++;
        }
    }
    
    draw(ctx) {
        if (!this.sliced) {
            ctx.save();
            ctx.translate(this.x + this.size/2, this.y + this.size/2);
            ctx.rotate(this.rotation);
            ctx.drawImage(this.image, -this.size/2, -this.size/2, this.size, this.size);
            ctx.restore();
        } else {
            // Draw split-half animation
            ctx.save();
            
            // Draw half 1 (left side)
            ctx.save();
            ctx.translate(this.x + this.size/2 + this.half1.x, this.y + this.size/2 + this.half1.y);
            ctx.rotate(this.rotation + this.sliceAngle + this.half1.rot);
            // Clip to draw only the left half
            ctx.beginPath();
            ctx.rect(-this.size/2 - 10, -this.size/2 - 10, this.size/2 + 10, this.size + 20);
            ctx.clip();
            ctx.drawImage(this.image, -this.size/2, -this.size/2, this.size, this.size);
            ctx.restore();
            
            // Draw half 2 (right side)
            ctx.save();
            ctx.translate(this.x + this.size/2 + this.half2.x, this.y + this.size/2 + this.half2.y);
            ctx.rotate(this.rotation + this.sliceAngle + this.half2.rot);
            // Clip to draw only the right half
            ctx.beginPath();
            ctx.rect(0, -this.size/2 - 10, this.size/2 + 10, this.size + 20);
            ctx.clip();
            ctx.drawImage(this.image, -this.size/2, -this.size/2, this.size, this.size);
            ctx.restore();
            
            ctx.restore();
        }
    }
    
    collide(px, py) {
        if (this.sliced) return false;
        let cx = this.x + this.size/2;
        let cy = this.y + this.size/2;
        let dist = Math.hypot(px - cx, py - cy);
        if (dist < 46) {
            this.sliced = true;
            this.sliceAngle = Math.random() * Math.PI * 2;
            return true;
        }
        return false;
    }
}

class Bomb {
    constructor(width, height) {
        this.size = 85;
        this.image = new Image();
        this.image.src = CONFIG.bombImage;
        
        this.x = Math.random() * (width - 300) + 150;
        this.y = height + 100;
        
        this.vx = Math.random() * 8 - 4;
        this.vy = -(Math.random() * 4 + 18);
        this.gravity = CONFIG.gravity;
        this.hit = false;
        
        this.rotation = 0;
        this.rotationSpeed = (Math.random() > 0.5 ? 1 : -1) * 0.04;
        this.sparkTime = 0;
    }
    
    update() {
        this.x += this.vx;
        this.y += this.vy;
        this.vy += this.gravity;
        this.rotation += this.rotationSpeed;
        this.sparkTime++;
    }
    
    draw(ctx) {
        ctx.save();
        ctx.translate(this.x + this.size/2, this.y + this.size/2);
        ctx.rotate(this.rotation);
        ctx.drawImage(this.image, -this.size/2, -this.size/2, this.size, this.size);
        ctx.restore();
        
        // Active spark rendering
        if (!this.hit) {
            // Fuse coordinates relative to rotation (assuming fuse is at top of bomb)
            let fuseDistance = 26;
            let fuseAngle = this.rotation - Math.PI / 3;
            let fuseX = this.x + this.size/2 + Math.cos(fuseAngle) * fuseDistance;
            let fuseY = this.y + this.size/2 + Math.sin(fuseAngle) * fuseDistance;
            
            ctx.save();
            ctx.shadowBlur = 15;
            ctx.shadowColor = "#ff5500";
            
            // Outer glow
            ctx.beginPath();
            ctx.arc(fuseX, fuseY, 6 + Math.sin(this.sparkTime * 0.7) * 2, 0, Math.PI * 2);
            ctx.fillStyle = "#ffa31a";
            ctx.fill();
            
            // Inner hot core
            ctx.beginPath();
            ctx.arc(fuseX, fuseY, 3, 0, Math.PI * 2);
            ctx.fillStyle = "#ffffff";
            ctx.fill();
            
            ctx.restore();
        }
    }
    
    collide(px, py) {
        if (this.hit) return false;
        let cx = this.x + this.size/2;
        let cy = this.y + this.size/2;
        let dist = Math.hypot(px - cx, py - cy);
        if (dist < 40) {
            this.hit = true;
            return true;
        }
        return false;
    }
}
