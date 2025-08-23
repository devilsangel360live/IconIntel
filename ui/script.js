// Icon Intelligence Portal - Frontend JavaScript
class IconPortal {
    constructor() {
        this.apiBase = 'http://localhost:8000';
        this.currentPage = 1;
        this.itemsPerPage = 24;
        this.currentFilters = {
            categories: [], // Changed from single category to array
            shapes: [],     // Changed from single shape to array
            complexities: [], // Changed from single complexity to array
            search: ''
        };
        this.icons = [];
        this.totalIcons = 0;
        this.filteredTotalIcons = 0;
        
        this.init();
    }

    async init() {
        await this.loadStats();
        await this.loadIcons();
        this.setupEventListeners();
        this.populateFilters();
    }

    async loadStats() {
        try {
            const response = await fetch(`${this.apiBase}/stats`);
            const data = await response.json();
            
            this.totalIcons = data.database_stats.total_icons;
            document.getElementById('iconCount').textContent = this.totalIcons;
            document.getElementById('resultsCount').textContent = this.totalIcons;
            
            // Store stats for filters
            this.stats = data.database_stats;
        } catch (error) {
            console.error('Failed to load stats:', error);
        }
    }

    async loadIcons(page = 1, filters = {}) {
        try {
            const offset = (page - 1) * this.itemsPerPage;
            let url = `${this.apiBase}/browse?limit=${this.itemsPerPage}&offset=${offset}`;
            
            // Add filters
            if (filters.categories && filters.categories.length > 0) url += `&category=${filters.categories.join(',')}`;
            if (filters.shapes && filters.shapes.length > 0) url += `&shape=${filters.shapes.join(',')}`;
            if (filters.complexities && filters.complexities.length > 0) url += `&complexity=${filters.complexities.join(',')}`;
            
            const response = await fetch(url);
            const data = await response.json();
            
            console.log('API Response debug:', {
                url: url,
                filters: filters,
                resultsCount: data.results.length,
                pagination: data.pagination,
                totalResults: data.pagination?.total_results
            });
            
            this.icons = data.results;
            this.currentPage = page;
            this.currentFilters = { ...this.currentFilters, ...filters };
            
            // For filtered results, we need to get the total count from the API response
            // Since we're now using AND logic, the API will return the correct filtered count
            if (filters.categories && filters.categories.length > 0 || filters.shapes && filters.shapes.length > 0 || filters.complexities && filters.complexities.length > 0) {
                // Use the total_results from the API response for accurate count
                this.filteredTotalIcons = data.pagination?.total_results || this.icons.length;
                
                console.log('Filter debug:', {
                    filters: filters,
                    apiTotalResults: data.pagination?.total_results,
                    iconsLength: this.icons.length,
                    finalTotal: this.filteredTotalIcons
                });
            } else {
                // No filters, use total database count
                this.filteredTotalIcons = this.totalIcons;
            }
            
            this.renderIcons();
            this.renderPagination();
            this.updateResultsCount();
            
            // Update filter counts to show intersection counts
            if (filters.categories && filters.categories.length > 0 || 
                filters.shapes && filters.shapes.length > 0 || 
                filters.complexities && filters.complexities.length > 0) {
                await this.updateFilterCounts(filters);
            } else {
                // No filters - reset all counts to original database values
                this.resetFilterTypeCounts('category');
                this.resetFilterTypeCounts('shape');
                this.resetFilterTypeCounts('complexity');
            }
            
        } catch (error) {
            console.error('Failed to load icons:', error);
        }
    }

    async searchIcons(query, page = 1) {
        try {
            const offset = (page - 1) * this.itemsPerPage;
            const url = `${this.apiBase}/search?q=${encodeURIComponent(query)}&limit=${this.itemsPerPage}`;
            
            const response = await fetch(url);
            const data = await response.json();
            
            this.icons = data.results;
            this.currentPage = page;
            this.currentFilters.search = query;
            
            // For search results, use the total results from the response
            this.filteredTotalIcons = data.total_results || this.icons.length;
            
            this.renderIcons();
            this.renderPagination();
            this.updateResultsCount();
            
        } catch (error) {
            console.error('Failed to search icons:', error);
        }
    }

    renderIcons() {
        const grid = document.getElementById('iconGrid');
        grid.innerHTML = '';
        
        if (this.icons.length === 0) {
            grid.innerHTML = `
                <div class="no-results">
                    <h3>No icons found</h3>
                    <p>Try adjusting your search or filters</p>
                </div>
            `;
            return;
        }
        
        this.icons.forEach(icon => {
            const iconElement = this.createIconElement(icon);
            grid.appendChild(iconElement);
        });
    }

