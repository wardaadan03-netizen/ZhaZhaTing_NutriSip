/**
 * Home Screen - Main landing screen
 */
import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Image,
  RefreshControl,
  ActivityIndicator,
} from 'react-native';
import Icon from 'react-native-vector-icons/Ionicons';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { API_BASE, fetchWithTimeout } from '../services/api';

const HomeScreen = ({ navigation }) => {
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [stats, setStats] = useState({
    totalItems: 0,
    categories: 0,
    avgHealth: 0,
  });
  const [featuredItems, setFeaturedItems] = useState([]);
  const [categories, setCategories] = useState([]);
  const [userName, setUserName] = useState('Food Lover');

  useEffect(() => {
    loadUserData();
    loadHomeData();
  }, []);

  const loadUserData = async () => {
    try {
      const name = await AsyncStorage.getItem('userName');
      if (name) setUserName(name);
    } catch (error) {
      console.error('Error loading user data:', error);
    }
  };

  const loadHomeData = async () => {
    setLoading(true);
    try {
      // Load statistics
      const statsResponse = await fetchWithTimeout(`${API_BASE}/statistics`);
      if (statsResponse) {
        setStats({
          totalItems: statsResponse.total_items || 0,
          categories: Object.keys(statsResponse.categories || {}).length || 0,
          avgHealth: Math.round(statsResponse.health_score_stats?.mean || 0),
        });
      }

      // Load categories
      const categoriesResponse = await fetchWithTimeout(`${API_BASE}/categories`);
      if (categoriesResponse && categoriesResponse.categories) {
        const cats = Object.entries(categoriesResponse.categories)
          .slice(0, 6)
          .map(([name, count]) => ({ name, count }));
        setCategories(cats);
      }

      // Load featured items (random)
      const itemsResponse = await fetchWithTimeout(`${API_BASE}/random?count=6`);
      if (itemsResponse) {
        setFeaturedItems(itemsResponse);
      }
    } catch (error) {
      console.error('Error loading home data:', error);
    } finally {
      setLoading(false);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadHomeData();
    setRefreshing(false);
  };

  const renderCategoryCard = (category, index) => (
    <TouchableOpacity
      key={index}
      style={styles.categoryCard}
      onPress={() => navigation.navigate('Explore', { category: category.name })}
    >
      <Text style={styles.categoryIcon}>{getCategoryIcon(category.name)}</Text>
      <Text style={styles.categoryName}>{category.name}</Text>
      <Text style={styles.categoryCount}>{category.count} items</Text>
    </TouchableOpacity>
  );

  const renderItemCard = (item, index) => (
    <TouchableOpacity
      key={index}
      style={styles.itemCard}
      onPress={() => navigation.navigate('Details', { itemId: item.item_id })}
    >
      <Image
        source={{ uri: item.image_url || 'https://via.placeholder.com/150' }}
        style={styles.itemImage}
      />
      <View style={styles.itemInfo}>
        <Text style={styles.itemTitle} numberOfLines={1}>
          {item.item_name}
        </Text>
        <View style={styles.itemMeta}>
          <Text style={styles.itemCategory}>{item.category}</Text>
          <Text style={[styles.itemHealth, getHealthStyle(item.health_score)]}>
            ⭐ {item.health_score}
          </Text>
        </View>
        <Text style={styles.itemPrice}>PKR {item.price_pkr}</Text>
      </View>
    </TouchableOpacity>
  );

  const getCategoryIcon = (category) => {
    const icons = {
      Soup: '🍜',
      Tea: '🍵',
      Coffee: '☕',
      Smoothie: '🥤',
      Juice: '🧃',
      Milkshake: '🥛',
    };
    return icons[category] || '🍽️';
  };

  const getHealthStyle = (score) => {
    if (score >= 80) return styles.healthHigh;
    if (score >= 60) return styles.healthMedium;
    return styles.healthLow;
  };

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#2ecc71" />
        <Text style={styles.loadingText}>Loading delicious items...</Text>
      </View>
    );
  }

  return (
    <ScrollView
      style={styles.container}
      showsVerticalScrollIndicator={false}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
      }
    >
      {/* Header */}
      <View style={styles.header}>
        <View>
          <Text style={styles.greeting}>Hello, {userName}!</Text>
          <Text style={styles.subGreeting}>What would you like today?</Text>
        </View>
        <TouchableOpacity
          style={styles.profileBtn}
          onPress={() => navigation.navigate('Profile')}
        >
          <Icon name="person-circle-outline" size={40} color="#2ecc71" />
        </TouchableOpacity>
      </View>

      {/* Stats */}
      <View style={styles.statsContainer}>
        <View style={styles.statCard}>
          <Text style={styles.statNumber}>{stats.totalItems.toLocaleString()}</Text>
          <Text style={styles.statLabel}>Global Items</Text>
        </View>
        <View style={styles.statCard}>
          <Text style={styles.statNumber}>{stats.categories}</Text>
          <Text style={styles.statLabel}>Categories</Text>
        </View>
        <View style={styles.statCard}>
          <Text style={styles.statNumber}>{stats.avgHealth}</Text>
          <Text style={styles.statLabel}>Avg Health</Text>
        </View>
      </View>

      {/* Categories */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Explore Categories</Text>
        <ScrollView horizontal showsHorizontalScrollIndicator={false}>
          <View style={styles.categoriesRow}>
            {categories.map(renderCategoryCard)}
          </View>
        </ScrollView>
      </View>

      {/* Featured Items */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Popular Picks</Text>
        <ScrollView horizontal showsHorizontalScrollIndicator={false}>
          <View style={styles.itemsRow}>
            {featuredItems.map(renderItemCard)}
          </View>
        </ScrollView>
      </View>

      {/* Bottom padding */}
      <View style={styles.bottomPadding} />
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f7fa',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#f5f7fa',
  },
  loadingText: {
    marginTop: 10,
    fontSize: 16,
    color: '#666',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingTop: 20,
    paddingBottom: 10,
  },
  greeting: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#2c3e50',
  },
  subGreeting: {
    fontSize: 14,
    color: '#95a5a6',
    marginTop: 4,
  },
  profileBtn: {
    padding: 5,
  },
  statsContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingHorizontal: 20,
    marginVertical: 20,
  },
  statCard: {
    flex: 1,
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 15,
    marginHorizontal: 5,
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  statNumber: {
    fontSize: 22,
    fontWeight: 'bold',
    color: '#2ecc71',
  },
  statLabel: {
    fontSize: 12,
    color: '#95a5a6',
    marginTop: 5,
  },
  section: {
    marginTop: 20,
    paddingHorizontal: 20,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#2c3e50',
    marginBottom: 15,
  },
  categoriesRow: {
    flexDirection: 'row',
  },
  categoryCard: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 15,
    marginRight: 12,
    alignItems: 'center',
    width: 100,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  categoryIcon: {
    fontSize: 32,
    marginBottom: 8,
  },
  categoryName: {
    fontSize: 14,
    fontWeight: '500',
    color: '#2c3e50',
  },
  categoryCount: {
    fontSize: 11,
    color: '#95a5a6',
    marginTop: 4,
  },
  itemsRow: {
    flexDirection: 'row',
  },
  itemCard: {
    backgroundColor: '#fff',
    borderRadius: 12,
    marginRight: 12,
    width: 160,
    overflow: 'hidden',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  itemImage: {
    width: '100%',
    height: 120,
    backgroundColor: '#ecf0f1',
  },
  itemInfo: {
    padding: 10,
  },
  itemTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: '#2c3e50',
  },
  itemMeta: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginTop: 5,
  },
  itemCategory: {
    fontSize: 11,
    color: '#95a5a6',
  },
  itemHealth: {
    fontSize: 11,
    fontWeight: '500',
  },
  healthHigh: {
    color: '#27ae60',
  },
  healthMedium: {
    color: '#f39c12',
  },
  healthLow: {
    color: '#e74c3c',
  },
  itemPrice: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#2ecc71',
    marginTop: 5,
  },
  bottomPadding: {
    height: 30,
  },
});

export default HomeScreen;