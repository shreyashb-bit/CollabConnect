
USE collabconnect;

DELIMITER //


-- 1. GET ALL USERS

CREATE PROCEDURE GetAllUsers()
BEGIN
    SELECT * FROM users;
END //


-- 2. GET ALL INFLUENCERS

CREATE PROCEDURE GetAllInfluencers()
BEGIN
    SELECT
        i.influencer_id,
        u.name,
        i.username,
        i.niche,
        i.followers_count,
        i.engagement_rate
    FROM influencers i
    JOIN users u
    ON i.user_id = u.user_id;
END //


-- 3. GET ALL ACTIVE CAMPAIGNS

CREATE PROCEDURE GetActiveCampaigns()
BEGIN
    SELECT *
    FROM campaigns
    WHERE status = 'active';
END //


-- 4. GET COLLABORATIONS BY INFLUENCER

CREATE PROCEDURE GetInfluencerCollaborations(
    IN input_influencer_id INT
)
BEGIN
    SELECT *
    FROM collaborations
    WHERE influencer_id = input_influencer_id;
END //


-- 5. GET PAYMENT DETAILS

CREATE PROCEDURE GetPaymentDetails(
    IN input_collaboration_id INT
)
BEGIN
    SELECT *
    FROM payments
    WHERE collaboration_id = input_collaboration_id;
END //


-- 6. GET USER NOTIFICATIONS

CREATE PROCEDURE GetUserNotifications(
    IN input_user_id INT
)
BEGIN
    SELECT *
    FROM notifications
    WHERE user_id = input_user_id
    ORDER BY created_at DESC;
END //


DELIMITER ;


-- VERIFY PROCEDURES

SHOW PROCEDURE STATUS
WHERE Db = 'collabconnect';


-- TEST PROCEDURES

CALL GetAllUsers();

CALL GetAllInfluencers();

CALL GetActiveCampaigns();

CALL GetInfluencerCollaborations(1);

CALL GetPaymentDetails(1);

CALL GetUserNotifications(2);