    createIconElement(icon) {
        const div = document.createElement('div');
        div.className = 'icon-item';
        div.innerHTML = `
            <img src="${this.apiBase}/icons/${icon.filename}" alt="${icon.caption}" loading="lazy">
            <div class="icon-name">${this.truncateText(icon.caption, 40)}</div>
        `;
        
        div.addEventListener('click', () => this.showIconModal(icon));
        return div;
    }

    renderPagination() {
        const pagination = document.getElementById('pagination');
        const totalPages = Math.ceil(this.filteredTotalIcons / this.itemsPerPage);
        
        console.log('Pagination Debug:', {
            filteredTotalIcons: this.filteredTotalIcons,
            itemsPerPage: this.itemsPerPage,
            totalPages: totalPages,
            currentPage: this.currentPage
        });
        
        if (totalPages <= 1) {
            pagination.innerHTML = '';
            return;
        }
        
        // Ensure current page is within valid range
        if (this.currentPage > totalPages) {
            this.currentPage = totalPages;
        }
        
        let paginationHTML = '';
        
        // Previous button
        paginationHTML += `
            <button class="pagination-btn" ${this.currentPage === 1 ? 'disabled' : ''} 
                    onclick="iconPortal.goToPage(${this.currentPage - 1})">
                Previous
            </button>
        `;
        
        // Page numbers - only show valid pages
        const startPage = Math.max(1, this.currentPage - 2);
        const endPage = Math.min(totalPages, this.currentPage + 2);
        
        for (let i = startPage; i <= endPage; i++) {
            paginationHTML += `
                <button class="pagination-btn ${i === this.currentPage ? 'active' : ''}" 
                        onclick="iconPortal.goToPage(${i})">
                    ${i}
                </button>
            `;
        }
        
        // Next button
        paginationHTML += `
            <button class="pagination-btn" ${this.currentPage === totalPages ? 'disabled' : ''} 
                    onclick="iconPortal.goToPage(${this.currentPage + 1})">
                Next
            </button>
        `;
        
        pagination.innerHTML = paginationHTML;
    }

    async goToPage(page) {
        const totalPages = Math.ceil(this.filteredTotalIcons / this.itemsPerPage);
        
        // Validate page number
        if (page < 1 || page > totalPages) {
            console.warn(`Invalid page number: ${page}. Total pages: ${totalPages}`);
            return;
        }
        
        if (this.currentFilters.search) {
            await this.searchIcons(this.currentFilters.search, page);
        } else {
            await this.loadIcons(page, this.currentFilters);
        }
    }

    populateFilters() {
        if (!this.stats) return;
        
        // Categories
        const categoryFilters = document.getElementById('categoryFilters');
        Object.entries(this.stats.category_counts).forEach(([category, count]) => {
            const item = this.createFilterItem(category, count, 'category');
            categoryFilters.appendChild(item);
        });
        
        // Shapes
        const shapeFilters = document.getElementById('shapeFilters');
        Object.entries(this.stats.shape_counts).forEach(([shape, count]) => {
            const item = this.createFilterItem(shape, count, 'shape');
            shapeFilters.appendChild(item);
        });
        
        // Complexity
        const complexityFilters = document.getElementById('complexityFilters');
        Object.entries(this.stats.complexity_counts).forEach(([complexity, count]) => {
            const item = this.createFilterItem(complexity, count, 'complexity');
            complexityFilters.appendChild(item);
        });
    }

    createFilterItem(value, count, filterType) {
        const div = document.createElement('div');
        div.className = 'filter-item';
        div.innerHTML = `
            <input type="checkbox" id="${filterType}_${value}" value="${value}">
            <label for="${filterType}_${value}">${this.capitalizeFirst(value)}</label>
            <span class="count">${count}</span>
        `;
        
        div.querySelector('input').addEventListener('change', (e) => {
            this.handleFilterChange(filterType, e.target.value, e.target.checked);
        });
        
        return div;
    }

    async handleFilterChange(filterType, value, isChecked) {
        const filters = { ...this.currentFilters };
        
        if (filterType === 'category') {
            if (isChecked) {
                // Add category if not already present
                if (!filters.categories.includes(value)) {
                    filters.categories = [...filters.categories, value];
                }
            } else {
                // Remove category
                filters.categories = filters.categories.filter(cat => cat !== value);
            }
        } else if (filterType === 'shape') {
            if (isChecked) {
                // Add shape if not already present
                if (!filters.shapes.includes(value)) {
                    filters.shapes = [...filters.shapes, value];
                }
            } else {
                // Remove shape
                filters.shapes = filters.shapes.filter(shape => shape !== value);
            }
        } else if (filterType === 'complexity') {
            if (isChecked) {
                // Add complexity if not already present
                if (!filters.complexities.includes(value)) {
                    filters.complexities = [...filters.complexities, value];
                }
            } else {
                // Remove complexity
                filters.complexities = filters.complexities.filter(comp => comp !== value);
            }
        }
        
        // Reset to first page when filters change
        await this.loadIcons(1, filters);
        
        // Update filter counts to show intersection counts
        await this.updateFilterCounts(filters);
    }

