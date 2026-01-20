// Form Handler for CodeWave Technologies

class FormHandler {
    constructor(formId, options = {}) {
        this.form = document.getElementById(formId);
        if (!this.form) return;
        
        this.options = {
            endpoint: 'http://localhost:5000/api/contact',
            method: 'POST',
            successMessage: 'Message sent successfully!',
            errorMessage: 'There was an error sending your message.',
            ...options
        };
        
        this.init();
    }
    
    init() {
        this.setupEventListeners();
        this.setupValidation();
    }
    
    setupEventListeners() {
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));
        
        // Real-time validation
        const inputs = this.form.querySelectorAll('input, textarea, select');
        inputs.forEach(input => {
            input.addEventListener('blur', () => this.validateField(input));
            input.addEventListener('input', () => this.clearError(input));
        });
    }
    
    setupValidation() {
        // Add validation rules
        this.rules = {
            name: {
                required: true,
                minLength: 2,
                maxLength: 100
            },
            email: {
                required: true,
                pattern: /^[^\s@]+@[^\s@]+\.[^\s@]+$/
            },
            phone: {
                pattern: /^[\d\s\-()+]{10,20}$/
            },
            message: {
                required: true,
                minLength: 10,
                maxLength: 2000
            }
        };
    }
    
    async handleSubmit(event) {
        event.preventDefault();
        console.log('Form submit event triggered');
        
        if (!this.validateForm()) {
            this.showFormError('Please fix the errors in the form.');
            return;
        }
        
        const formData = this.getFormData();
        console.log('Form data collected:', formData);
        
        try {
            // Show loading state
            this.setLoading(true);
            
            // Send form data
            console.log('Sending to endpoint:', this.options.endpoint);
            const response = await this.sendFormData(formData);
            console.log('Response received:', response);
            
            if (response.success) {
                this.showSuccess();
                this.form.reset();
            } else {
                throw new Error(response.message || 'Form submission failed');
            }
            
        } catch (error) {
            console.error('Form submission error:', error);
            this.showFormError(this.options.errorMessage);
            
        } finally {
            this.setLoading(false);
        }
    }
    
    validateForm() {
        let isValid = true;
        const fields = this.form.querySelectorAll('[data-validate]');
        
        fields.forEach(field => {
            if (!this.validateField(field)) {
                isValid = false;
            }
        });
        
        return isValid;
    }
    
    validateField(field) {
        const value = field.value.trim();
        const fieldName = field.name || field.id;
        const rules = this.rules[fieldName];
        
        if (!rules) return true;
        
        // Clear previous error
        this.clearError(field);
        
        // Check required
        if (rules.required && !value) {
            this.showError(field, 'This field is required');
            return false;
        }
        
        // Check min length
        if (rules.minLength && value.length < rules.minLength) {
            this.showError(field, `Minimum ${rules.minLength} characters required`);
            return false;
        }
        
        // Check max length
        if (rules.maxLength && value.length > rules.maxLength) {
            this.showError(field, `Maximum ${rules.maxLength} characters allowed`);
            return false;
        }
        
        // Check pattern
        if (rules.pattern && value && !rules.pattern.test(value)) {
            this.showError(field, 'Please enter a valid value');
            return false;
        }
        
        return true;
    }
    
    showError(field, message) {
        field.classList.add('error');
        
        let errorElement = field.parentElement.querySelector('.error-message');
        if (!errorElement) {
            errorElement = document.createElement('div');
            errorElement.className = 'error-message';
            field.parentElement.appendChild(errorElement);
        }
        
        errorElement.textContent = message;
        errorElement.style.display = 'block';
    }
    
    clearError(field) {
        field.classList.remove('error');
        const errorElement = field.parentElement.querySelector('.error-message');
        if (errorElement) {
            errorElement.style.display = 'none';
        }
    }
    
    showFormError(message) {
        const errorDiv = document.createElement('div');
        errorDiv.className = 'form-error';
        errorDiv.innerHTML = `
            <i class="fas fa-exclamation-circle"></i>
            <span>${message}</span>
        `;
        
        // Remove existing error
        const existingError = this.form.querySelector('.form-error');
        if (existingError) {
            existingError.remove();
        }
        
        this.form.prepend(errorDiv);
        
        // Auto remove after 5 seconds
        setTimeout(() => {
            errorDiv.remove();
        }, 5000);
    }
    
    showSuccess() {
        // Create or show success message
        let successDiv = this.form.querySelector('.form-success');
        
        if (!successDiv) {
            successDiv = document.createElement('div');
            successDiv.className = 'form-success';
            successDiv.innerHTML = `
                <i class="fas fa-check-circle"></i>
                <div class="success-content">
                    <h3>${this.options.successMessage}</h3>
                    <p>We'll get back to you shortly.</p>
                </div>
            `;
            this.form.appendChild(successDiv);
        }
        
        successDiv.style.display = 'flex';
        
        // Auto hide after 5 seconds
        setTimeout(() => {
            successDiv.style.display = 'none';
        }, 5000);
    }
    
    setLoading(isLoading) {
        const submitBtn = this.form.querySelector('button[type="submit"]');
        
        if (isLoading) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = `
                <i class="fas fa-spinner fa-spin"></i>
                <span>Sending...</span>
            `;
        } else {
            submitBtn.disabled = false;
            submitBtn.innerHTML = `
                <span>Send Message</span>
                <i class="fas fa-paper-plane"></i>
            `;
        }
    }
    
    getFormData() {
        const formData = new FormData(this.form);
        const data = {};
        
        for (let [key, value] of formData.entries()) {
            data[key] = value;
        }
        
        // Add additional metadata
        data.timestamp = new Date().toISOString();
        data.userAgent = navigator.userAgent;
        data.referrer = document.referrer;
        data.pageUrl = window.location.href;
        
        return data;
    }
    
    async sendFormData(data) {
        // Make actual API call
        try {
            console.log('Attempting to fetch:', this.options.endpoint);
            console.log('Request body:', JSON.stringify(data));
            
            const response = await fetch(this.options.endpoint, {
                method: this.options.method,
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });
            
            console.log('Response status:', response.status);
            console.log('Response headers:', response.headers);
            
            const responseData = await response.json();
            console.log('Response data:', responseData);
            
            if (!response.ok) {
                console.error('API Error Response:', responseData);
                throw new Error(responseData.error || `HTTP error! status: ${response.status}`);
            }
            
            return responseData;
        } catch (error) {
            console.error('Fetch error details:', error);
            console.error('Error message:', error.message);
            console.error('Error stack:', error.stack);
            throw error;
        }
    }
    
    // Utility methods
    formatPhoneNumber(phone) {
        return phone.replace(/\D/g, '')
            .replace(/(\d{3})(\d{3})(\d{4})/, '($1) $2-$3');
    }
    
    sanitizeInput(input) {
        return input.trim()
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#x27;')
            .replace(/\//g, '&#x2F;');
    }
}

