// Main JavaScript Application for ServiceHub
// Handles common functionality across the application

// Application namespace
const ServiceHub = {
    // Configuration
    config: {
        apiBaseUrl: '/api',
        debounceDelay: 300,
        autoSaveDelay: 2000
    },

    // Utility functions
    utils: {
        // Debounce function for search and API calls
        debounce(func, wait) {
            let timeout;
            return function executedFunction(...args) {
                const later = () => {
                    clearTimeout(timeout);
                    func.apply(this, args);
                };
                clearTimeout(timeout);
                timeout = setTimeout(later, wait);
            };
        },

        // Format currency
        formatCurrency(amount, currency = '$') {
            if (amount === null || amount === undefined) return `${currency}0.00`;
            return `${currency}${parseFloat(amount).toFixed(2)}`;
        },

        // Format date
        formatDate(dateString, options = {}) {
            if (!dateString) return 'N/A';
            const date = new Date(dateString);
            const defaultOptions = { 
                year: 'numeric', 
                month: 'short', 
                day: 'numeric' 
            };
            return date.toLocaleDateString('en-US', { ...defaultOptions, ...options });
        },

        // Format time ago
        timeAgo(dateString) {
            if (!dateString) return 'Unknown';
            const date = new Date(dateString);
            const now = new Date();
            const diffMs = now - date;
            const diffSeconds = Math.floor(diffMs / 1000);
            const diffMinutes = Math.floor(diffSeconds / 60);
            const diffHours = Math.floor(diffMinutes / 60);
            const diffDays = Math.floor(diffHours / 24);

            if (diffDays > 0) return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`;
            if (diffHours > 0) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;
            if (diffMinutes > 0) return `${diffMinutes} minute${diffMinutes > 1 ? 's' : ''} ago`;
            return 'Just now';
        },

        // Show notification
        showNotification(message, type = 'info', duration = 5000) {
            const notification = document.createElement('div');
            notification.className = `alert alert-${type} fixed top-4 right-4 z-50 max-w-md animate-fade-in`;
            notification.innerHTML = `
                <div class="flex items-center">
                    <div class="flex-shrink-0">
                        <i class="fas fa-${this.getIconForType(type)} text-current"></i>
                    </div>
                    <div class="ml-3">
                        <p class="text-sm font-medium">${message}</p>
                    </div>
                    <button type="button" class="ml-auto -mx-1.5 -my-1.5 rounded-lg p-1.5 hover:bg-gray-100 inline-flex h-8 w-8"
                            onclick="this.parentElement.parentElement.remove()">
                        <i class="fas fa-times text-gray-400"></i>
                    </button>
                </div>
            `;
            
            document.body.appendChild(notification);
            
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.style.transition = 'opacity 0.5s';
                    notification.style.opacity = '0';
                    setTimeout(() => notification.remove(), 500);
                }
            }, duration);
        },

        getIconForType(type) {
            const icons = {
                success: 'check-circle',
                error: 'exclamation-circle',
                warning: 'exclamation-triangle',
                info: 'info-circle'
            };
            return icons[type] || 'info-circle';
        },

        // Validate email
        isValidEmail(email) {
            const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            return re.test(email);
        },

        // Validate phone
        isValidPhone(phone) {
            const re = /^[\+]?[\d\s\-\(\)]{10,}$/;
            return re.test(phone);
        }
    },

    // API helper functions
    api: {
        async get(endpoint) {
            try {
                const response = await fetch(`${ServiceHub.config.apiBaseUrl}${endpoint}`, {
                    method: 'GET',
                    headers: {
                        'Content-Type': 'application/json',
                    }
                });
                return await response.json();
            } catch (error) {
                console.error('API GET Error:', error);
                throw error;
            }
        },

        async post(endpoint, data) {
            try {
                const response = await fetch(`${ServiceHub.config.apiBaseUrl}${endpoint}`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': this.getCSRFToken()
                    },
                    body: JSON.stringify(data)
                });
                return await response.json();
            } catch (error) {
                console.error('API POST Error:', error);
                throw error;
            }
        },

        async put(endpoint, data) {
            try {
                const response = await fetch(`${ServiceHub.config.apiBaseUrl}${endpoint}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': this.getCSRFToken()
                    },
                    body: JSON.stringify(data)
                });
                return await response.json();
            } catch (error) {
                console.error('API PUT Error:', error);
                throw error;
            }
        },

        getCSRFToken() {
            const token = document.querySelector('meta[name=csrf-token]');
            return token ? token.getAttribute('content') : '';
        }
    },

    // Form handling
    forms: {
        // Enhanced form validation
        validateForm(formElement) {
            let isValid = true;
            const fields = formElement.querySelectorAll('input, select, textarea');
            
            fields.forEach(field => {
                if (!this.validateField(field)) {
                    isValid = false;
                }
            });
            
            return isValid;
        },

        validateField(field) {
            const value = field.value.trim();
            const type = field.type;
            const required = field.required;
            
            // Clear previous errors
            this.clearFieldError(field);
            
            // Required field validation
            if (required && !value) {
                this.showFieldError(field, 'This field is required');
                return false;
            }
            
            // Type-specific validation
            if (value) {
                switch (type) {
                    case 'email':
                        if (!ServiceHub.utils.isValidEmail(value)) {
                            this.showFieldError(field, 'Please enter a valid email address');
                            return false;
                        }
                        break;
                    case 'tel':
                        if (!ServiceHub.utils.isValidPhone(value)) {
                            this.showFieldError(field, 'Please enter a valid phone number');
                            return false;
                        }
                        break;
                    case 'url':
                        try {
                            new URL(value);
                        } catch {
                            this.showFieldError(field, 'Please enter a valid URL');
                            return false;
                        }
                        break;
                }
            }
            
            return true;
        },

        showFieldError(field, message) {
            field.classList.add('input-error');
            const errorDiv = document.createElement('div');
            errorDiv.className = 'field-error text-red-600 text-sm mt-1';
            errorDiv.textContent = message;
            field.parentNode.appendChild(errorDiv);
        },

        clearFieldError(field) {
            field.classList.remove('input-error');
            const errorDiv = field.parentNode.querySelector('.field-error');
            if (errorDiv) {
                errorDiv.remove();
            }
        },

        // Auto-save functionality
        enableAutoSave(formElement, saveCallback) {
            const fields = formElement.querySelectorAll('input, select, textarea');
            const debouncedSave = ServiceHub.utils.debounce(saveCallback, ServiceHub.config.autoSaveDelay);
            
            fields.forEach(field => {
                field.addEventListener('input', debouncedSave);
                field.addEventListener('change', debouncedSave);
            });
        }
    },

    // Search functionality
    search: {
        init() {
            const searchInputs = document.querySelectorAll('[data-search]');
            searchInputs.forEach(input => {
                input.addEventListener('input', ServiceHub.utils.debounce((e) => {
                    this.performSearch(e.target);
                }, ServiceHub.config.debounceDelay));
            });
        },

        async performSearch(input) {
            const query = input.value.trim();
            const searchType = input.dataset.search;
            const resultsContainer = document.querySelector(input.dataset.results);
            
            if (!query || !resultsContainer) return;
            
            try {
                resultsContainer.innerHTML = '<div class="loading">Searching...</div>';
                
                const results = await ServiceHub.api.get(`/search/${searchType}?q=${encodeURIComponent(query)}`);
                this.displayResults(results, resultsContainer, searchType);
            } catch (error) {
                resultsContainer.innerHTML = '<div class="text-red-600">Search failed. Please try again.</div>';
            }
        },

        displayResults(results, container, type) {
            if (!results || results.length === 0) {
                container.innerHTML = '<div class="text-gray-500">No results found.</div>';
                return;
            }
            
            const html = results.map(item => this.renderResultItem(item, type)).join('');
            container.innerHTML = html;
        },

        renderResultItem(item, type) {
            switch (type) {
                case 'vendors':
                    return `
                        <div class="p-4 border rounded-lg hover:bg-gray-50 cursor-pointer">
                            <h3 class="font-semibold">${item.business_name}</h3>
                            <p class="text-gray-600">${item.business_description}</p>
                            <div class="flex items-center mt-2">
                                <span class="text-yellow-500">★</span>
                                <span class="ml-1">${item.rating}</span>
                                <span class="ml-2 text-gray-500">(${item.total_reviews} reviews)</span>
                            </div>
                        </div>
                    `;
                case 'services':
                    return `
                        <div class="p-4 border rounded-lg hover:bg-gray-50 cursor-pointer">
                            <h3 class="font-semibold">${item.category_name}</h3>
                            <p class="text-gray-600">${item.description}</p>
                        </div>
                    `;
                default:
                    return `
                        <div class="p-4 border rounded-lg hover:bg-gray-50 cursor-pointer">
                            <h3 class="font-semibold">${item.name || item.title}</h3>
                            <p class="text-gray-600">${item.description || ''}</p>
                        </div>
                    `;
            }
        }
    },

    // Modal functionality
    modal: {
        open(modalId) {
            const modal = document.getElementById(modalId);
            if (modal) {
                modal.classList.remove('hidden');
                document.body.classList.add('overflow-hidden');
                
                // Focus trap
                const focusableElements = modal.querySelectorAll(
                    'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
                );
                if (focusableElements.length > 0) {
                    focusableElements[0].focus();
                }
            }
        },

        close(modalId) {
            const modal = document.getElementById(modalId);
            if (modal) {
                modal.classList.add('hidden');
                document.body.classList.remove('overflow-hidden');
            }
        },

        init() {
            // Close modal when clicking outside
            document.addEventListener('click', (e) => {
                if (e.target.classList.contains('dialog-overlay')) {
                    const modal = e.target.closest('[id]');
                    if (modal) {
                        this.close(modal.id);
                    }
                }
            });

            // Close modal with escape key
            document.addEventListener('keydown', (e) => {
                if (e.key === 'Escape') {
                    const openModal = document.querySelector('.dialog-overlay:not(.hidden)');
                    if (openModal) {
                        this.close(openModal.id);
                    }
                }
            });
        }
    },

    // Initialize the application
    init() {
        console.log('ServiceHub app initializing...');
        
        // Initialize modules
        this.search.init();
        this.modal.init();
        
        // Global event listeners
        this.initGlobalEvents();
        
        console.log('ServiceHub app initialized');
    },

    initGlobalEvents() {
        // Enhanced form submission
        document.addEventListener('submit', (e) => {
            if (e.target.classList.contains('validate-form')) {
                if (!this.forms.validateForm(e.target)) {
                    e.preventDefault();
                    this.utils.showNotification('Please fix the errors in the form', 'error');
                }
            }
        });

        // Confirm dialogs
        document.addEventListener('click', (e) => {
            if (e.target.hasAttribute('data-confirm')) {
                const message = e.target.getAttribute('data-confirm');
                if (!confirm(message)) {
                    e.preventDefault();
                }
            }
        });

        // Auto-resize textareas
        document.addEventListener('input', (e) => {
            if (e.target.tagName === 'TEXTAREA' && e.target.hasAttribute('data-auto-resize')) {
                e.target.style.height = 'auto';
                e.target.style.height = (e.target.scrollHeight) + 'px';
            }
        });
    }
};

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    ServiceHub.init();
});

// Export for potential module usage
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ServiceHub;
}