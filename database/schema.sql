
CREATE DATABASE IF NOT EXISTS collabconnect;

USE collabconnect;


-- 1. USERS TABLE

CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('brand', 'influencer', 'admin') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP
);


-- 2. BRANDS TABLE

CREATE TABLE brands (
    brand_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNIQUE NOT NULL,
    brand_name VARCHAR(150) NOT NULL,
    company_name VARCHAR(150),
    website VARCHAR(255),
    industry VARCHAR(100) NOT NULL,
    location VARCHAR(150) NOT NULL,
    description TEXT,
    logo_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
    REFERENCES users(user_id)
);


-- 3. INFLUENCERS TABLE

CREATE TABLE influencers (
    influencer_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    bio TEXT,
    niche VARCHAR(100) NOT NULL,
    followers_count BIGINT DEFAULT 0,
    engagement_rate DECIMAL(5,2) DEFAULT 0,
    location VARCHAR(150) NOT NULL,
    profile_image VARCHAR(255),
    average_reach BIGINT DEFAULT 0,
    pricing_per_post DECIMAL(10,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
    REFERENCES users(user_id)
);


-- VERIFY TABLES

SHOW TABLES;

DESCRIBE users;
DESCRIBE brands;
DESCRIBE influencers;


CREATE TABLE social_accounts (
social_id INT PRIMARY KEY AUTO_INCREMENT,
influencer_id INT NOT NULL,
platform ENUM('Instagram', 'YouTube', 'Facebook', 'LinkedIn') NOT NULL,
username VARCHAR(100) NOT NULL,
profile_url VARCHAR(255),
followers_count BIGINT DEFAULT 0,
is_verified BOOLEAN DEFAULT FALSE,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
FOREIGN KEY (influencer_id)
REFERENCES influencers(influencer_id)
);


-- 5. CAMPAIGNS TABLE

CREATE TABLE campaigns (
    campaign_id INT PRIMARY KEY AUTO_INCREMENT,

    brand_id INT NOT NULL,

    title VARCHAR(150) NOT NULL,

    description TEXT,

    niche VARCHAR(100) NOT NULL,

    platform ENUM('Instagram', 'YouTube', 'Facebook', 'LinkedIn') NOT NULL,

    budget_min DECIMAL(10,2),

    budget_max DECIMAL(10,2),

    requirements TEXT,

    start_date DATE,

    end_date DATE,

    status ENUM('draft', 'active', 'paused', 'completed', 'cancelled')
    DEFAULT 'draft',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (brand_id)
    REFERENCES brands(brand_id)
);


-- 6. COLLABORATIONS TABLE

CREATE TABLE collaborations (
    collaboration_id INT PRIMARY KEY AUTO_INCREMENT,

    campaign_id INT NOT NULL,

    influencer_id INT NOT NULL,

    application_message TEXT,

    proposed_amount DECIMAL(10,2),

    agreed_amount DECIMAL(10,2),

    status ENUM(
        'applied',
        'accepted',
        'rejected',
        'in_progress',
        'completed',
        'cancelled'
    ) DEFAULT 'applied',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (campaign_id)
    REFERENCES campaigns(campaign_id),

    FOREIGN KEY (influencer_id)
    REFERENCES influencers(influencer_id),

    UNIQUE (campaign_id, influencer_id)
);


-- 7. PAYMENTS TABLE

CREATE TABLE payments (
    payment_id INT PRIMARY KEY AUTO_INCREMENT,

    collaboration_id INT NOT NULL,

    amount DECIMAL(10,2) NOT NULL,

    commission_amount DECIMAL(10,2) NOT NULL,

    influencer_amount DECIMAL(10,2) NOT NULL,

    payment_method ENUM(
        'UPI',
        'Card',
        'NetBanking',
        'Wallet'
    ),

    transaction_id VARCHAR(150) UNIQUE,

    status ENUM(
        'pending',
        'completed',
        'failed',
        'refunded'
    ) DEFAULT 'pending',

    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (collaboration_id)
    REFERENCES collaborations(collaboration_id)
);


-- 8. REVIEWS TABLE

CREATE TABLE reviews (
    review_id INT PRIMARY KEY AUTO_INCREMENT,

    collaboration_id INT NOT NULL,

    reviewer_user_id INT NOT NULL,

    reviewed_user_id INT NOT NULL,

    rating DECIMAL(2,1) NOT NULL,

    comment TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (collaboration_id)
    REFERENCES collaborations(collaboration_id),

    FOREIGN KEY (reviewer_user_id)
    REFERENCES users(user_id),

    FOREIGN KEY (reviewed_user_id)
    REFERENCES users(user_id),

    UNIQUE (collaboration_id, reviewer_user_id)
);


-- 9. NOTIFICATIONS TABLE

CREATE TABLE notifications (
    notification_id INT PRIMARY KEY AUTO_INCREMENT,

    user_id INT NOT NULL,

    title VARCHAR(150) NOT NULL,

    message TEXT NOT NULL,

    notification_type ENUM(
        'campaign',
        'collaboration',
        'payment',
        'verification',
        'system'
    ) DEFAULT 'system',

    is_read BOOLEAN DEFAULT FALSE,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
    REFERENCES users(user_id)
);


-- 10. VERIFICATION TABLE

CREATE TABLE verification (
    verification_id INT PRIMARY KEY AUTO_INCREMENT,

    social_id INT NOT NULL UNIQUE,

    verification_method ENUM(
        'manual',
        'oauth'
    ) DEFAULT 'manual',

    proof_url VARCHAR(255),

    status ENUM(
        'pending',
        'approved',
        'rejected'
    ) DEFAULT 'pending',

    reviewed_by INT,

    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    reviewed_at TIMESTAMP NULL,

    rejection_reason TEXT,

    FOREIGN KEY (social_id)
    REFERENCES social_accounts(social_id),

    FOREIGN KEY (reviewed_by)
    REFERENCES users(user_id)
);


-- CHECK ALL TABLES

SHOW TABLES;
