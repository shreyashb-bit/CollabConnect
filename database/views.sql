
USE collabconnect;

-- 1. INFLUENCER PROFILE VIEW

CREATE OR REPLACE VIEW influencer_profile_view AS
SELECT
    i.influencer_id,
    u.name,
    u.email,
    i.username,
    i.bio,
    i.niche,
    i.followers_count,
    i.engagement_rate,
    i.location,
    i.average_reach,
    i.pricing_per_post
FROM influencers i
JOIN users u
ON i.user_id = u.user_id;


-- 2. BRAND DETAILS VIEW

CREATE OR REPLACE VIEW brand_details_view AS
SELECT
    b.brand_id,
    u.name AS owner_name,
    u.email,
    b.brand_name,
    b.company_name,
    b.website,
    b.industry,
    b.location,
    b.description
FROM brands b
JOIN users u
ON b.user_id = u.user_id;


-- 3. ACTIVE CAMPAIGNS VIEW

CREATE OR REPLACE VIEW active_campaigns_view AS
SELECT
    c.campaign_id,
    b.brand_name,
    c.title,
    c.description,
    c.niche,
    c.platform,
    c.budget_min,
    c.budget_max,
    c.start_date,
    c.end_date,
    c.status
FROM campaigns c
JOIN brands b
ON c.brand_id = b.brand_id
WHERE c.status = 'active';


-- 4. COLLABORATION DETAILS VIEW

CREATE OR REPLACE VIEW collaboration_details_view AS
SELECT
    co.collaboration_id,
    c.title AS campaign_title,
    b.brand_name,
    u.name AS influencer_name,
    i.username,
    co.proposed_amount,
    co.agreed_amount,
    co.status,
    co.created_at
FROM collaborations co
JOIN campaigns c
ON co.campaign_id = c.campaign_id
JOIN brands b
ON c.brand_id = b.brand_id
JOIN influencers i
ON co.influencer_id = i.influencer_id
JOIN users u
ON i.user_id = u.user_id;


-- 5. PAYMENT SUMMARY VIEW

CREATE OR REPLACE VIEW payment_summary_view AS
SELECT
    p.payment_id,
    co.collaboration_id,
    c.title AS campaign_title,
    b.brand_name,
    u.name AS influencer_name,
    p.amount,
    p.commission_amount,
    p.influencer_amount,
    p.payment_method,
    p.transaction_id,
    p.status,
    p.payment_date
FROM payments p
JOIN collaborations co
ON p.collaboration_id = co.collaboration_id
JOIN campaigns c
ON co.campaign_id = c.campaign_id
JOIN brands b
ON c.brand_id = b.brand_id
JOIN influencers i
ON co.influencer_id = i.influencer_id
JOIN users u
ON i.user_id = u.user_id;


-- VERIFY VIEWS

SHOW FULL TABLES WHERE Table_type = 'VIEW';

SELECT * FROM influencer_profile_view;
SELECT * FROM brand_details_view;
SELECT * FROM active_campaigns_view;
SELECT * FROM collaboration_details_view;
SELECT * FROM payment_summary_view;
