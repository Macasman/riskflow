def test_dashboard_charts_return_grouped_metrics_after_demo_seed(client, admin_token):
    seed_response = client.post(
        "/api/admin/demo/seed",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert seed_response.status_code == 200

    charts_response = client.get(
        "/api/dashboard/charts",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert charts_response.status_code == 200

    charts = charts_response.json()
    assert isinstance(charts.get("events_by_type"), list)
    assert isinstance(charts.get("cases_by_status"), list)
    assert isinstance(charts.get("risk_level_distribution"), list)
    assert isinstance(charts.get("events_by_day"), list)
    assert isinstance(charts.get("decisions_by_type"), list)
    assert all("total" in item for item in charts["events_by_type"])
    assert all("status" in item for item in charts["cases_by_status"])
    assert all("level" in item for item in charts["risk_level_distribution"])
    assert all("date" in item for item in charts["events_by_day"])
    assert all("decision" in item for item in charts["decisions_by_type"])
