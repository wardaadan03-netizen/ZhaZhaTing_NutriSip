/**
 * Recommendations Screen
 */
import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  ActivityIndicator,
  RefreshControl,
} from 'react-native';
import Icon from 'react-native-vector-icons/Ionicons';
import { API_BASE, fetchWithTimeout } from '../services/api';

const RecommendationsScreen = ({ navigation }) => {
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [recommendations, setRecommendations] = useState([]);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    loadRecommendations();
  }, [filter]);

  const loadRecommendations = async () => {
    setLoading(true);
    try {
      let url = `${API_BASE}/recommend/healthy?top_k=20`;
      if (filter === 'budget') {
        url = `${API_BASE}/recommend/budget?max_price=500&top_k=20`;
      } else if (filter === 'all') {
        url = `${API_BASE}/random?count=20`;
      }
      
      const response = await fetchWithTimeout(url);
      if (response) {
        setRecommendations(response);
      }
    } catch (error) {
      console.error('Error loading recommendations:', error);
    } finally {
      setLoading(false);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadRecommendations();
    setRefreshing(false);
  };

  const renderItem = ({ item }) => (
    <TouchableOpacity
      style={styles.card}
      onPress={() => navigation.navigate('Details', { itemId: item.item_id })}
    >
      <View style={styles.cardContent}>
        <Text style={styles.itemName} numberOfLines={1}>{item.item_name}</Text>
        <View style={styles.metaRow}>
          <Text style={styles.category}>{item.category}</Text>
          <Text style={[styles.health, getHealthStyle(item.health_score)]}>
            ⭐ {item.health_score}
          </Text>
        </View>
        <Text style={styles.price}>PKR {item.price_pkr}</Text>
      </View>
      <Icon name="chevron-forward" size={24} color="#ccc" />
    </TouchableOpacity>
  );

  const getHealthStyle = (score) => {
    if (score >= 80) return styles.healthHigh;
    if (score >= 60) return styles.healthMedium;
    return styles.healthLow;
  };

  return (
    <View style={styles.container}>
      <View style={styles.filterBar}>
        <TouchableOpacity
          style={[styles.filterBtn, filter === 'all' && styles.filterActive]}
          onPress={() => setFilter('all')}
        >
          <Text style={filter === 'all' ? styles.filterActiveText : styles.filterText}>
            For You
          </Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.filterBtn, filter === 'healthy' && styles.filterActive]}
          onPress={() => setFilter('healthy')}
        >
          <Text style={filter === 'healthy' ? styles.filterActiveText : styles.filterText}>
            Healthy
          </Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.filterBtn, filter === 'budget' && styles.filterActive]}
          onPress={() => setFilter('budget')}
        >
          <Text style={filter === 'budget' ? styles.filterActiveText : styles.filterText}>
            Budget
          </Text>
        </TouchableOpacity>
      </View>

      {loading ? (
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color="#2ecc71" />
          <Text style={styles.loadingText}>Finding recommendations...</Text>
        </View>
      ) : (
        <FlatList
          data={recommendations}
          keyExtractor={(item) => item.item_id}
          renderItem={renderItem}
          refreshControl={
            <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
          }
          contentContainerStyle={styles.list}
          showsVerticalScrollIndicator={false}
        />
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f7fa',
  },
  filterBar: {
    flexDirection: 'row',
    paddingHorizontal: 20,
    paddingVertical: 15,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#ecf0f1',
  },
  filterBtn: {
    paddingHorizontal: 20,
    paddingVertical: 8,
    marginRight: 10,
    borderRadius: 20,
    backgroundColor: '#ecf0f1',
  },
  filterActive: {
    backgroundColor: '#2ecc71',
  },
  filterText: {
    color: '#7f8c8d',
  },
  filterActiveText: {
    color: '#fff',
    fontWeight: '600',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    marginTop: 10,
    color: '#95a5a6',
  },
  list: {
    padding: 15,
  },
  card: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 15,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 2,
    elevation: 2,
  },
  cardContent: {
    flex: 1,
  },
  itemName: {
    fontSize: 16,
    fontWeight: '600',
    color: '#2c3e50',
    marginBottom: 6,
  },
  metaRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 6,
  },
  category: {
    fontSize: 12,
    color: '#95a5a6',
    backgroundColor: '#ecf0f1',
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 10,
    marginRight: 8,
  },
  health: {
    fontSize: 12,
    fontWeight: '500',
  },
  healthHigh: { color: '#27ae60' },
  healthMedium: { color: '#f39c12' },
  healthLow: { color: '#e74c3c' },
  price: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#2ecc71',
  },
});

export default RecommendationsScreen;