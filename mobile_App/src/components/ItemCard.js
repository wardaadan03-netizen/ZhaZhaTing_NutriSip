/**
 * Item Card Component
 */
import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity, Image } from 'react-native';

const ItemCard = ({ item, onPress }) => {
  const getHealthStyle = (score) => {
    if (score >= 80) return styles.healthHigh;
    if (score >= 60) return styles.healthMedium;
    return styles.healthLow;
  };

  return (
    <TouchableOpacity style={styles.card} onPress={onPress}>
      <Image
        source={{ uri: item.image_url || 'https://via.placeholder.com/150' }}
        style={styles.image}
      />
      <View style={styles.info}>
        <Text style={styles.name} numberOfLines={1}>{item.item_name}</Text>
        <View style={styles.meta}>
          <Text style={styles.category}>{item.category}</Text>
          <Text style={[styles.health, getHealthStyle(item.health_score)]}>
            ⭐ {item.health_score}
          </Text>
        </View>
        <Text style={styles.price}>PKR {item.price_pkr}</Text>
      </View>
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#fff',
    borderRadius: 12,
    marginHorizontal: 8,
    marginVertical: 6,
    width: 160,
    overflow: 'hidden',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  image: {
    width: '100%',
    height: 120,
    backgroundColor: '#ecf0f1',
  },
  info: {
    padding: 10,
  },
  name: {
    fontSize: 14,
    fontWeight: '600',
    color: '#2c3e50',
  },
  meta: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginTop: 6,
  },
  category: {
    fontSize: 11,
    color: '#95a5a6',
  },
  health: {
    fontSize: 11,
    fontWeight: '500',
  },
  healthHigh: { color: '#27ae60' },
  healthMedium: { color: '#f39c12' },
  healthLow: { color: '#e74c3c' },
  price: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#2ecc71',
    marginTop: 6,
  },
});

export default ItemCard;