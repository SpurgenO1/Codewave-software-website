// ===== ADVANCED ANIMATIONS =====

// Particle System for Background
class ParticleSystem {
    constructor(canvasId, options = {}) {
        this.canvas = document.getElementById(canvasId);
        if (!this.canvas) return;
        
        this.ctx = this.canvas.getContext('2d');
        this.particles = [];
        this.options = {
            particleCount: 100,
            particleColor: 'rgba(100, 149, 237, 0.5)',
            lineColor: 'rgba(100, 149, 237, 0.2)',
            lineDistance: 100,
            ...options
        };
        
        this.init();
        this.animate();
        this.bindEvents();
    }
    
    init() {
        this.resize();
        this.createParticles();
    }
    
    resize() {
        this.canvas.width = this.canvas.offsetWidth;
        this.canvas.height = this.canvas.offsetHeight;
    }
    
    createParticles() {
        this.particles = [];
        for (let i = 0; i < this.options.particleCount; i++) {
            this.particles.push({
                x: Math.random() * this.canvas.width,
                y: Math.random() * this.canvas.height,
                vx: (Math.random() - 0.5) * 0.5,
                vy: (Math.random() - 0.5) * 0.5,
                radius: Math.random() * 2 + 0.5,
                color: this.options.particleColor
            });
        }
    }
    
    drawParticles() {
        this.particles.forEach(particle => {
            this.ctx.beginPath();
            this.ctx.arc(particle.x, particle.y, particle.radius, 0, Math.PI * 2);
            this.ctx.fillStyle = particle.color;
            this.ctx.fill();
            
            // Add glow
            const gradient = this.ctx.createRadialGradient(
                particle.x, particle.y, 0,
                particle.x, particle.y, particle.radius * 3
            );
            gradient.addColorStop(0, particle.color.replace(')', ', 0.3)'));
            gradient.addColorStop(1, particle.color.replace(')', ', 0)'));
            
            this.ctx.beginPath();
            this.ctx.arc(particle.x, particle.y, particle.radius * 3, 0, Math.PI * 2);
            this.ctx.fillStyle = gradient;
            this.ctx.fill();
        });
    }
    
    drawLines() {
        for (let i = 0; i < this.particles.length; i++) {
            for (let j = i + 1; j < this.particles.length; j++) {
                const dx = this.particles[i].x - this.particles[j].x;
                const dy = this.particles[i].y - this.particles[j].y;
                const distance = Math.sqrt(dx * dx + dy * dy);
                
                if (distance < this.options.lineDistance) {
                    this.ctx.beginPath();
                    this.ctx.moveTo(this.particles[i].x, this.particles[i].y);
                    this.ctx.lineTo(this.particles[j].x, this.particles[j].y);
                    this.ctx.strokeStyle = this.options.lineColor.replace(')', `, ${1 - distance / this.options.lineDistance})`);
                    this.ctx.lineWidth = 0.5;
                    this.ctx.stroke();
                }
            }
        }
    }
    
    updateParticles() {
        this.particles.forEach(particle => {
            particle.x += particle.vx;
            particle.y += particle.vy;
            
            // Bounce off edges
            if (particle.x < 0 || particle.x > this.canvas.width) particle.vx *= -1;
            if (particle.y < 0 || particle.y > this.canvas.height) particle.vy *= -1;
            
            // Keep within bounds
            particle.x = Math.max(0, Math.min(this.canvas.width, particle.x));
            particle.y = Math.max(0, Math.min(this.canvas.height, particle.y));
        });
    }
    
    animate() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        
        this.drawLines();
        this.drawParticles();
        this.updateParticles();
        
        requestAnimationFrame(() => this.animate());
    }
    
    bindEvents() {
        window.addEventListener('resize', () => {
            this.resize();
            this.createParticles();
        });
    }
}

// Typing Animation
class TypeWriter {
    constructor(element, options = {}) {
        this.element = element;
        this.text = this.element.textContent;
        this.options = {
            speed: 50,
            delay: 1000,
            cursor: '|',
            cursorBlinkSpeed: 530,
            ...options
        };
        
        this.element.textContent = '';
        this.isDeleting = false;
        this.charIndex = 0;
        this.textArray = Array.isArray(this.text) ? this.text : [this.text];
        this.textIndex = 0;
        
        this.type();
    }
    
