# CodeWave Technologies - Premium Digital Agency Website

A modern, responsive website for a digital innovation agency with a premium dark theme and electric blue accents.

## Features

### 🎨 Design
- **Dark Theme with Electric Blue Accents**: Professional, modern aesthetic
- **Premium UI/UX**: High-end tech agency look and feel
- **Responsive Design**: Fully responsive across all devices
- **Modern Typography**: Inter and Space Grotesk fonts for clean readability

### ✨ Animations & Effects
- **Smooth Page Load Animations**: Elegant entrance animations
- **Scroll-based Animations**: Elements animate as you scroll
- **Hover Effects**: Interactive cards and buttons with 3D tilt effects
- **Background Motion**: Animated gradient orbs and particle effects
- **Micro-interactions**: Button feedback, transitions, and ripple effects

### 📱 Pages
1. **Home** - Animated hero, services preview, featured projects
2. **Services** - Detailed service offerings with interactive cards
3. **About** - Company story, values, team, and culture
4. **Works** - Portfolio showcase with filtering
5. **Contact** - Interactive contact form with validation

### 🛠️ Technologies
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Styling**: Custom CSS with CSS Variables for theming
- **Animations**: CSS Keyframes, JavaScript, Intersection Observer API
- **Icons**: Font Awesome 6
- **Fonts**: Google Fonts (Inter, Space Grotesk)

## File Structure
codewave-frontend/
├── index.html # Homepage
├── services.html # Services page
├── about.html # About page
├── works.html # Portfolio page
├── contact.html # Contact page
├── css/
│ ├── style.css # Main styles
│ └── animations.css # Animation styles
├── js/
│ ├── main.js # Main JavaScript
│ ├── animations.js # Advanced animations
│ └── form-handler.js # Form handling
├── images/ # Image assets
└── assets/ # Additional assets


## Setup Instructions

### 1. Basic Setup
1. Download all files into a folder
2. Open `index.html` in a web browser
3. No build process required - works directly in browser

### 2. Customization

#### Colors
Edit CSS variables in `css/style.css`:
```css
:root {
    --primary-color: #00a8ff;        /* Electric blue */
    --background-dark: #0a0e17;      /* Dark background */
    /* ... other variables */
}