/**
 * Filter Bar Component
 */
import React, { useState } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView } from 'react-native';
import Icon from 'react-native-vector-icons/Ionicons';

const FilterBar = ({ onFilterChange }) => {
  const [activeFilter, setActiveFilter] = useState('all');

  const filters = [
    { key: 'all', label: 'All', icon: 'apps-outline' },
    { key: 'soup', label: '🍜 Soup', icon: null },
    { key: 'tea', label: '🍵 Tea', icon: null },
    { key: 'coffee', label: '☕ Coffee', icon: null },
    { key: 'smoothie', label: '🥤 Smoothie', icon: null },
  ];

  const handlePress = (key) => {
    setActiveFilter(key);
    onFilterChange?.(key);
  };

  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.container}>
      {filters.map((filter) => (
        <TouchableOpacity
          key={filter.key}
          style={[styles.filterBtn, activeFilter === filter.key && styles.filterActive]}
          onPress={() => handlePress(filter.key)}
        >
          {filter.icon ? (
            <Icon name={filter.icon} size={18} color={activeFilter === filter.key ? '#fff' : '#7f8c8d'} />
          ) : (
            <Text style={styles.filterEmoji}>{filter.label.charAt(0)}</Text>
          )}
          <Text style={[styles.filterText, activeFilter === filter.key && styles.filterTextActive]}>
            {filter.label}
          </Text>
        </TouchableOpacity>
      ))}
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    paddingHorizontal: 15,
    paddingVertical: 12,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#ecf0f1',
  },
  filterBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 8,
    marginRight: 10,
    borderRadius: 25,
    backgroundColor: '#ecf0f1',
    gap: 6,
  },
  filterActive: {
    backgroundColor: '#2ecc71',
  },
  filterEmoji: {
    fontSize: 14,
  },
  filterText: {
    fontSize: 14,
    color: '#7f8c8d',
  },
  filterTextActive: {
    color: '#fff',
    fontWeight: '500',
  },
});

export default FilterBar;