    async handleSearch() {
        const query = document.getElementById('searchInput').value.trim();
        
        if (query === '') {
            await this.loadIcons(1, {});
            // Reset filter counts when clearing search
            this.resetFilterTypeCounts('category');
            this.resetFilterTypeCounts('shape');
            this.resetFilterTypeCounts('complexity');
        } else {
            await this.searchIcons(query, 1);
        }
    }

    showIconModal(icon) {
        const modal = document.getElementById('iconModal');
        const modalImage = document.getElementById('modalIconImage');
        const modalTitle = document.getElementById('modalTitle');
        const modalFilename = document.getElementById('modalFilename');
        const modalCategory = document.getElementById('modalCategory');
        const modalShape = document.getElementById('modalShape');
        const modalComplexity = document.getElementById('modalComplexity');
        const modalTags = document.getElementById('modalTags');
        
        // Set modal content
        modalImage.src = `${this.apiBase}/icons/${icon.filename}`;
        modalTitle.textContent = icon.caption;
        modalFilename.textContent = icon.filename;
        modalCategory.textContent = icon.business_category || 'N/A';
        modalShape.textContent = icon.primary_shape || 'N/A';
        modalComplexity.textContent = icon.complexity_level || 'N/A';
        
        // Render tags
        modalTags.innerHTML = '';
        if (icon.all_tags) {
            icon.all_tags.forEach(tag => {
                const tagElement = document.createElement('div');
                tagElement.className = 'tag';
                tagElement.textContent = tag;
                modalTags.appendChild(tagElement);
            });
        }
        
        modal.classList.add('show');
    }

    hideIconModal() {
        const modal = document.getElementById('iconModal');
        modal.classList.remove('show');
    }

