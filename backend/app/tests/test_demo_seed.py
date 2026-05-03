def test_demo_seed_creates_demo_data(client, admin_token):
    response = client.post(
        "/api/admin/demo/seed",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["summary"]["users"] == 5
    assert data["summary"]["rules"] == 10
    assert data["summary"]["events"] >= 150
    assert data["summary"]["cases"] >= 40
    assert data["summary"]["audit_logs"] >= 100

    # Idempotent seed - should not duplicate demo users or rules
    response_again = client.post(
        "/api/admin/demo/seed",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response_again.status_code == 200
    data_again = response_again.json()
    assert data_again["summary"]["users"] == 5
    assert data_again["summary"]["rules"] == 10
