from app.services.auth_service import AuthService
from app.models.user import UserRole


def test_demo_admin_routes_require_admin(client, db, admin_token):
    # Create a viewer user and login
    viewer = AuthService.create_user(
        db,
        email="viewer@test.com",
        password="viewer123",
        full_name="Viewer User",
        role=UserRole.VIEWER,
    )

    login_response = client.post(
        "/api/auth/login",
        json={"email": "viewer@test.com", "password": "viewer123"},
    )
    assert login_response.status_code == 200
    viewer_token = login_response.json()["access_token"]

    unauthorized = client.post(
        "/api/admin/demo/seed",
        headers={"Authorization": f"Bearer {viewer_token}"},
    )
    assert unauthorized.status_code == 403

    # Admin can seed and clear demo data
    seed_response = client.post(
        "/api/admin/demo/seed",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert seed_response.status_code == 200

    clear_response = client.delete(
        "/api/admin/demo/clear",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert clear_response.status_code == 200
    assert clear_response.json()["status"] == "success"
