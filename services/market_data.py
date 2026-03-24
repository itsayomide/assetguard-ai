def get_market_data(city):
    mock_data = {
        "Toronto": {
            "rent": 2400,
            "growth": 0.055,
            "vacancy": 3,
            "risk_modifier": 0.85,
        },
        "Calgary": {
            "rent": 1800,
            "growth": 0.040,
            "vacancy": 5,
            "risk_modifier": 1.00,
        },
        "Vancouver": {
            "rent": 2600,
            "growth": 0.060,
            "vacancy": 2,
            "risk_modifier": 0.90,
        },
    }

    return mock_data.get(city, mock_data["Toronto"])