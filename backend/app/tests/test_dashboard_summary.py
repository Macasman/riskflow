def test_dashboard_summary_returns_expected_keys_after_demo_seed(client, admin_token):
    seed_response = client.post(
        "/api/admin/demo/seed",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert seed_response.status_code == 200

    summary_response = client.get(
        "/api/dashboard/summary",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert summary_response.status_code == 200

    summary = summary_response.json()
    assert summary["events_received"] >= 150
    assert summary["consultive_decisions"] >= 150
    assert summary["risk_cases"] >= 40
    assert summary["critical_recommendations"] >= 0
    assert summary["high_risk_events"] >= 0
    assert summary["open_cases"] >= 0
    assert summary["fraud_confirmed"] >= 0
    assert summary["false_positive"] >= 0