    type() {
        const currentText = this.textArray[this.textIndex];
        const typeSpeed = this.isDeleting ? this.options.speed / 2 : this.options.speed;
        
        if (!this.isDeleting && this.charIndex <= currentText.length) {
            this.element.textContent = currentText.substring(0, this.charIndex) + this.options.cursor;
            this.charIndex++;
            setTimeout(() => this.type(), typeSpeed);
        } else if (this.isDeleting && this.charIndex >= 0) {
            this.element.textContent = currentText.substring(0, this.charIndex) + this.options.cursor;
            this.charIndex--;
            setTimeout(() => this.type(), typeSpeed);
        } else {
            this.isDeleting = !this.isDeleting;
            
            if (!this.isDeleting) {
                this.textIndex = (this.textIndex + 1) % this.textArray.length;
            }
            
            setTimeout(() => this.type(), this.options.delay);
        }
    }
}

// Scroll Progress Indicator
class ScrollProgress {
    constructor() {
        this.progressBar = document.createElement('div');
        this.progressBar.className = 'scroll-progress';
        document.body.appendChild(this.progressBar);
        
        this.updateProgress();
        window.addEventListener('scroll', () => this.updateProgress());
        window.addEventListener('resize', () => this.updateProgress());
    }
    
    updateProgress() {
        const windowHeight = window.innerHeight;
        const documentHeight = document.documentElement.scrollHeight - windowHeight;
        const scrolled = window.pageYOffset;
        const progress = (scrolled / documentHeight) * 100;
        
        this.progressBar.style.width = `${progress}%`;
    }
}

// Morphing Text Animation
class MorphingText {
    constructor(element, texts, options = {}) {
        this.element = element;
        this.texts = texts;
        this.options = {
            speed: 200,
            delay: 2000,
            ...options
        };
        
        this.currentIndex = 0;
        this.isAnimating = false;
        this.morph();
    }
    
    async morph() {
        while (true) {
            await this.sleep(this.options.delay);
            
            const nextIndex = (this.currentIndex + 1) % this.texts.length;
            await this.animateText(this.texts[this.currentIndex], this.texts[nextIndex]);
            
            this.currentIndex = nextIndex;
        }
    }
    
    async animateText(from, to) {
        const fromChars = from.split('');
        const toChars = to.split('');
        const maxLength = Math.max(fromChars.length, toChars.length);
        
        // Add padding to shorter array
        while (fromChars.length < maxLength) fromChars.push('');
        while (toChars.length < maxLength) toChars.push('');
        
        // Animate character by character
        for (let i = 0; i < maxLength; i++) {
            if (fromChars[i] !== toChars[i]) {
                // Fade out old character
                await this.fadeChar(i, fromChars[i], 0);
                // Fade in new character
                await this.fadeChar(i, toChars[i], 1);
            }
            await this.sleep(this.options.speed);
        }
    }
    
    async fadeChar(index, char, opacity) {
        return new Promise(resolve => {
            const span = document.createElement('span');
            span.textContent = char;
            span.style.opacity = opacity;
            span.style.transition = `opacity ${this.options.speed}ms`;
            
            // Replace character at index
            const currentText = this.element.textContent.split('');
            currentText[index] = span.outerHTML;
            this.element.innerHTML = currentText.join('');
            
            setTimeout(resolve, this.options.speed);
        });
    }
    
    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}

// 3D Card Tilt Effect
class TiltEffect {
    constructor(element, options = {}) {
        this.element = element;
        this.options = {
            maxTilt: 20,
            perspective: 1000,
            scale: 1.05,
            speed: 300,
            easing: 'cubic-bezier(.03,.98,.52,.99)',
            ...options
        };
        
        this.width = this.element.offsetWidth;
        this.height = this.element.offsetHeight;
        this.left = this.element.offsetLeft;
        this.top = this.element.offsetTop;
        
        this.element.style.transition = `transform ${this.options.speed}ms ${this.options.easing}`;
        this.bindEvents();
    }
    
    bindEvents() {
        this.element.addEventListener('mouseenter', () => {
            this.element.style.transform = `perspective(${this.options.perspective}px) scale(${this.options.scale})`;
        });
        
        this.element.addEventListener('mouseleave', () => {
            this.element.style.transform = 'perspective(1000px) scale(1) rotateX(0) rotateY(0)';
        });
        
        this.element.addEventListener('mousemove', (e) => {
            const x = e.clientX - this.left;
            const y = e.clientY - this.top;
            
            const xTilt = ((this.width / 2) - x) / (this.width / 2) * -this.options.maxTilt;
            const yTilt = ((this.height / 2) - y) / (this.height / 2) * this.options.maxTilt;
            
            this.element.style.transform = 
                `perspective(${this.options.perspective}px) 
                 scale(${this.options.scale}) 
                 rotateX(${yTilt}deg) 
                 rotateY(${xTilt}deg)`;
        });
    }
}

