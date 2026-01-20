/**
 * CodeWave Technologies - Particle Effects Configuration
 * Version: 1.0.0
 */

class ParticleManager {
    constructor() {
        this.particlesInstance = null;
        this.config = {
            particles: {
                number: {
                    value: 80,
                    density: {
                        enable: true,
                        value_area: 800
                    }
                },
                color: {
                    value: "#4F46E5"
                },
                shape: {
                    type: "circle",
                    stroke: {
                        width: 0,
                        color: "#000000"
                    }
                },
                opacity: {
                    value: 0.5,
                    random: true,
                    anim: {
                        enable: true,
                        speed: 1,
                        opacity_min: 0.1,
                        sync: false
                    }
                },
                size: {
                    value: 3,
                    random: true,
                    anim: {
                        enable: true,
                        speed: 2,
                        size_min: 0.1,
                        sync: false
                    }
                },
                line_linked: {
                    enable: true,
                    distance: 150,
                    color: "#7C3AED",
                    opacity: 0.4,
                    width: 1
                },
                move: {
                    enable: true,
                    speed: 2,
                    direction: "none",
                    random: true,
                    straight: false,
                    out_mode: "out",
                    bounce: false,
                    attract: {
                        enable: false,
                        rotateX: 600,
                        rotateY: 1200
                    }
                }
            },
            interactivity: {
                detect_on: "canvas",
                events: {
                    onhover: {
                        enable: true,
                        mode: "repulse"
                    },
                    onclick: {
                        enable: true,
                        mode: "push"
                    },
                    resize: true
                },
                modes: {
                    grab: {
                        distance: 400,
                        line_linked: {
                            opacity: 1
                        }
                    },
                    bubble: {
                        distance: 400,
                        size: 40,
                        duration: 2,
                        opacity: 8,
                        speed: 3
                    },
                    repulse: {
                        distance: 100,
                        duration: 0.4
                    },
                    push: {
                        particles_nb: 4
                    },
                    remove: {
                        particles_nb: 2
                    }
                }
            },
            retina_detect: true
        };
    }

    init() {
        if (typeof particlesJS !== 'undefined') {
            particlesJS('particles-js', this.config);
            this.particlesInstance = pJSDom[0];
            console.log('Particle system initialized');
        }
    }

    updateTheme(theme) {
        if (!this.particlesInstance) return;
        
        const isDark = theme === 'dark';
        const color = isDark ? '#ffffff' : '#4F46E5';
        
        this.particlesInstance.particles.color.value = color;
        this.particlesInstance.particles.line_linked.color = isDark ? '#94a3b8' : '#7C3AED';
        this.particlesInstance.refresh();
    }

    destroy() {
        if (this.particlesInstance) {
            this.particlesInstance.destroy();
            this.particlesInstance = null;
        }
    }
}

// Initialize particle system
document.addEventListener('DOMContentLoaded', () => {
    window.ParticleManager = new ParticleManager();
    window.ParticleManager.init();
});