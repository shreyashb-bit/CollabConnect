
USE collabconnect;

-- 1. USERS TABLE

INSERT INTO users (name, email, password_hash, role)
VALUES
('Rahul Sharma', 'rahul@gmail.com', 'hash_rahul123', 'brand'),
('Priya Verma', 'priya@gmail.com', 'hash_priya123', 'influencer'),
('Amit Patel', 'amit@gmail.com', 'hash_amit123', 'brand'),
('Sneha Joshi', 'sneha@gmail.com', 'hash_sneha123', 'influencer'),
('Admin User', 'admin@gmail.com', 'hash_admin123', 'admin');


-- 2. BRANDS TABLE

INSERT INTO brands
(user_id, brand_name, company_name, website, industry, location, description, logo_url)
VALUES
(1, 'FashionHub', 'FashionHub Pvt Ltd', 'https://fashionhub.com', 'Fashion', 'Mumbai', 'Fashion clothing brand', NULL),
(3, 'TechZone', 'TechZone India', 'https://techzone.com', 'Technology', 'Pune', 'Technology products brand', NULL);


-- 3. INFLUENCERS TABLE

INSERT INTO influencers
(user_id, username, bio, niche, followers_count, engagement_rate, location, profile_image, average_reach, pricing_per_post)
VALUES
(2, 'priya_creates', 'Fashion and lifestyle creator', 'Fashion', 150000, 4.50, 'Mumbai', NULL, 80000, 5000.00),
(4, 'sneha_tech', 'Technology content creator', 'Technology', 85000, 5.20, 'Pune', NULL, 45000, 3500.00);


-- 4. SOCIAL ACCOUNTS TABLE

INSERT INTO social_accounts
(influencer_id, platform, username, profile_url, followers_count, is_verified)
VALUES
(1, 'Instagram', 'priya_creates', 'https://instagram.com/priya_creates', 150000, TRUE),
(1, 'YouTube', 'priya_channel', 'https://youtube.com/@priya_channel', 50000, FALSE),
(2, 'Instagram', 'sneha_tech', 'https://instagram.com/sneha_tech', 85000, TRUE),
(2, 'YouTube', 'sneha_tech_channel', 'https://youtube.com/@sneha_tech', 30000, FALSE);


-- 5. CAMPAIGNS TABLE

INSERT INTO campaigns
(brand_id, title, description, niche, platform, budget_min, budget_max, requirements, start_date, end_date, status)
VALUES
(1, 'Summer Fashion Campaign', 'Promote summer clothing collection', 'Fashion', 'Instagram', 3000, 10000, 'Fashion reels required', '2027-01-01', '2027-01-31', 'active'),
(2, 'Tech Product Promotion', 'Promote latest gadgets', 'Technology', 'YouTube', 5000, 15000, 'Product review video required', '2027-02-01', '2027-02-28', 'active');


-- 6. COLLABORATIONS TABLE

INSERT INTO collaborations
(campaign_id, influencer_id, application_message, proposed_amount, agreed_amount, status)
VALUES
(1, 1, 'Interested in promoting your fashion collection', 4500, 4000, 'accepted'),
(2, 2, 'Interested in reviewing your technology products', 4000, 3500, 'in_progress');


-- 7. PAYMENTS TABLE

INSERT INTO payments
(collaboration_id, amount, commission_amount, influencer_amount, payment_method, transaction_id, status)
VALUES
(1, 4000, 400, 3600, 'UPI', 'TXN10001', 'completed'),
(2, 3500, 350, 3150, 'Card', 'TXN10002', 'pending');


-- 8. REVIEWS TABLE

INSERT INTO reviews
(collaboration_id, reviewer_user_id, reviewed_user_id, rating, comment)
VALUES
(1, 1, 2, 5.0, 'Excellent collaboration and quality content'),
(1, 2, 1, 4.5, 'Good communication and timely payment');


-- 9. NOTIFICATIONS TABLE

INSERT INTO notifications
(user_id, title, message, notification_type, is_read)
VALUES
(2, 'Campaign Accepted', 'Your fashion campaign application was accepted', 'collaboration', FALSE),
(1, 'New Application', 'An influencer applied to your campaign', 'campaign', FALSE),
(4, 'Payment Update', 'Your payment is being processed', 'payment', FALSE);


-- 10. VERIFICATION TABLE

INSERT INTO verification
(social_id, verification_method, proof_url, status, reviewed_by, rejection_reason)
VALUES
(1, 'manual', 'https://example.com/proof1', 'approved', 5, NULL),
(3, 'oauth', NULL, 'pending', NULL, NULL);


-- VERIFY INSERTED DATA

SELECT * FROM users;
SELECT * FROM brands;
SELECT * FROM influencers;
SELECT * FROM social_accounts;
SELECT * FROM campaigns;
SELECT * FROM collaborations;
SELECT * FROM payments;
SELECT * FROM reviews;
SELECT * FROM notifications;
SELECT * FROM verification;