// Gradient Animation
class GradientAnimation {
    constructor(element, colors, options = {}) {
        this.element = element;
        this.colors = colors;
        this.options = {
            speed: 10000,
            angle: 45,
            ...options
        };
        
        this.currentIndex = 0;
        this.nextIndex = 1;
        this.progress = 0;
        
        this.animate();
    }
    
    animate() {
        this.progress += 0.01;
        
        if (this.progress >= 1) {
            this.progress = 0;
            this.currentIndex = (this.currentIndex + 1) % this.colors.length;
            this.nextIndex = (this.currentIndex + 1) % this.colors.length;
        }
        
        const currentColor = this.interpolateColor(
            this.colors[this.currentIndex],
            this.colors[this.nextIndex],
            this.progress
        );
        
        this.element.style.background = 
            `linear-gradient(${this.options.angle}deg, ${currentColor.start}, ${currentColor.end})`;
        
        requestAnimationFrame(() => this.animate());
    }
    
    interpolateColor(color1, color2, factor) {
        const hex = (color) => color.replace('#', '');
        const toNum = (hex) => parseInt(hex, 16);
        const toHex = (num) => num.toString(16).padStart(2, '0');
        
        const start1 = hex(color1.start);
        const end1 = hex(color1.end);
        const start2 = hex(color2.start);
        const end2 = hex(color2.end);
        
        const r1 = toNum(start1.substring(0, 2));
        const g1 = toNum(start1.substring(2, 4));
        const b1 = toNum(start1.substring(4, 6));
        
        const r2 = toNum(start2.substring(0, 2));
        const g2 = toNum(start2.substring(2, 4));
        const b2 = toNum(start2.substring(4, 6));
        
        const r3 = toNum(end1.substring(0, 2));
        const g3 = toNum(end1.substring(2, 4));
        const b3 = toNum(end1.substring(4, 6));
        
        const r4 = toNum(end2.substring(0, 2));
        const g4 = toNum(end2.substring(2, 4));
        const b4 = toNum(end2.substring(4, 6));
        
        const rStart = Math.round(r1 + (r2 - r1) * factor);
        const gStart = Math.round(g1 + (g2 - g1) * factor);
        const bStart = Math.round(b1 + (b2 - b1) * factor);
        
        const rEnd = Math.round(r3 + (r4 - r3) * factor);
        const gEnd = Math.round(g3 + (g4 - g3) * factor);
        const bEnd = Math.round(b3 + (b4 - b3) * factor);
        
        return {
            start: `#${toHex(rStart)}${toHex(gStart)}${toHex(bStart)}`,
            end: `#${toHex(rEnd)}${toHex(gEnd)}${toHex(bEnd)}`
        };
    }
}

// Staggered Animation Controller
class StaggeredAnimation {
    constructor(elements, options = {}) {
        this.elements = Array.from(elements);
        this.options = {
            delay: 100,
            animationClass: 'fade-in-up',
            threshold: 0.1,
            ...options
        };
        
        this.observer = new IntersectionObserver(
            (entries) => this.handleIntersection(entries),
            { threshold: this.options.threshold }
        );
        
        this.elements.forEach(el => {
            el.style.opacity = '0';
            el.style.transform = 'translateY(20px)';
            this.observer.observe(el);
        });
    }
    
    handleIntersection(entries) {
        entries.forEach((entry, index) => {
            if (entry.isIntersecting) {
                setTimeout(() => {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                    entry.target.style.transition = `opacity 0.6s ease, transform 0.6s ease`;
                    
                    if (this.options.animationClass) {
                        entry.target.classList.add(this.options.animationClass);
                    }
                }, index * this.options.delay);
                
                this.observer.unobserve(entry.target);
            }
        });
    }
}

