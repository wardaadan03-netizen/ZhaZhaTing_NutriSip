/**
 * Local Storage Service
 */
import AsyncStorage from '@react-native-async-storage/async-storage';

const STORAGE_KEYS = {
  USER_PREFERENCES: 'user_preferences',
  USER_ALLERGIES: 'user_allergies',
  RECENT_ITEMS: 'recent_items',
  FAVORITES: 'favorites',
  USER_NAME: 'user_name',
};

// Save data
const saveData = async (key, value) => {
  try {
    const jsonValue = JSON.stringify(value);
    await AsyncStorage.setItem(key, jsonValue);
    return true;
  } catch (error) {
    console.error('Error saving data:', error);
    return false;
  }
};

// Load data
const loadData = async (key) => {
  try {
    const jsonValue = await AsyncStorage.getItem(key);
    return jsonValue != null ? JSON.parse(jsonValue) : null;
  } catch (error) {
    console.error('Error loading data:', error);
    return null;
  }
};

// Remove data
const removeData = async (key) => {
  try {
    await AsyncStorage.removeItem(key);
    return true;
  } catch (error) {
    console.error('Error removing data:', error);
    return false;
  }
};

// Clear all data
const clearAll = async () => {
  try {
    await AsyncStorage.clear();
    return true;
  } catch (error) {
    console.error('Error clearing data:', error);
    return false;
  }
};

// User preferences
const saveUserPreferences = async (preferences) => {
  return saveData(STORAGE_KEYS.USER_PREFERENCES, preferences);
};

const loadUserPreferences = async () => {
  return loadData(STORAGE_KEYS.USER_PREFERENCES);
};

// User allergies
const saveUserAllergies = async (allergies) => {
  return saveData(STORAGE_KEYS.USER_ALLERGIES, allergies);
};

const loadUserAllergies = async () => {
  return loadData(STORAGE_KEYS.USER_ALLERGIES);
};

// Recent items
const addRecentItem = async (itemId) => {
  const recent = await loadData(STORAGE_KEYS.RECENT_ITEMS) || [];
  const filtered = recent.filter(id => id !== itemId);
  const updated = [itemId, ...filtered].slice(0, 20);
  return saveData(STORAGE_KEYS.RECENT_ITEMS, updated);
};

const loadRecentItems = async () => {
  return loadData(STORAGE_KEYS.RECENT_ITEMS) || [];
};

// Favorites
const addFavorite = async (itemId) => {
  const favorites = await loadData(STORAGE_KEYS.FAVORITES) || [];
  if (!favorites.includes(itemId)) {
    favorites.push(itemId);
    await saveData(STORAGE_KEYS.FAVORITES, favorites);
  }
  return favorites;
};

const removeFavorite = async (itemId) => {
  const favorites = await loadData(STORAGE_KEYS.FAVORITES) || [];
  const updated = favorites.filter(id => id !== itemId);
  await saveData(STORAGE_KEYS.FAVORITES, updated);
  return updated;
};

const loadFavorites = async () => {
  return loadData(STORAGE_KEYS.FAVORITES) || [];
};

const isFavorite = async (itemId) => {
  const favorites = await loadFavorites();
  return favorites.includes(itemId);
};

// Export all functions
const storage = {
  saveData,
  loadData,
  removeData,
  clearAll,
  saveUserPreferences,
  loadUserPreferences,
  saveUserAllergies,
  loadUserAllergies,
  addRecentItem,
  loadRecentItems,
  addFavorite,
  removeFavorite,
  loadFavorites,
  isFavorite,
  STORAGE_KEYS,
};

export default storage;