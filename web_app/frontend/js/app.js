/**
 * NutriSip Premium Frontend Application
 * Complete JavaScript for the holographic/premium interface
 */

// API Configuration
const API_BASE = '/api/v1';

// Global variables
let currentPage = 'home';
let currentItems = [];
let currentPageNum = 1;
const itemsPerPage = 12;

// ============================================
// Utility Functions
// ============================================

function showLoading() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) overlay.style.display = 'flex';
}

function hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) overlay.style.display = 'none';
}

function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<i class="fas fa-${type === 'error' ? 'exclamation-circle' : 'check-circle'}"></i> ${message}`;
    toast.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        padding: 12px 20px;
        border-radius: 12px;
        background: ${type === 'error' ? '#ef4444' : '#10b981'};
        color: white;
        z-index: 10000;
        font-size: 0.85rem;
        font-weight: 500;
        display: flex;
        align-items: center;
        gap: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        animation: slideInRight 0.3s ease;
    `;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}

async function apiCall(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE}${endpoint}`, {
            headers: { 'Content-Type': 'application/json' },
            ...options
        });
        if (!response.ok) throw new Error(`API Error: ${response.status}`);
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        showToast(error.message, 'error');
        return null;
    }
}

function showPage(pageName) {
    // Hide all pages
    document.querySelectorAll('.page').forEach(page => {
        page.classList.remove('active');
    });
    
    // Show selected page
    const targetPage = document.getElementById(`${pageName}Page`);
    if (targetPage) targetPage.classList.add('active');
    
    // Update nav links
    document.querySelectorAll('.nav-item').forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('data-page') === pageName) {
            link.classList.add('active');
        }
    });
    
    currentPage = pageName;
    
    // Load page data
    if (pageName === 'home') loadHomeData();
    if (pageName === 'explore') loadExploreData();
    if (pageName === 'filter') loadFilterData();
}

// ============================================
// Home Page Functions
// ============================================

async function loadHomeData() {
    showLoading();
    try {
        // Load statistics
        const stats = await apiCall('/statistics');
        if (stats) {
            document.getElementById('totalItems').textContent = stats.total_items?.toLocaleString() || '0';
            document.getElementById('totalCountries').textContent = stats.countries || Object.keys(stats.countries || {}).length || '0';
            document.getElementById('avgHealth').textContent = Math.round(stats.avg_health_score || 0);
            document.getElementById('avgPrice').textContent = Math.round(stats.avg_price || 0);
        }
        
        // Load categories
        const categories = await apiCall('/categories');
        if (categories && categories.categories) {
            const grid = document.getElementById('categoriesGrid');
            if (grid) {
                grid.innerHTML = '';
                Object.entries(categories.categories).forEach(([name, count]) => {
                    grid.innerHTML += `
                        <div class="category-premium" onclick="filterByCategory('${name}')">
                            <div class="category-icon">${getCategoryIcon(name)}</div>
                            <div class="category-name">${name}</div>
                            <div class="category-count">${count} items</div>
                        </div>
                    `;
                });
            }
        }
        
        // Load random/popular items
        const randomItems = await apiCall('/random?count=6');
        if (randomItems) {
            renderPremiumItems(randomItems, 'popularItems');
        }
    } catch (error) {
        console.error('Error loading home data:', error);
    } finally {
        hideLoading();
    }
}

function getCategoryIcon(category) {
    const icons = {
        'Soup': '🍜', 'Tea': '🍵', 'Coffee': '☕', 
        'Smoothie': '🥤', 'Juice': '🧃', 'Milkshake': '🥛',
        'Detox Water': '💧'
    };
    return icons[category] || '🍽️';
}

// ============================================
// Premium Item Rendering
// ============================================

function renderPremiumItems(items, containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    if (!items || items.length === 0) {
        container.innerHTML = '<div style="text-align:center; padding:2rem;">No items found</div>';
        return;
    }
    
    container.innerHTML = items.map(item => `
        <div class="item-premium" onclick="showItemDetails('${item.item_id}')">
            <div class="item-image">
                <div style="font-size:3rem; display:flex; align-items:center; justify-content:center; height:100%;">
                    ${getCategoryIcon(item.category)}
                </div>
            </div>
            <div class="item-info">
                <h3 class="item-title">${escapeHtml(item.item_name) || 'Unknown'}</h3>
                <div class="item-meta">
                    <span class="item-category">${item.category || 'N/A'}</span>
                    <span class="item-health health-${getHealthClass(item.health_score)}">⭐ ${item.health_score || 0}</span>
                </div>
                <div class="item-price">PKR ${item.price_pkr || 0}</div>
                <button class="item-btn" onclick="event.stopPropagation(); showItemDetails('${item.item_id}')">View Details</button>
            </div>
        </div>
    `).join('');
}

function getHealthClass(score) {
    if (score >= 80) return 'high';
    if (score >= 60) return 'medium';
    return 'low';
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ============================================
// Explore Page Functions
// ============================================

async function loadExploreData(page = 1) {
    showLoading();
    currentPageNum = page;
    try {
        const searchTerm = document.getElementById('searchInput')?.value || '';
        let url = `/search?q=${encodeURIComponent(searchTerm || '*')}&limit=${itemsPerPage}`;
        
        const results = await apiCall(url);
        if (results) {
            currentItems = results;
            renderPremiumItems(results, 'exploreGrid');
            renderPagination(results.length, page);
        }
    } catch (error) {
        console.error('Error loading explore data:', error);
    } finally {
        hideLoading();
    }
}

function renderPagination(total, currentPage) {
    const pagination = document.getElementById('pagination');
    if (!pagination) return;
    
    const totalPages = Math.ceil(total / itemsPerPage);
    if (totalPages <= 1) {
        pagination.innerHTML = '';
        return;
    }
    
    let html = '<div class="pagination-controls-3d">';
    if (currentPage > 1) {
        html += `<button onclick="loadExploreData(${currentPage - 1})">← Previous</button>`;
    }
    html += `<span>Page ${currentPage} of ${totalPages}</span>`;
    if (currentPage < totalPages) {
        html += `<button onclick="loadExploreData(${currentPage + 1})">Next →</button>`;
    }
    html += '</div>';
    pagination.innerHTML = html;
}

// ============================================
// Recommendations Page Functions
// ============================================

async function loadRecommendations() {
    showLoading();
    try {
        const categories = Array.from(document.querySelectorAll('#categoryPrefs input:checked')).map(cb => cb.value);
        const allergies = Array.from(document.querySelectorAll('#allergyPrefs input:checked')).map(cb => cb.value);
        const maxPrice = parseInt(document.getElementById('maxPrice')?.value || 1000);
        const minHealth = parseInt(document.getElementById('minHealth')?.value || 50);
        const ageGroup = document.getElementById('ageGroup')?.value || null;
        
        const request = {
            user_preferences: { preferred_categories: categories },
            user_allergies: allergies,
            max_price: maxPrice,
            min_health_score: minHealth,
            age_group: ageGroup,
            top_k: 12
        };
        
        const results = await apiCall('/recommend', {
            method: 'POST',
            body: JSON.stringify(request)
        });
        
        const grid = document.getElementById('recommendationsGrid');
        if (grid) {
            if (results && results.length > 0) {
                renderPremiumItems(results, 'recommendationsGrid');
            } else {
                grid.innerHTML = '<div style="text-align:center; padding:2rem;">No recommendations found. Try adjusting your filters.</div>';
            }
        }
    } catch (error) {
        console.error('Error loading recommendations:', error);
    } finally {
        hideLoading();
    }
}

// ============================================
// Filter Page Functions
// ============================================

async function loadFilterData() {
    showLoading();
    try {
        const results = await apiCall('/random?count=12');
        if (results) {
            renderPremiumItems(results, 'filterResults');
            document.getElementById('resultCount').textContent = results.length;
        }
    } catch (error) {
        console.error('Error loading filter data:', error);
    } finally {
        hideLoading();
    }
}

async function applyFilters() {
    showLoading();
    try {
        // Get selected categories
        const categories = Array.from(document.querySelectorAll('#filterCategories span.active')).map(el => el.dataset.value);
        const cuisines = Array.from(document.querySelectorAll('#filterCuisines span.active')).map(el => el.dataset.value);
        const prepTimes = Array.from(document.querySelectorAll('#prepTimes span.active')).map(el => parseInt(el.dataset.value));
        const dietary = Array.from(document.querySelectorAll('#dietary span.active')).map(el => el.dataset.value);
        
        const minHealth = parseInt(document.getElementById('healthMin')?.value || 0);
        const maxHealth = parseInt(document.getElementById('healthMax')?.value || 100);
        const minPrice = parseInt(document.getElementById('priceMin')?.value || 0);
        const maxPrice = parseInt(document.getElementById('priceMax')?.value || 2000);
        
        const filters = { 
            categories, 
            cuisines,
            min_health_score: minHealth,
            max_health_score: maxHealth,
            min_price: minPrice,
            max_price: maxPrice,
            max_prep_time: prepTimes.length ? Math.max(...prepTimes) : null,
            dietary
        };
        
        const results = await apiCall('/filter', {
            method: 'POST',
            body: JSON.stringify(filters)
        });
        
        if (results) {
            renderPremiumItems(results, 'filterResults');
            document.getElementById('resultCount').textContent = results.length;
        }
    } catch (error) {
        console.error('Error applying filters:', error);
    } finally {
        hideLoading();
    }
}

function resetFilters() {
    // Clear all active chips
    document.querySelectorAll('.chip-group span.active').forEach(chip => {
        chip.classList.remove('active');
    });
    
    // Reset sliders
    const healthMin = document.getElementById('healthMin');
    const healthMax = document.getElementById('healthMax');
    const priceMin = document.getElementById('priceMin');
    const priceMax = document.getElementById('priceMax');
    
    if (healthMin) healthMin.value = 0;
    if (healthMax) healthMax.value = 100;
    if (priceMin) priceMin.value = 0;
    if (priceMax) priceMax.value = 2000;
    
    document.getElementById('healthMinVal').textContent = '0';
    document.getElementById('healthMaxVal').textContent = '100';
    document.getElementById('priceMinVal').textContent = '₨ 0';
    document.getElementById('priceMaxVal').textContent = '₨ 2000';
    
    applyFilters();
}

function filterByCategory(category) {
    showPage('filter');
    setTimeout(() => {
        document.querySelectorAll('#filterCategories span').forEach(chip => {
            if (chip.dataset.value === category) {
                chip.classList.add('active');
            }
        });
        applyFilters();
    }, 100);
}

// ============================================
// Chip Selection Initialization
// ============================================

function initChips() {
    document.querySelectorAll('.chip-group span').forEach(chip => {
        chip.addEventListener('click', function(e) {
            e.stopPropagation();
            this.classList.toggle('active');
        });
    });
    
    // Dual range sliders
    const healthMin = document.getElementById('healthMin');
    const healthMax = document.getElementById('healthMax');
    const priceMin = document.getElementById('priceMin');
    const priceMax = document.getElementById('priceMax');
    
    if (healthMin && healthMax) {
        healthMin.addEventListener('input', () => {
            if (parseInt(healthMin.value) > parseInt(healthMax.value)) {
                healthMin.value = healthMax.value;
            }
            document.getElementById('healthMinVal').textContent = healthMin.value;
        });
        healthMax.addEventListener('input', () => {
            if (parseInt(healthMax.value) < parseInt(healthMin.value)) {
                healthMax.value = healthMin.value;
            }
            document.getElementById('healthMaxVal').textContent = healthMax.value;
        });
    }
    
    if (priceMin && priceMax) {
        priceMin.addEventListener('input', () => {
            if (parseInt(priceMin.value) > parseInt(priceMax.value)) {
                priceMin.value = priceMax.value;
            }
            document.getElementById('priceMinVal').textContent = `₨ ${priceMin.value}`;
        });
        priceMax.addEventListener('input', () => {
            if (parseInt(priceMax.value) < parseInt(priceMin.value)) {
                priceMax.value = priceMin.value;
            }
            document.getElementById('priceMaxVal').textContent = `₨ ${priceMax.value}`;
        });
    }
}

// ============================================
// Item Details Modal
// ============================================

async function showItemDetails(itemId) {
    showLoading();
    try {
        const item = await apiCall(`/item/${itemId}`);
        if (!item) throw new Error('Item not found');
        
        const modal = document.createElement('div');
        modal.className = 'modal';
        modal.innerHTML = `
            <div class="modal-overlay" onclick="this.parentElement.remove()"></div>
            <div class="modal-container">
                <div class="modal-header">
                    <h2>${escapeHtml(item.item_name)}</h2>
                    <button class="modal-close" onclick="this.closest('.modal').remove()">×</button>
                </div>
                <div class="modal-body">
                    <div class="modal-icon">${getCategoryIcon(item.category)}</div>
                    <div class="modal-info">
                        <p><strong>Category:</strong> ${item.category}</p>
                        <p><strong>Cuisine:</strong> ${item.cuisine_origin || item.country || 'Global'}</p>
                        <p><strong>⭐ Health Score:</strong> ${item.health_score || 0}/100</p>
                        <p><strong>💰 Price:</strong> PKR ${item.price_pkr || 0}</p>
                        <p><strong>⏱️ Prep Time:</strong> ${item.preparation_time_minutes || 'N/A'} min</p>
                        <p><strong>🔥 Calories:</strong> ${item.calories_per_serving || 'N/A'} kcal</p>
                        <p><strong>⚠️ Allergens:</strong> ${getAllergenText(item)}</p>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn-gradient" onclick="this.closest('.modal').remove()">Close</button>
                </div>
            </div>
        `;
        document.body.appendChild(modal);
    } catch (error) {
        console.error('Error showing item details:', error);
        showToast('Failed to load item details', 'error');
    } finally {
        hideLoading();
    }
}

function getAllergenText(item) {
    const allergens = [];
    if (item.contains_dairy === 'Yes') allergens.push('🥛 Dairy');
    if (item.contains_nuts === 'Yes') allergens.push('🥜 Nuts');
    if (item.contains_gluten === 'Yes') allergens.push('🌾 Gluten');
    return allergens.length > 0 ? allergens.join(', ') : '✅ None';
}

// ============================================
// Event Listeners & Initialization
// ============================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('NutriSip Premium UI loaded');
    
    // Navigation
    document.querySelectorAll('.nav-item').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const page = link.getAttribute('data-page');
            if (page) showPage(page);
        });
    });
    
    // Search
    const searchBtn = document.getElementById('searchBtn');
    const searchInput = document.getElementById('searchInput');
    if (searchBtn) {
        searchBtn.addEventListener('click', () => {
            showPage('explore');
            loadExploreData();
        });
    }
    if (searchInput) {
        searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                showPage('explore');
                loadExploreData();
            }
        });
    }
    
    // Recommendations
    const getRecsBtn = document.getElementById('getRecsBtn');
    if (getRecsBtn) {
        getRecsBtn.addEventListener('click', loadRecommendations);
    }
    
    // Apply Filters
    const applyFiltersBtn = document.getElementById('applyFilters');
    if (applyFiltersBtn) {
        applyFiltersBtn.addEventListener('click', applyFilters);
    }
    
    // Reset Filters
    const resetBtn = document.getElementById('resetFilters');
    if (resetBtn) {
        resetBtn.addEventListener('click', resetFilters);
    }
    
    // Range value displays
    const maxPriceSlider = document.getElementById('maxPrice');
    const minHealthSlider = document.getElementById('minHealth');
    
    if (maxPriceSlider) {
        maxPriceSlider.addEventListener('input', (e) => {
            document.getElementById('maxPriceValue').textContent = `₨ ${e.target.value}`;
        });
    }
    if (minHealthSlider) {
        minHealthSlider.addEventListener('input', (e) => {
            document.getElementById('minHealthValue').textContent = `${e.target.value}%`;
        });
    }
    
    // Category checkboxes
    const categories = ['Soup', 'Tea', 'Coffee', 'Smoothie', 'Juice', 'Milkshake'];
    const categoryContainer = document.getElementById('categoryPrefs');
    if (categoryContainer) {
        categoryContainer.innerHTML = categories.map(cat => `
            <label><input type="checkbox" value="${cat}"> ${cat}</label>
        `).join('');
    }
    
    // Allergy checkboxes
    const allergies = ['dairy', 'nuts', 'gluten'];
    const allergyContainer = document.getElementById('allergyPrefs');
    if (allergyContainer) {
        allergyContainer.innerHTML = allergies.map(all => `
            <label><input type="checkbox" value="${all}"> ${all.charAt(0).toUpperCase() + all.slice(1)}</label>
        `).join('');
    }
    
    // Theme toggle
    const themeToggle = document.getElementById('themeToggle');
    if (themeToggle) {
        themeToggle.addEventListener('click', () => {
            document.body.classList.toggle('light-mode');
            themeToggle.innerHTML = document.body.classList.contains('light-mode') ? 
                '<i class="fas fa-sun"></i>' : '<i class="fas fa-moon"></i>';
        });
    }
    
    // Initialize chips
    initChips();
    
    // Load initial data
    loadHomeData();
});

// Make functions global
window.showPage = showPage;
window.showItemDetails = showItemDetails;
window.filterByCategory = filterByCategory;
window.loadExploreData = loadExploreData;
window.loadRecommendations = loadRecommendations;
window.applyFilters = applyFilters;
window.resetFilters = resetFilters;