// Initialize form handlers when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOMContentLoaded event fired');
    
    // Initialize contact form
    const contactForm = document.getElementById('contactForm');
    console.log('Contact form found:', contactForm ? 'YES' : 'NO');
    
    if (contactForm) {
        console.log('Initializing contact form handler...');
        new FormHandler('contactForm', {
            endpoint: 'http://localhost:5000/api/contact',
            successMessage: 'Thank you! Your message has been sent.',
            errorMessage: 'Unable to send message. Please try again.'
        });
        console.log('Contact form handler initialized');
    }
    
    // Initialize newsletter form if exists
    const newsletterForm = document.getElementById('newsletterForm');
    console.log('Newsletter form found:', newsletterForm ? 'YES' : 'NO');
    
    if (newsletterForm) {
        console.log('Initializing newsletter form handler...');
        new FormHandler('newsletterForm', {
            endpoint: 'http://localhost:5000/api/newsletter',
            successMessage: 'Successfully subscribed to newsletter!',
            errorMessage: 'Subscription failed. Please try again.'
        });
        console.log('Newsletter form handler initialized');
    }
    
    // Add input masking for phone numbers
    const phoneInputs = document.querySelectorAll('input[type="tel"]');
    phoneInputs.forEach(input => {
        input.addEventListener('input', function(e) {
            let value = e.target.value.replace(/\D/g, '');
            
            if (value.length > 0) {
                // Format as (XXX) XXX-XXXX
                if (value.length <= 3) {
                    value = `(${value}`;
                } else if (value.length <= 6) {
                    value = `(${value.slice(0,3)}) ${value.slice(3)}`;
                } else {
                    value = `(${value.slice(0,3)}) ${value.slice(3,6)}-${value.slice(6,10)}`;
                }
            }
            
            e.target.value = value;
        });
    });
    
    // Add character counters for textareas
    const textareas = document.querySelectorAll('textarea[maxlength]');
    textareas.forEach(textarea => {
        const maxLength = textarea.getAttribute('maxlength');
        const counter = document.createElement('div');
        counter.className = 'char-counter';
        counter.textContent = `0/${maxLength}`;
        textarea.parentElement.appendChild(counter);
        
        textarea.addEventListener('input', function() {
            const length = this.value.length;
            counter.textContent = `${length}/${maxLength}`;
            
            if (length > maxLength * 0.9) {
                counter.style.color = 'var(--warning)';
            } else {
                counter.style.color = 'var(--gray)';
            }
        });
    });
});
document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("contactForm");

    // ✅ IMPORTANT: check if form exists
    if (!form) return;

    form.addEventListener("submit", async function (e) {
        e.preventDefault();

        const formData = {
            name: document.getElementById("name").value.trim(),
            email: document.getElementById("email").value.trim(),
            phone: document.getElementById("phone").value.trim(),
            company: document.getElementById("company").value.trim(),
            service: document.getElementById("service").value,
            budget: document.getElementById("budget").value,
            message: document.getElementById("message").value.trim(),
            newsletter: document.getElementById("newsletter").checked
        };

        const submitBtn = form.querySelector("button[type='submit']");
        submitBtn.disabled = true;
        submitBtn.innerHTML = "Sending...";

        const result = await sendContactMessage(formData);

        submitBtn.disabled = false;
        submitBtn.innerHTML = "Send Message";

        if (result.success) {
            document.getElementById("successMessage").style.display = "flex";
            form.reset();

            setTimeout(() => {
                document.getElementById("successMessage").style.display = "none";
            }, 5000);
        } else {
            alert(result.error || "Something went wrong");
        }
    });
});


// Export for module usage
if (typeof module !== 'undefined' && module.exports) {
    module.exports = FormHandler;
}