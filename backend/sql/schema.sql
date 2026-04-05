-- Create Livestock Database Schema

-- Animals Table
CREATE TABLE IF NOT EXISTS animals (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tag VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    species VARCHAR(100) NOT NULL,
    breed VARCHAR(100),
    age INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_tag (tag),
    INDEX idx_species (species)
);

-- Telemetry Table
CREATE TABLE IF NOT EXISTS telemetry (
    id INT AUTO_INCREMENT PRIMARY KEY,
    animal_id INT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    temperature_c FLOAT NOT NULL,
    heart_rate FLOAT NOT NULL,
    latitude FLOAT,
    longitude FLOAT,
    battery_pct FLOAT NOT NULL,
    device_id VARCHAR(100),
    FOREIGN KEY (animal_id) REFERENCES animals(id) ON DELETE CASCADE,
    INDEX idx_animal_id (animal_id),
    INDEX idx_timestamp (timestamp)
);

-- Alerts Table
CREATE TABLE IF NOT EXISTS alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    animal_id INT NOT NULL,
    telemetry_id INT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    level ENUM('critical', 'warning', 'info') DEFAULT 'info',
    message VARCHAR(500) NOT NULL,
    FOREIGN KEY (animal_id) REFERENCES animals(id) ON DELETE CASCADE,
    FOREIGN KEY (telemetry_id) REFERENCES telemetry(id) ON DELETE SET NULL,
    INDEX idx_animal_id (animal_id),
    INDEX idx_timestamp (timestamp),
    INDEX idx_level (level)
);

-- Insert sample animals
INSERT INTO animals (tag, name, species, breed, age) VALUES
('COW-001', 'Bessie', 'Cattle', 'Holstein', 4),
('COW-002', 'Daisy', 'Cattle', 'Jersey', 3),
('COW-003', 'Molly', 'Cattle', 'Guernsey', 5),
('SHEEP-001', 'Woolly', 'Sheep', 'Merino', 2),
('SHEEP-002', 'Lamb', 'Sheep', 'Romney', 1),
('GOAT-001', 'Billy', 'Goat', 'Boer', 3),
('PIG-001', 'Porky', 'Pig', 'Duroc', 2),
('HORSE-001', 'Thunder', 'Horse', 'Arabian', 6)
ON DUPLICATE KEY UPDATE name=VALUES(name);