// Initialize all animations when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    // Initialize particle system for background
    const particleCanvas = document.getElementById('particle-canvas');
    if (particleCanvas) {
        new ParticleSystem('particle-canvas', {
            particleCount: 150,
            particleColor: 'rgba(59, 130, 246, 0.3)',
            lineColor: 'rgba(59, 130, 246, 0.1)'
        });
    }
    
    // Initialize typewriter effects
    const typewriterElements = document.querySelectorAll('[data-typewriter]');
    typewriterElements.forEach(el => {
        const texts = JSON.parse(el.getAttribute('data-texts') || '["' + el.textContent + '"]');
        new TypeWriter(el, { texts });
    });
    
    // Initialize scroll progress
    if (document.body.scrollHeight > window.innerHeight * 2) {
        new ScrollProgress();
    }
    
    // Initialize tilt effects on cards
    const tiltElements = document.querySelectorAll('.service-card, .client-logo');
    tiltElements.forEach(el => {
        new TiltEffect(el, {
            maxTilt: 10,
            scale: 1.02
        });
    });
    
    // Initialize gradient animations
    const gradientElements = document.querySelectorAll('[data-gradient-animation]');
    gradientElements.forEach(el => {
        const colors = JSON.parse(el.getAttribute('data-colors') || 
            '[{"start": "#2563eb", "end": "#8b5cf6"}, {"start": "#8b5cf6", "end": "#06b6d4"}]');
        new GradientAnimation(el, colors);
    });
    
    // Initialize staggered animations
    const staggeredElements = document.querySelectorAll('.stagger-animation');
    if (staggeredElements.length > 0) {
        new StaggeredAnimation(staggeredElements, {
            delay: 150,
            animationClass: 'fade-in-up'
        });
    }
    
    // Add mouse follower effect
    initMouseFollower();
    
    // Add scroll-triggered animations
    initScrollTriggeredAnimations();
});

// Mouse Follower Effect
function initMouseFollower() {
    const follower = document.createElement('div');
    follower.className = 'mouse-follower';
    document.body.appendChild(follower);
    
    let mouseX = 0;
    let mouseY = 0;
    let followerX = 0;
    let followerY = 0;
    
    document.addEventListener('mousemove', (e) => {
        mouseX = e.clientX;
        mouseY = e.clientY;
    });
    
    function animateFollower() {
        followerX += (mouseX - followerX) * 0.1;
        followerY += (mouseY - followerY) * 0.1;
        
        follower.style.left = followerX + 'px';
        follower.style.top = followerY + 'px';
        
        requestAnimationFrame(animateFollower);
    }
    
    animateFollower();
    
    // Add hover effects
    const interactiveElements = document.querySelectorAll('a, button, [data-hover]');
    interactiveElements.forEach(el => {
        el.addEventListener('mouseenter', () => {
            follower.style.transform = 'scale(2)';
            follower.style.background = 'rgba(59, 130, 246, 0.3)';
        });
        
        el.addEventListener('mouseleave', () => {
            follower.style.transform = 'scale(1)';
            follower.style.background = 'rgba(59, 130, 246, 0.1)';
        });
    });
}

// Scroll Triggered Animations
function initScrollTriggeredAnimations() {
    const animatedElements = document.querySelectorAll('[data-scroll-animation]');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const animation = entry.target.getAttribute('data-scroll-animation');
                entry.target.classList.add(animation);
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.2 });
    
    animatedElements.forEach(el => observer.observe(el));
}

// Add CSS for animations
const style = document.createElement('style');
style.textContent = `
    .scroll-progress {
        position: fixed;
        top: 0;
        left: 0;
        height: 3px;
        background: linear-gradient(90deg, var(--primary), var(--accent));
        z-index: 1001;
        transition: width 0.3s ease;
    }
    
    .mouse-follower {
        position: fixed;
        width: 20px;
        height: 20px;
        background: rgba(59, 130, 246, 0.1);
        border: 2px solid rgba(59, 130, 246, 0.3);
        border-radius: 50%;
        pointer-events: none;
        z-index: 9999;
        transform: translate(-50%, -50%);
        transition: transform 0.3s ease, background 0.3s ease;
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-20px); }
    }
    
    @keyframes glow {
        0%, 100% { box-shadow: 0 0 20px rgba(59, 130, 246, 0.5); }
        50% { box-shadow: 0 0 40px rgba(59, 130, 246, 0.8); }
    }
    
    .float-animation {
        animation: float 6s ease-in-out infinite;
    }
    
    .glow-animation {
        animation: glow 3s ease-in-out infinite;
    }
    
    .scale-in {
        animation: scaleIn 0.6s ease forwards;
    }
    
    @keyframes scaleIn {
        from {
            opacity: 0;
            transform: scale(0.8);
        }
        to {
            opacity: 1;
            transform: scale(1);
        }
    }
`;
document.head.appendChild(style);