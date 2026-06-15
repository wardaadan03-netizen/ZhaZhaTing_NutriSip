/**
 * Details Screen - Show item details
 */
import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  Image,
  TouchableOpacity,
  ActivityIndicator,
  Share,
  Alert,
} from 'react-native';
import Icon from 'react-native-vector-icons/Ionicons';
import { API_BASE, fetchWithTimeout } from '../services/api';

const DetailsScreen = ({ route, navigation }) => {
  const { itemId } = route.params;
  const [loading, setLoading] = useState(true);
  const [item, setItem] = useState(null);
  const [similarItems, setSimilarItems] = useState([]);

  useEffect(() => {
    loadItemDetails();
  }, [itemId]);

  const loadItemDetails = async () => {
    setLoading(true);
    try {
      const itemData = await fetchWithTimeout(`${API_BASE}/item/${itemId}`);
      if (itemData) setItem(itemData);
      
      const similarData = await fetchWithTimeout(`${API_BASE}/recommend/similar/${itemId}?top_k=5`);
      if (similarData) setSimilarItems(similarData);
    } catch (error) {
      console.error('Error loading details:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleShare = async () => {
    if (!item) return;
    try {
      await Share.share({
        message: `Check out ${item.item_name} on NutriSip! Health Score: ${item.health_score}/100, Price: PKR ${item.price_pkr}`,
      });
    } catch (error) {
      console.error('Share error:', error);
    }
  };

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#2ecc71" />
      </View>
    );
  }

  if (!item) {
    return (
      <View style={styles.errorContainer}>
        <Text style={styles.errorText}>Item not found</Text>
      </View>
    );
  }

  return (
    <ScrollView style={styles.container} showsVerticalScrollIndicator={false}>
      <Image
        source={{ uri: item.image_url || 'https://via.placeholder.com/400x300' }}
        style={styles.image}
      />
      
      <View style={styles.content}>
        <View style={styles.header}>
          <Text style={styles.title}>{item.item_name}</Text>
          <TouchableOpacity onPress={handleShare}>
            <Icon name="share-outline" size={24} color="#2ecc71" />
          </TouchableOpacity>
        </View>
        
        <View style={styles.metaRow}>
          <Text style={styles.category}>{item.category}</Text>
          <Text style={styles.country}>{item.country || item.cuisine_origin}</Text>
        </View>
        
        <View style={styles.statsGrid}>
          <View style={styles.statItem}>
            <Text style={styles.statValue}>{item.health_score}</Text>
            <Text style={styles.statLabel}>Health Score</Text>
          </View>
          <View style={styles.statItem}>
            <Text style={styles.statValue}>PKR {item.price_pkr}</Text>
            <Text style={styles.statLabel}>Price</Text>
          </View>
          <View style={styles.statItem}>
            <Text style={styles.statValue}>{item.calories_per_serving || 'N/A'}</Text>
            <Text style={styles.statLabel}>Calories</Text>
          </View>
        </View>
        
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Nutrition</Text>
          <View style={styles.nutritionGrid}>
            <View style={styles.nutritionItem}>
              <Text style={styles.nutritionValue}>{item.sugar_g_per_serving || 0}g</Text>
              <Text style={styles.nutritionLabel}>Sugar</Text>
            </View>
            <View style={styles.nutritionItem}>
              <Text style={styles.nutritionValue}>{item.protein_g || 0}g</Text>
              <Text style={styles.nutritionLabel}>Protein</Text>
            </View>
            <View style={styles.nutritionItem}>
              <Text style={styles.nutritionValue}>{item.caffeine_mg || 0}mg</Text>
              <Text style={styles.nutritionLabel}>Caffeine</Text>
            </View>
            <View style={styles.nutritionItem}>
              <Text style={styles.nutritionValue}>{item.preparation_time_minutes || 'N/A'}m</Text>
              <Text style={styles.nutritionLabel}>Prep Time</Text>
            </View>
          </View>
        </View>
        
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Allergens</Text>
          <View style={styles.allergenRow}>
            <Text style={[styles.allergenBadge, item.contains_dairy === 'Yes' && styles.allergenWarning]}>
              {item.contains_dairy === 'Yes' ? '🥛 Dairy' : '✅ Dairy-Free'}
            </Text>
            <Text style={[styles.allergenBadge, item.contains_nuts === 'Yes' && styles.allergenWarning]}>
              {item.contains_nuts === 'Yes' ? '🥜 Nuts' : '✅ Nut-Free'}
            </Text>
            <Text style={[styles.allergenBadge, item.contains_gluten === 'Yes' && styles.allergenWarning]}>
              {item.contains_gluten === 'Yes' ? '🌾 Gluten' : '✅ Gluten-Free'}
            </Text>
          </View>
        </View>
        
        {similarItems.length > 0 && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>You May Also Like</Text>
            {similarItems.map((sim, idx) => (
              <TouchableOpacity
                key={idx}
                style={styles.similarItem}
                onPress={() => navigation.replace('Details', { itemId: sim.item_id })}
              >
                <Text style={styles.similarName}>{sim.item_name}</Text>
                <Text style={styles.similarMatch}>{(sim.match_score * 100).toFixed(0)}% match</Text>
              </TouchableOpacity>
            ))}
          </View>
        )}
      </View>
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
  },
  errorContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  errorText: {
    fontSize: 18,
    color: '#e74c3c',
  },
  image: {
    width: '100%',
    height: 250,
    backgroundColor: '#ecf0f1',
  },
  content: {
    padding: 20,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#2c3e50',
    flex: 1,
    marginRight: 10,
  },
  metaRow: {
    flexDirection: 'row',
    marginBottom: 20,
  },
  category: {
    backgroundColor: '#ecf0f1',
    paddingHorizontal: 12,
    paddingVertical: 4,
    borderRadius: 20,
    marginRight: 10,
    fontSize: 12,
    color: '#7f8c8d',
  },
  country: {
    backgroundColor: '#ecf0f1',
    paddingHorizontal: 12,
    paddingVertical: 4,
    borderRadius: 20,
    fontSize: 12,
    color: '#7f8c8d',
  },
  statsGrid: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 15,
    marginBottom: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 2,
    elevation: 2,
  },
  statItem: {
    alignItems: 'center',
  },
  statValue: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#2ecc71',
  },
  statLabel: {
    fontSize: 12,
    color: '#95a5a6',
    marginTop: 4,
  },
  section: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 15,
    marginBottom: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 2,
    elevation: 2,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#2c3e50',
    marginBottom: 15,
  },
  nutritionGrid: {
    flexDirection: 'row',
    justifyContent: 'space-around',
  },
  nutritionItem: {
    alignItems: 'center',
  },
  nutritionValue: {
    fontSize: 16,
    fontWeight: '600',
    color: '#2c3e50',
  },
  nutritionLabel: {
    fontSize: 12,
    color: '#95a5a6',
    marginTop: 4,
  },
  allergenRow: {
    flexDirection: 'row',
    flexWrap: 'wrap',
  },
  allergenBadge: {
    backgroundColor: '#ecf0f1',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 20,
    marginRight: 10,
    marginBottom: 10,
    fontSize: 14,
    color: '#27ae60',
  },
  allergenWarning: {
    backgroundColor: '#f8d7da',
    color: '#721c24',
  },
  similarItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#ecf0f1',
  },
  similarName: {
    fontSize: 14,
    color: '#2c3e50',
  },
  similarMatch: {
    fontSize: 12,
    color: '#2ecc71',
  },
});

export default DetailsScreen;