    setupEventListeners() {
        // Search
        const searchInput = document.getElementById('searchInput');
        let searchTimeout;
        
        searchInput.addEventListener('input', (e) => {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                this.handleSearch();
            }, 500);
        });
        
        // Search button
        document.querySelector('.search-btn').addEventListener('click', () => {
            this.handleSearch();
        });
        
        // Modal close
        document.getElementById('modalClose').addEventListener('click', () => {
            this.hideIconModal();
        });
        
        // Modal backdrop click
        document.getElementById('iconModal').addEventListener('click', (e) => {
            if (e.target.id === 'iconModal') {
                this.hideIconModal();
            }
        });
        
        // View options
        document.querySelectorAll('.view-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                document.querySelectorAll('.view-btn').forEach(b => b.classList.remove('active'));
                e.target.classList.add('active');
                
                const view = e.target.dataset.view;
                this.changeView(view);
            });
        });
        
        // Filter checkboxes
        document.getElementById('filterSolid').addEventListener('change', (e) => {
            this.handleStyleFilter('solid', e.target.checked);
        });
        
        document.getElementById('filterLine').addEventListener('change', (e) => {
            this.handleStyleFilter('line', e.target.checked);
        });
        
        // Modal backdrop click
        document.getElementById('iconModal').addEventListener('click', (e) => {
            if (e.target.id === 'iconModal') {
                this.hideIconModal();
            }
        });
    }

    changeView(view) {
        const grid = document.getElementById('iconGrid');
        
        if (view === 'list') {
            grid.style.gridTemplateColumns = '1fr';
            grid.classList.add('list-view');
        } else {
            grid.style.gridTemplateColumns = 'repeat(auto-fill, minmax(120px, 1fr))';
            grid.classList.remove('list-view');
        }
    }

    handleStyleFilter(style, enabled) {
        // This would integrate with your API's style filtering
        // For now, we'll just log the selection
        console.log(`${style} style filter: ${enabled}`);
    }

    updateResultsCount() {
        const count = this.filteredTotalIcons || this.icons.length;
        document.getElementById('resultsCount').textContent = count;
    }
    
    async updateFilterCounts(filters) {
        try {
            // Get all icons that match the current filters (excluding the filter type being updated)
            let baseResults = [];
            
            if (filters.categories && filters.categories.length > 0 || 
                filters.shapes && filters.shapes.length > 0 || 
                filters.complexities && filters.complexities.length > 0) {
                
                // Start with all icons and apply current filters
                const response = await fetch(`${this.apiBase}/browse?limit=1000`);
                const data = await response.json();
                baseResults = data.results;
                
                // Apply category filter if specified
                if (filters.categories && filters.categories.length > 0) {
                    baseResults = baseResults.filter(icon => 
                        filters.categories.includes(icon.business_category)
                    );
                }
                
                // Apply shape filter if specified
                if (filters.shapes && filters.shapes.length > 0) {
                    baseResults = baseResults.filter(icon => 
                        filters.shapes.includes(icon.primary_shape)
                    );
                }
                
                // Apply complexity filter if specified
                if (filters.complexities && filters.complexities.length > 0) {
                    baseResults = baseResults.filter(icon => 
                        filters.complexities.includes(icon.complexity_level)
                    );
                }
            }
            
            // Update category counts
            if (filters.categories && filters.categories.length > 0) {
                this.updateFilterTypeCounts('category', baseResults, filters);
            } else {
                this.resetFilterTypeCounts('category');
            }
            
            // Update shape counts
            if (filters.shapes && filters.shapes.length > 0) {
                this.updateFilterTypeCounts('shape', baseResults, filters);
            } else {
                this.resetFilterTypeCounts('shape');
            }
            
            // Update complexity counts
            if (filters.complexities && filters.complexities.length > 0) {
                this.updateFilterTypeCounts('complexity', baseResults, filters);
            } else {
                this.resetFilterTypeCounts('complexity');
            }
            
        } catch (error) {
            console.error('Failed to update filter counts:', error);
        }
    }
    
    updateFilterTypeCounts(filterType, baseResults, filters) {
        const filterContainer = document.getElementById(`${filterType}Filters`);
        if (!filterContainer) return;
        
        // Count icons by the filter type
        const counts = {};
        baseResults.forEach(icon => {
            let value;
            if (filterType === 'category') {
                value = icon.business_category;
            } else if (filterType === 'shape') {
                value = icon.primary_shape;
            } else if (filterType === 'complexity') {
                value = icon.complexity_level;
            }
            
            if (value) {
                counts[value] = (counts[value] || 0) + 1;
            }
        });
        
        // Update the count displays
        filterContainer.querySelectorAll('.filter-item').forEach(item => {
            const checkbox = item.querySelector('input');
            const countSpan = item.querySelector('.count');
            const value = checkbox.value;
            
            if (countSpan) {
                const count = counts[value] || 0;
                countSpan.textContent = count;
                
                // Visual feedback - dim items with 0 count
                if (count === 0) {
                    item.style.opacity = '0.5';
                    item.style.pointerEvents = 'none';
                } else {
                    item.style.opacity = '1';
                    item.style.pointerEvents = 'auto';
                }
            }
        });
    }
    
    resetFilterTypeCounts(filterType) {
        const filterContainer = document.getElementById(`${filterType}Filters`);
        if (!filterContainer) return;
        
        // Reset to original database counts
        filterContainer.querySelectorAll('.filter-item').forEach(item => {
            const countSpan = item.querySelector('.count');
            const value = item.querySelector('input').value;
            
            if (countSpan && this.stats) {
                let originalCount = 0;
                if (filterType === 'category') {
                    originalCount = this.stats.category_counts[value] || 0;
                } else if (filterType === 'shape') {
                    originalCount = this.stats.shape_counts[value] || 0;
                } else if (filterType === 'complexity') {
                    originalCount = this.stats.complexity_counts[value] || 0;
                }
                
                countSpan.textContent = originalCount;
                item.style.opacity = '1';
                item.style.pointerEvents = 'auto';
            }
        });
    }

    capitalizeFirst(str) {
        return str.charAt(0).toUpperCase() + str.slice(1);
    }

    truncateText(text, maxLength) {
        if (text.length <= maxLength) return text;
        return text.substring(0, maxLength) + '...';
    }
}

// Initialize the portal when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.iconPortal = new IconPortal();
});

// Add some utility functions
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Add loading states
function showLoading() {
    const grid = document.getElementById('iconGrid');
    grid.innerHTML = `
        <div class="loading">
            <div class="spinner"></div>
            <p>Loading icons...</p>
        </div>
    `;
}

function hideLoading() {
    // Loading will be hidden when icons are rendered
}

// Add error handling
function showError(message) {
    const grid = document.getElementById('iconGrid');
    grid.innerHTML = `
        <div class="error">
            <h3>Something went wrong</h3>
            <p>${message}</p>
            <button onclick="location.reload()">Try Again</button>
        </div>
    `;
}

// Add keyboard shortcuts
document.addEventListener('keydown', (e) => {
    // Escape to close modal
    if (e.key === 'Escape') {
        if (window.iconPortal) {
            window.iconPortal.hideIconModal();
        }
    }
    
    // Ctrl/Cmd + K to focus search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        document.getElementById('searchInput').focus();
    }
});

// Add intersection observer for lazy loading
if ('IntersectionObserver' in window) {
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.remove('lazy');
                observer.unobserve(img);
            }
        });
    });
    
    // Observe all images
    document.addEventListener('DOMContentLoaded', () => {
        const images = document.querySelectorAll('img[data-src]');
        images.forEach(img => imageObserver.observe(img));
    });
} 