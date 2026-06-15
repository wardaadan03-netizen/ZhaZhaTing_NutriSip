/**
 * NutriSip Recommendations Module
 * Handles AI-powered recommendation fetching and display
 */

const RecommendationsModule = (function() {
    // Private variables
    let currentRecommendations = [];
    let recommendationHistory = [];
    let isLoading = false;
    
    // Private methods
    async function fetchRecommendations(params) {
        if (isLoading) return [];
        isLoading = true;
        
        try {
            const response = await fetch('/api/v1/recommend', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(params)
            });
            
            if (!response.ok) throw new Error('Failed to fetch recommendations');
            const data = await response.json();
            currentRecommendations = data;
            recommendationHistory.push({
                timestamp: new Date().toISOString(),
                params: params,
                results: data
            });
            return data;
        } catch (error) {
            console.error('Recommendation error:', error);
            showToast(error.message, 'error');
            return [];
        } finally {
            isLoading = false;
        }
    }
    
    function renderRecommendations(containerId, recommendations) {
        const container = document.getElementById(containerId);
        if (!container) return;
        
        if (!recommendations || recommendations.length === 0) {
            container.innerHTML = `
                <div class="no-results">
                    <i class="fas fa-search"></i>
                    <p>No recommendations found</p>
                    <small>Try adjusting your filters or preferences</small>
                </div>
            `;
            return;
        }
        
        container.innerHTML = recommendations.map((rec, index) => `
            <div class="item-premium" onclick="RecommendationsModule.showDetails('${rec.item_id}')" style="animation-delay: ${index * 0.05}s">
                <div class="item-image">
                    <div style="font-size:3rem; display:flex; align-items:center; justify-content:center; height:100%;">
                        ${getCategoryIcon(rec.category)}
                    </div>
                </div>
                <div class="item-info">
                    <h3 class="item-title">${escapeHtml(rec.item_name) || 'Unknown'}</h3>
                    <div class="item-meta">
                        <span class="item-category">${rec.category || 'N/A'}</span>
                        <span class="item-health health-${getHealthClass(rec.health_score)}">⭐ ${rec.health_score || 0}</span>
                    </div>
                    <div class="item-price">PKR ${rec.price_pkr || 0}</div>
                    <div class="item-reason">💡 ${rec.reason || 'Recommended for you'}</div>
                    ${rec.substitutes ? `<div class="item-substitutes">🔄 ${Object.values(rec.substitutes).join(', ')}</div>` : ''}
                    <button class="item-btn" onclick="event.stopPropagation(); RecommendationsModule.showDetails('${rec.item_id}')">View Details</button>
                </div>
            </div>
        `).join('');
    }
    
    function getHealthClass(score) {
        if (score >= 80) return 'high';
        if (score >= 60) return 'medium';
        return 'low';
    }
    
    function getCategoryIcon(category) {
        const icons = {
            'Soup': '🍜', 'Tea': '🍵', 'Coffee': '☕', 
            'Smoothie': '🥤', 'Juice': '🧃', 'Milkshake': '🥛'
        };
        return icons[category] || '🍽️';
    }
    
    function escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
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
            display: flex;
            align-items: center;
            gap: 8px;
            animation: slideInRight 0.3s ease;
        `;
        document.body.appendChild(toast);
        setTimeout(() => toast.remove(), 3000);
    }
    
    // Public API
    return {
        async getRecommendations(params) {
            return await fetchRecommendations(params);
        },
        
        displayRecommendations(containerId, recommendations) {
            renderRecommendations(containerId, recommendations);
        },
        
        async getSimilarItems(itemId, topK = 5) {
            try {
                const response = await fetch(`/api/v1/recommend/similar/${itemId}?top_k=${topK}`);
                if (!response.ok) throw new Error('Failed to fetch similar items');
                return await response.json();
            } catch (error) {
                console.error('Similar items error:', error);
                return [];
            }
        },
        
        async getHealthyRecommendations(minScore = 70, topK = 10) {
            try {
                const response = await fetch(`/api/v1/recommend/healthy?min_health=${minScore}&top_k=${topK}`);
                if (!response.ok) throw new Error('Failed to fetch healthy recommendations');
                return await response.json();
            } catch (error) {
                console.error('Healthy recommendations error:', error);
                return [];
            }
        },
        
        async getBudgetRecommendations(maxPrice = 500, topK = 10) {
            try {
                const response = await fetch(`/api/v1/recommend/budget?max_price=${maxPrice}&top_k=${topK}`);
                if (!response.ok) throw new Error('Failed to fetch budget recommendations');
                return await response.json();
            } catch (error) {
                console.error('Budget recommendations error:', error);
                return [];
            }
        },
        
        async getAllergyFreeRecommendations(allergies, topK = 10) {
            try {
                const allergiesStr = allergies.join(',');
                const response = await fetch(`/api/v1/recommend/allergy-free?allergies=${encodeURIComponent(allergiesStr)}&top_k=${topK}`);
                if (!response.ok) throw new Error('Failed to fetch allergy-free recommendations');
                return await response.json();
            } catch (error) {
                console.error('Allergy-free recommendations error:', error);
                return [];
            }
        },
        
        async getItemDetails(itemId) {
            try {
                const response = await fetch(`/api/v1/item/${itemId}`);
                if (!response.ok) throw new Error('Item not found');
                return await response.json();
            } catch (error) {
                console.error('Item details error:', error);
                return null;
            }
        },
        
        async showDetails(itemId) {
            const item = await this.getItemDetails(itemId);
            if (!item) return;
            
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
                            <p><strong>⭐ Health Score:</strong> ${item.health_score || 0}/100</p>
                            <p><strong>💰 Price:</strong> PKR ${item.price_pkr || 0}</p>
                            <p><strong>⏱️ Prep Time:</strong> ${item.preparation_time_minutes || 'N/A'} min</p>
                            <p><strong>🔥 Calories:</strong> ${item.calories_per_serving || 'N/A'} kcal</p>
                            <p><strong>🍬 Sugar:</strong> ${item.sugar_g_per_serving || 'N/A'} g</p>
                            <p><strong>⚠️ Allergens:</strong> ${getAllergenText(item)}</p>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button class="btn-gradient" onclick="this.closest('.modal').remove()">Close</button>
                    </div>
                </div>
            `;
            document.body.appendChild(modal);
        },
        
        getCurrentRecommendations() {
            return currentRecommendations;
        },
        
        getRecommendationHistory() {
            return recommendationHistory;
        },
        
        clearHistory() {
            recommendationHistory = [];
        }
    };
})();

function getAllergenText(item) {
    const allergens = [];
    if (item.contains_dairy === 'Yes') allergens.push('🥛 Dairy');
    if (item.contains_nuts === 'Yes') allergens.push('🥜 Nuts');
    if (item.contains_gluten === 'Yes') allergens.push('🌾 Gluten');
    return allergens.length > 0 ? allergens.join(', ') : '✅ None';
}

// Export for use
window.RecommendationsModule = RecommendationsModule;