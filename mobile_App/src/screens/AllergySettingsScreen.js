/**
 * Allergy Settings Screen
 */
import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  Switch,
  TouchableOpacity,
  ScrollView,
  Alert,
} from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import Icon from 'react-native-vector-icons/Ionicons';

const AllergySettingsScreen = ({ navigation }) => {
  const [allergies, setAllergies] = useState({
    dairy: false,
    nuts: false,
    gluten: false,
    soy: false,
    eggs: false,
    shellfish: false,
  });

  useEffect(() => {
    loadAllergies();
  }, []);

  const loadAllergies = async () => {
    try {
      const saved = await AsyncStorage.getItem('userAllergies');
      if (saved) {
        setAllergies(JSON.parse(saved));
      }
    } catch (error) {
      console.error('Error loading allergies:', error);
    }
  };

  const saveAllergies = async () => {
    try {
      await AsyncStorage.setItem('userAllergies', JSON.stringify(allergies));
      Alert.alert('Saved', 'Your allergy preferences have been saved');
      navigation.goBack();
    } catch (error) {
      console.error('Error saving allergies:', error);
      Alert.alert('Error', 'Failed to save preferences');
    }
  };

  const toggleAllergy = (key) => {
    setAllergies(prev => ({ ...prev, [key]: !prev[key] }));
  };

  const allergyList = [
    { key: 'dairy', label: '🥛 Dairy', icon: '🍶' },
    { key: 'nuts', label: '🥜 Nuts', icon: '🌰' },
    { key: 'gluten', label: '🌾 Gluten', icon: '🍞' },
    { key: 'soy', label: '🫘 Soy', icon: '🥢' },
    { key: 'eggs', label: '🥚 Eggs', icon: '🍳' },
    { key: 'shellfish', label: '🦐 Shellfish', icon: '🦞' },
  ];

  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Allergy Settings</Text>
        <Text style={styles.subtitle}>
          Select any allergies to filter out items containing them
        </Text>
      </View>

      <View style={styles.list}>
        {allergyList.map((item) => (
          <View key={item.key} style={styles.listItem}>
            <View style={styles.listItemLeft}>
              <Text style={styles.listItemIcon}>{item.icon}</Text>
              <Text style={styles.listItemLabel}>{item.label}</Text>
            </View>
            <Switch
              value={allergies[item.key]}
              onValueChange={() => toggleAllergy(item.key)}
              trackColor={{ false: '#ecf0f1', true: '#2ecc71' }}
              thumbColor={allergies[item.key] ? '#fff' : '#f5f5f5'}
            />
          </View>
        ))}
      </View>

      <View style={styles.infoBox}>
        <Icon name="information-circle-outline" size={24} color="#3498db" />
        <Text style={styles.infoText}>
          Items containing selected allergies will be hidden from recommendations.
          You can change these settings anytime.
        </Text>
      </View>

      <TouchableOpacity style={styles.saveButton} onPress={saveAllergies}>
        <Text style={styles.saveButtonText}>Save Preferences</Text>
      </TouchableOpacity>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f7fa',
  },
  header: {
    padding: 20,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#ecf0f1',
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#2c3e50',
  },
  subtitle: {
    fontSize: 14,
    color: '#95a5a6',
    marginTop: 8,
  },
  list: {
    backgroundColor: '#fff',
    marginTop: 20,
  },
  listItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingVertical: 15,
    borderBottomWidth: 1,
    borderBottomColor: '#ecf0f1',
  },
  listItemLeft: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  listItemIcon: {
    fontSize: 24,
    marginRight: 15,
  },
  listItemLabel: {
    fontSize: 16,
    color: '#2c3e50',
  },
  infoBox: {
    flexDirection: 'row',
    backgroundColor: '#e8f4f8',
    margin: 20,
    padding: 15,
    borderRadius: 12,
    alignItems: 'center',
  },
  infoText: {
    flex: 1,
    fontSize: 13,
    color: '#2980b9',
    marginLeft: 10,
  },
  saveButton: {
    backgroundColor: '#2ecc71',
    margin: 20,
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
  },
  saveButtonText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: '600',
  },
});

export default AllergySettingsScreen;