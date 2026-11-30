class Blade {
    constructor() {
        this.points = [];
        this.maxPoints = 14;
    }
    
    update(point) {
        if (point) {
            this.points.push({ x: point.x, y: point.y, time: Date.now() });
        }
        
        let now = Date.now();
        // Remove points older than 140ms to keep the trail short and snappy
        this.points = this.points.filter(p => now - p.time < 140);
        
        if (this.points.length > this.maxPoints) {
            this.points.shift();
        }
    }
    
    draw(ctx) {
        if (this.points.length < 2) return;
        
        ctx.save();
        ctx.lineCap = "round";
        ctx.lineJoin = "round";
        
        // 1. Draw steel-blue metallic shadow outline
        for (let i = 1; i < this.points.length; i++) {
            let p1 = this.points[i - 1];
            let p2 = this.points[i];
            let ratio = i / this.points.length;
            
            ctx.beginPath();
            ctx.moveTo(p1.x, p1.y);
            ctx.lineTo(p2.x, p2.y);
            ctx.lineWidth = ratio * 11;
            ctx.strokeStyle = `rgba(110, 140, 180, ${ratio * 0.7})`;
            ctx.stroke();
        }
        
        // 2. Draw solid bright-white core
        for (let i = 1; i < this.points.length; i++) {
            let p1 = this.points[i - 1];
            let p2 = this.points[i];
            let ratio = i / this.points.length;
            
            ctx.beginPath();
            ctx.moveTo(p1.x, p1.y);
            ctx.lineTo(p2.x, p2.y);
            ctx.lineWidth = ratio * 5;
            ctx.strokeStyle = `rgba(255, 255, 255, ${ratio * 0.95})`;
            ctx.stroke();
        }
        
        ctx.restore();
    }
    
    getLatestPoint() {
        if (this.points.length === 0) return null;
        return this.points[this.points.length - 1];
    }
}
