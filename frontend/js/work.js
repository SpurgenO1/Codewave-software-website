// Works Page JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Filter functionality
    const filterButtons = document.querySelectorAll('.filter-btn');
    const portfolioItems = document.querySelectorAll('.portfolio-item');
    const portfolioGrid = document.getElementById('portfolio-grid');
    
    // Filter projects
    filterButtons.forEach(button => {
        button.addEventListener('click', function() {
            // Update active button
            filterButtons.forEach(btn => btn.classList.remove('active'));
            this.classList.add('active');
            
            const filterValue = this.getAttribute('data-filter');
            
            // Filter items
            portfolioItems.forEach(item => {
                if (filterValue === 'all' || item.getAttribute('data-category').includes(filterValue)) {
                    item.style.display = 'block';
                    setTimeout(() => {
                        item.style.opacity = '1';
                        item.style.transform = 'translateY(0)';
                    }, 100);
                } else {
                    item.style.opacity = '0';
                    item.style.transform = 'translateY(20px)';
                    setTimeout(() => {
                        item.style.display = 'none';
                    }, 300);
                }
            });
        });
    });
    
    // Load more functionality
    const loadMoreBtn = document.getElementById('load-more');
    let currentItems = 6;
    
    if (loadMoreBtn) {
        loadMoreBtn.addEventListener('click', function() {
            // Simulate loading more projects
            this.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
            this.disabled = true;
            
            setTimeout(() => {
                // Add more projects (in a real app, this would come from an API)
                const newProjects = [
                    {
                        category: 'web cloud',
                        icon: 'fas fa-building',
                        title: 'Real Estate Management Platform',
                        description: 'A comprehensive platform for property management with AI-powered valuation tools.',
                        stats: ['12 Months', '500+ Properties']
                    },
                    {
                        category: 'mobile',
                        icon: 'fas fa-car',
                        title: 'Ride-Sharing Application',
                        description: 'Feature-rich ride-sharing app with real-time tracking and payment integration.',
                        stats: ['8 Months', '1M+ Rides']
                    },
                    {
                        category: 'design web',
                        icon: 'fas fa-newspaper',
                        title: 'Digital Publishing Platform',
                        description: 'Modern publishing platform with advanced content management and analytics.',
                        stats: ['4 Months', '50K+ Articles']
                    }
                ];
                
                newProjects.forEach((project, index) => {
                    const projectId = currentItems + index + 1;
                    const projectElement = createProjectElement(project, projectId);
                    portfolioGrid.appendChild(projectElement);
                    
                    // Animate in
                    setTimeout(() => {
                        projectElement.style.opacity = '1';
                        projectElement.style.transform = 'translateY(0)';
                    }, index * 200);
                });
                
                currentItems += newProjects.length;
                
                // Update button
                this.innerHTML = 'Load More Projects <i class="fas fa-sync-alt"></i>';
                this.disabled = false;
                
                // Hide button if we have enough projects
                if (currentItems >= 12) {
                    this.style.display = 'none';
                }
            }, 1500);
        });
    }
    
    // Project modal functionality
    const projectLinks = document.querySelectorAll('.portfolio-link');
    const modals = document.querySelectorAll('.project-modal');
    const closeButtons = document.querySelectorAll('.modal-close');
    
    projectLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const projectId = this.getAttribute('data-project');
            const modal = document.getElementById(`modal-${projectId}`);
            
            if (modal) {
                modal.style.display = 'flex';
                document.body.style.overflow = 'hidden';
            }
        });
    });
    
    closeButtons.forEach(button => {
        button.addEventListener('click', function() {
            const modal = this.closest('.project-modal');
            modal.style.display = 'none';
            document.body.style.overflow = '';
        });
    });
    
    // Close modal on background click
    modals.forEach(modal => {
        modal.addEventListener('click', function(e) {
            if (e.target === this) {
                this.style.display = 'none';
                document.body.style.overflow = '';
            }
        });
    });
    
    // Close modal with ESC key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            modals.forEach(modal => {
                modal.style.display = 'none';
            });
            document.body.style.overflow = '';
        }
    });
    
    // Initialize animations for portfolio items
    portfolioItems.forEach((item, index) => {
        item.style.opacity = '0';
        item.style.transform = 'translateY(30px)';
        item.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        
        setTimeout(() => {
            item.style.opacity = '1';
            item.style.transform = 'translateY(0)';
        }, index * 100);
    });
    
    // Testimonials slider
    initTestimonialsSlider();
});

function createProjectElement(project, id) {
    const div = document.createElement('div');
    div.className = 'portfolio-item';
    div.setAttribute('data-category', project.category);
    div.style.opacity = '0';
    div.style.transform = 'translateY(30px)';
    div.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
    
    div.innerHTML = `
        <div class="portfolio-card">
            <div class="portfolio-image">
                <div class="image-placeholder">
                    <i class="${project.icon}"></i>
                </div>
                <div class="portfolio-overlay">
                    <div class="portfolio-tech">
                        <span>React</span>
                        <span>Node.js</span>
                        <span>AWS</span>
                    </div>
                </div>
            </div>
            <div class="portfolio-content">
                <span class="portfolio-category">${getCategoryName(project.category)}</span>
                <h3 class="portfolio-title">${project.title}</h3>
                <p class="portfolio-description">
                    ${project.description}
                </p>
                <div class="portfolio-stats">
                    <div class="stat">
                        <i class="fas fa-clock"></i>
                        <span>${project.stats[0]}</span>
                    </div>
                    <div class="stat">
                        <i class="fas fa-chart-bar"></i>
                        <span>${project.stats[1]}</span>
                    </div>
                </div>
                <a href="#project-${id}" class="portfolio-link" data-project="${id}">
                    View Case Study <i class="fas fa-arrow-right"></i>
                </a>
            </div>
        </div>
    `;
    
    return div;
}

