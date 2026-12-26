
from recommend import recommend_influencers


def evaluate_recommendations():

    # Sample campaign
    campaign = {
        "niche": "Food",
        "location": "Thane",
        "platform": "Instagram",
        "budget": 5000,
        "min_followers": 10000,
        "max_followers": 30000,
        "min_engagement": 4.0
    }

    print("\nSTARTING RECOMMENDATION EVALUATION")
    print("===================================")

    # Get recommendations
    results = recommend_influencers(
        campaign,
        top_n=5
    )

    # Check if recommendations exist
    if not results:
        print("No eligible influencers found.")
        return

    # Check recommendation count
    assert len(results) <= 5

    # Check all eligibility conditions
    for influencer in results:

        assert influencer["price"] <= campaign["budget"]

        assert (
            campaign["min_followers"]
            <= influencer["followers"]
            <= campaign["max_followers"]
        )

        assert (
            influencer["engagement_rate"]
            >= campaign["min_engagement"]
        )

        assert (
            influencer["location"].lower()
            == campaign["location"].lower()
        )

        assert (
            influencer["niche"].lower()
            == campaign["niche"].lower()
        )

        assert (
            influencer["platform"].lower()
            == campaign["platform"].lower()
        )

    # Check descending match scores
    scores = [
        influencer["match_score"]
        for influencer in results
    ]

    assert scores == sorted(scores, reverse=True)

    print("\nAll evaluation checks passed!")

    print("\nRecommended Influencers:")

    for influencer in results:

        print(
            influencer["name"],
            "-",
            influencer["match_score"],
            "%"
        )


if __name__ == "__main__":
    evaluate_recommendations()
