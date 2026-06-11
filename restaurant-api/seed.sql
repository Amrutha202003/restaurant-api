-- ============================================================
-- Restaurant Management API — Database Seed Script
-- Run this AFTER the API has started once (tables are created)
-- Usage: psql -U postgres -d restaurant_db -f seed.sql
-- ============================================================

-- Clear existing data (optional, comment out if you don't want to reset)
TRUNCATE TABLE restaurants RESTART IDENTITY CASCADE;
TRUNCATE TABLE users RESTART IDENTITY CASCADE;

-- Insert sample users
-- Passwords are bcrypt hashes of "password123"
INSERT INTO users (first_name, last_name, email, phone_number, password) VALUES
(
  'Aamiya',
  'Kumar',
  'aamiya@example.com',
  '9876543210',
  '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW'
),
(
  'Rahul',
  'Sharma',
  'rahul@example.com',
  '9123456780',
  '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW'
);

-- Insert sample restaurants
INSERT INTO restaurants (restaurant_name, cuisine_type, phone_number, email, address, city, state, zip_code, created_by) VALUES
(
  'Spice Garden',
  'Indian',
  '9988776655',
  'spicegarden@example.com',
  '123 MG Road',
  'Bengaluru',
  'Karnataka',
  '560001',
  1
),
(
  'Dragon Palace',
  'Chinese',
  '9977665544',
  'dragonpalace@example.com',
  '45 Brigade Road',
  'Bengaluru',
  'Karnataka',
  '560025',
  1
),
(
  'Pizza Roma',
  'Italian',
  '9966554433',
  'pizzaroma@example.com',
  '78 Koramangala',
  'Bengaluru',
  'Karnataka',
  '560034',
  2
);

-- Verify data was inserted
SELECT 'Users inserted:' AS info, COUNT(*) AS count FROM users
UNION ALL
SELECT 'Restaurants inserted:', COUNT(*) FROM restaurants;
