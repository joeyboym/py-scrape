-- MySQL database setup script for quotes scraper
-- Run this script to create the database and user (optional)

-- Create database
CREATE DATABASE IF NOT EXISTS quotes_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Use the database
USE quotes_db;

-- The quotes table will be created automatically by the Python script
-- But here's the schema for reference:
/*
CREATE TABLE IF NOT EXISTS quotes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    quote TEXT NOT NULL,
    author VARCHAR(255) NOT NULL,
    tags VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_quote (quote(255))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
*/
