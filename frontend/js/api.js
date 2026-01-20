const API_BASE_URL = 'http://localhost:5000/api';

// Test API connection
async function testApiConnection() {
    try {
        const response = await fetch('http://localhost:5000/');
        const data = await response.json();
        console.log('✅ Backend connected:', data.name, 'v' + data.version);
        return true;
    } catch (error) {
        console.error('❌ Backend connection failed:', error);
        return false;
    }
}

// Load projects from backend
async function loadProjects() {
    try {
        const response = await fetch(`${API_BASE_URL}/projects`);
        if (!response.ok) throw new Error('Failed to fetch projects');
        
        const projects = await response.json();
        console.log('📦 Projects loaded:', projects.length);
        return projects;
    } catch (error) {
        console.error('Error loading projects:', error);
        return [];
    }
}

// Load website statistics
async function loadStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/stats`);
        const stats = await response.json();
        console.log('📊 Stats loaded:', stats);
        return stats;
    } catch (error) {
        console.error('Error loading stats:', error);
        return null;
    }
}

// Submit contact form
async function submitContactForm(formData) {
    try {
        const response = await fetch(`${API_BASE_URL}/contact`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        const result = await response.json();
        console.log('📧 Contact form submitted:', result);
        return result;
    } catch (error) {
        console.error('Error submitting form:', error);
        return { success: false, error: error.message };
    }
}

// Display projects on page
function displayProjects(projects) {
    const projectsContainer = document.getElementById('projects');
    const featuredContainer = document.getElementById('featured-projects');
    
    if (projectsContainer && projects.length > 0) {
        projectsContainer.innerHTML = projects.map(project => `
            <div class="project-card">
                <h3>${project.title}</h3>
                <p>${project.description}</p>
                <span class="category">${project.category}</span>
            </div>
        `).join('');
    }
    
    if (featuredContainer && projects.length > 0) {
        const featured = projects.filter(p => p.featured).slice(0, 3);
        featuredContainer.innerHTML = featured.map(project => `
            <div class="featured-project">
                <h4>${project.title}</h4>
                <p>${project.short_description}</p>
            </div>
        `).join('');
    }
}

// Display stats on page
function displayStats(stats) {
    if (!stats) return;
    
    const statsContainer = document.getElementById('stats');
    if (statsContainer) {
        statsContainer.innerHTML = `
            <div class="stat-item">
                <h3>${stats.visitors || 0}</h3>
                <p>Visitors</p>
            </div>
            <div class="stat-item">
                <h3>${stats.projects || 0}</h3>
                <p>Projects</p>
            </div>
            <div class="stat-item">
                <h3>${stats.clients || 0}</h3>
                <p>Happy Clients</p>
            </div>
        `;
    }
}

// Initialize API on page load
document.addEventListener('DOMContentLoaded', async function() {
    const connected = await testApiConnection();
    
    if (connected) {
        // Add connection indicator to page
        const connectionIndicator = document.createElement('div');
        connectionIndicator.style.cssText = `
            position: fixed; top: 10px; right: 10px; 
            background: #28a745; color: white; 
            padding: 5px 10px; border-radius: 4px; 
            font-size: 12px; z-index: 1000;
        `;
        connectionIndicator.textContent = '✅ Backend Connected';
        document.body.appendChild(connectionIndicator);
        
        // Load data based on current page
        const currentPage = window.location.pathname;
        
        if (currentPage.includes('index.html') || currentPage === '/') {
            // Load projects for homepage
            const projects = await loadProjects();
            displayProjects(projects);
            
            const stats = await loadStats();
            displayStats(stats);
        }
    }
});

// Make functions available globally
window.CodeWaveAPI = {
    testApiConnection,
    loadProjects,
    loadStats,
    submitContactForm
};
