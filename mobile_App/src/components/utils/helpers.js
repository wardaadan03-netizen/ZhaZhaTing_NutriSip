/**
 * Helper Utilities for Mobile App
 */

// Format currency
const formatCurrency = (amount, currency = 'PKR') => {
  const symbols = { PKR: '₨', USD: '$', EUR: '€' };
  const symbol = symbols[currency] || currency;
  return `${symbol} ${amount.toLocaleString()}`;
};

// Format time (minutes to readable string)
const formatTime = (minutes) => {
  if (minutes < 60) return `${minutes} min`;
  const hours = Math.floor(minutes / 60);
  const mins = minutes % 60;
  return mins === 0 ? `${hours} hr` : `${hours} hr ${mins} min`;
};

// Get health category
const getHealthCategory = (score) => {
  if (score >= 85) return { label: 'Excellent', color: '#27ae60' };
  if (score >= 70) return { label: 'Good', color: '#2ecc71' };
  if (score >= 50) return { label: 'Average', color: '#f39c12' };
  return { label: 'Poor', color: '#e74c3c' };
};

// Get price tier
const getPriceTier = (price) => {
  if (price < 200) return { label: 'Budget', color: '#2ecc71' };
  if (price < 500) return { label: 'Economy', color: '#3498db' };
  if (price < 1000) return { label: 'Standard', color: '#f39c12' };
  if (price < 2000) return { label: 'Premium', color: '#e67e22' };
  return { label: 'Luxury', color: '#e74c3c' };
};

// Get difficulty color
const getDifficultyColor = (difficulty) => {
  const colors = { Easy: '#2ecc71', Medium: '#f39c12', Hard: '#e74c3c', Legendary: '#9b59b6' };
  return colors[difficulty] || '#95a5a6';
};

// Capitalize first letter
const capitalize = (str) => {
  if (!str) return '';
  return str.charAt(0).toUpperCase() + str.slice(1).toLowerCase();
};

// Truncate string
const truncate = (str, maxLength = 50) => {
  if (!str || str.length <= maxLength) return str;
  return str.substring(0, maxLength - 3) + '...';
};

// Debounce function
const debounce = (func, delay = 300) => {
  let timeout;
  return (...args) => {
    clearTimeout(timeout);
    timeout = setTimeout(() => func(...args), delay);
  };
};

// Validate email
const isValidEmail = (email) => {
  const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return regex.test(email);
};

// Generate random ID
const generateId = () => {
  return Date.now().toString(36) + Math.random().toString(36).substr(2);
};

// Format date
const formatDate = (date) => {
  if (!date) return '';
  const d = new Date(date);
  return d.toLocaleDateString('en-PK', { year: 'numeric', month: 'short', day: 'numeric' });
};

// Export all helpers
const helpers = {
  formatCurrency,
  formatTime,
  getHealthCategory,
  getPriceTier,
  getDifficultyColor,
  capitalize,
  truncate,
  debounce,
  isValidEmail,
  generateId,
  formatDate,
};

export default helpers;