function getCategoryName(category) {
    const categories = {
        'web': 'Web Development',
        'mobile': 'Mobile Apps',
        'cloud': 'Cloud Solutions',
        'design': 'UI/UX Design',
        'web cloud': 'Web & Cloud',
        'web design': 'Web & Design',
        'mobile web': 'Mobile & Web'
    };
    
    return categories[category] || 'Project';
}

function initTestimonialsSlider() {
    const slider = document.querySelector('.testimonials-slider');
    if (!slider) return;
    
    let currentIndex = 0;
    const cards = slider.children;
    const totalCards = cards.length;
    
    // Create dots if more than one card
    if (totalCards > 1) {
        const dotsContainer = document.createElement('div');
        dotsContainer.className = 'testimonial-dots';
        
        for (let i = 0; i < totalCards; i++) {
            const dot = document.createElement('button');
            dot.className = 'testimonial-dot';
            if (i === 0) dot.classList.add('active');
            dot.addEventListener('click', () => goToSlide(i));
            dotsContainer.appendChild(dot);
        }
        
        slider.parentNode.appendChild(dotsContainer);
        
        // Auto slide
        setInterval(() => {
            goToSlide((currentIndex + 1) % totalCards);
        }, 5000);
    }
    
    function goToSlide(index) {
        currentIndex = index;
        
        // Update cards
        Array.from(cards).forEach((card, i) => {
            card.style.opacity = i === index ? '1' : '0';
            card.style.transform = i === index ? 'translateX(0)' : 'translateX(100%)';
            card.style.display = i === index ? 'block' : 'none';
        });
        
        // Update dots
        const dots = document.querySelectorAll('.testimonial-dot');
        dots.forEach((dot, i) => {
            dot.classList.toggle('active', i === index);
        });
    }
    
    // Initialize first slide
    goToSlide(0);
}

// Canvas animation for works page
function initWorksCanvas() {
    const canvas = document.getElementById('works-canvas');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    let width = canvas.width = window.innerWidth;
    let height = canvas.height = 600; // Fixed height for hero
    
    // Geometric shapes animation
    const shapes = [];
    const shapeCount = 20;
    
    class Shape {
        constructor() {
            this.type = Math.random() > 0.5 ? 'circle' : 'triangle';
            this.size = Math.random() * 40 + 10;
            this.x = Math.random() * width;
            this.y = Math.random() * height;
            this.speedX = (Math.random() - 0.5) * 2;
            this.speedY = (Math.random() - 0.5) * 2;
            this.rotation = 0;
            this.rotationSpeed = (Math.random() - 0.5) * 0.02;
            this.color = `rgba(${Math.floor(Math.random() * 100 + 155)}, 
                              ${Math.floor(Math.random() * 100 + 155)}, 
                              255, ${Math.random() * 0.3 + 0.1})`;
        }
        
        update() {
            this.x += this.speedX;
            this.y += this.speedY;
            this.rotation += this.rotationSpeed;
            
            // Bounce off edges
            if (this.x < 0 || this.x > width) this.speedX *= -1;
            if (this.y < 0 || this.y > height) this.speedY *= -1;
            
            // Keep within bounds
            this.x = Math.max(0, Math.min(width, this.x));
            this.y = Math.max(0, Math.min(height, this.y));
        }
        
        draw() {
            ctx.save();
            ctx.translate(this.x, this.y);
            ctx.rotate(this.rotation);
            ctx.fillStyle = this.color;
            
            if (this.type === 'circle') {
                ctx.beginPath();
                ctx.arc(0, 0, this.size, 0, Math.PI * 2);
                ctx.fill();
            } else {
                // Triangle
                ctx.beginPath();
                ctx.moveTo(0, -this.size);
                ctx.lineTo(this.size, this.size);
                ctx.lineTo(-this.size, this.size);
                ctx.closePath();
                ctx.fill();
            }
            
            ctx.restore();
        }
    }
    
    // Initialize shapes
    for (let i = 0; i < shapeCount; i++) {
        shapes.push(new Shape());
    }
    
    // Connection lines
    function drawConnections() {
        for (let i = 0; i < shapes.length; i++) {
            for (let j = i + 1; j < shapes.length; j++) {
                const dx = shapes[i].x - shapes[j].x;
                const dy = shapes[i].y - shapes[j].y;
                const distance = Math.sqrt(dx * dx + dy * dy);
                
                if (distance < 150) {
                    ctx.beginPath();
                    ctx.moveTo(shapes[i].x, shapes[i].y);
                    ctx.lineTo(shapes[j].x, shapes[j].y);
                    ctx.strokeStyle = `rgba(100, 149, 237, ${0.3 * (1 - distance / 150)})`;
                    ctx.lineWidth = 1;
                    ctx.stroke();
                }
            }
        }
    }
    
    // Animation loop
    function animate() {
        ctx.clearRect(0, 0, width, height);
        
        // Draw connections
        drawConnections();
        
        // Update and draw shapes
        shapes.forEach(shape => {
            shape.update();
            shape.draw();
        });
        
        requestAnimationFrame(animate);
    }
    
    // Handle resize
    function handleResize() {
        width = canvas.width = window.innerWidth;
        height = canvas.height = 600;
    }
    
    window.addEventListener('resize', handleResize);
    animate();
}

// Initialize when page loads
window.addEventListener('load', initWorksCanvas);