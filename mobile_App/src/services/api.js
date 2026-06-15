/**
 * API Service for Mobile App
 */
import AsyncStorage from '@react-native-async-storage/async-storage';

// API Configuration
const API_BASE = 'http://localhost:8000/api/v1';

// Helper function for timeout
const fetchWithTimeout = (url, options = {}, timeout = 10000) => {
  return Promise.race([
    fetch(url, options),
    new Promise((_, reject) =>
      setTimeout(() => reject(new Error('Request timeout')), timeout)
    ),
  ]);
};

// API functions
const api = {
  // Get items
  getItems: async (page = 1, perPage = 20, category = null, search = null) => {
    let url = `${API_BASE}/items?page=${page}&per_page=${perPage}`;
    if (category) url += `&category=${category}`;
    if (search) url += `&search=${encodeURIComponent(search)}`;
    
    const response = await fetchWithTimeout(url);
    return response.json();
  },

  // Get single item
  getItem: async (itemId) => {
    const response = await fetchWithTimeout(`${API_BASE}/item/${itemId}`);
    return response.json();
  },

  // Get recommendations
  getRecommendations: async (itemId = null, allergies = [], topK = 10) => {
    const response = await fetchWithTimeout(`${API_BASE}/recommend`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ item_id: itemId, user_allergies: allergies, top_k: topK }),
    });
    return response.json();
  },

  // Get similar items
  getSimilarItems: async (itemId, topK = 5) => {
    const response = await fetchWithTimeout(`${API_BASE}/recommend/similar/${itemId}?top_k=${topK}`);
    return response.json();
  },

  // Get healthy recommendations
  getHealthyRecommendations: async (minHealth = 70, topK = 10) => {
    const response = await fetchWithTimeout(`${API_BASE}/recommend/healthy?min_health_score=${minHealth}&top_k=${topK}`);
    return response.json();
  },

  // Get budget recommendations
  getBudgetRecommendations: async (maxPrice = 500, topK = 10) => {
    const response = await fetchWithTimeout(`${API_BASE}/recommend/budget?max_price=${maxPrice}&top_k=${topK}`);
    return response.json();
  },

  // Search items
  searchItems: async (query, limit = 20) => {
    const response = await fetchWithTimeout(`${API_BASE}/search?q=${encodeURIComponent(query)}&limit=${limit}`);
    return response.json();
  },

  // Filter items
  filterItems: async (filters) => {
    const response = await fetchWithTimeout(`${API_BASE}/filter`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(filters),
    });
    return response.json();
  },

  // Get categories
  getCategories: async () => {
    const response = await fetchWithTimeout(`${API_BASE}/categories`);
    return response.json();
  },

  // Get statistics
  getStatistics: async () => {
    const response = await fetchWithTimeout(`${API_BASE}/statistics`);
    return response.json();
  },

  // Get user preferences
  getUserPreferences: async (userId = 'default') => {
    const response = await fetchWithTimeout(`${API_BASE}/user/preferences?user_id=${userId}`);
    return response.json();
  },

  // Save user preferences
  saveUserPreferences: async (preferences, userId = 'default') => {
    const response = await fetchWithTimeout(`${API_BASE}/user/preferences`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...preferences, user_id: userId }),
    });
    return response.json();
  },
};

export { api, API_BASE, fetchWithTimeout };