from io import BytesIO
from unittest.mock import patch

from app.ai.face_service import FaceService
from tests.conftest import make_user_with_face


def _fake_photo(name="photo.jpg"):
    return (BytesIO(b"fake-image-bytes"), name)


def test_matches_identical_embeddings():
    import app.ai.face_service as face_service_module

    face_service_module._recognizer_cache.clear()
    service = FaceService("detector.onnx", "recognizer-identical.onnx")
    with patch("cv2.FaceRecognizerSF.create") as mock_create:
        mock_recognizer = mock_create.return_value
        mock_recognizer.match.return_value = 1.0
        assert service.matches([0.1] * 128, [0.1] * 128, threshold=0.363) is True


def test_does_not_match_dissimilar_embeddings():
    import app.ai.face_service as face_service_module

    face_service_module._recognizer_cache.clear()
    service = FaceService("detector.onnx", "recognizer-dissimilar.onnx")
    with patch("cv2.FaceRecognizerSF.create") as mock_create:
        mock_recognizer = mock_create.return_value
        mock_recognizer.match.return_value = 0.05
        assert service.matches([0.1] * 128, [0.9] * 128, threshold=0.363) is False


def test_login_without_enrolled_face_succeeds_password_only(client, db):
    client.post(
        "/api/auth/register", json={"email": "noface@example.com", "password": "Password123"}
    )
    resp = client.post(
        "/api/auth/login", json={"email": "noface@example.com", "password": "Password123"}
    )
    assert resp.status_code == 200
    assert resp.get_json()["user"]["faceEnrolled"] is False


def test_login_with_enrolled_face_requires_photo(client, db):
    make_user_with_face(db, "facerequired@example.com")
    resp = client.post(
        "/api/auth/login",
        data={"email": "facerequired@example.com", "password": "Password123!"},
    )
    assert resp.status_code == 422


def test_login_with_matching_face_succeeds(client, db):
    make_user_with_face(db, "facematch@example.com", embedding=[0.2] * 128)

    with patch("app.routes.auth.FaceService.process_upload", return_value=[0.2] * 128), \
         patch("app.routes.auth.FaceService.matches", return_value=True):
        resp = client.post(
            "/api/auth/login",
            data={
                "email": "facematch@example.com",
                "password": "Password123!",
                "photo": _fake_photo(),
            },
            content_type="multipart/form-data",
        )
    assert resp.status_code == 200
    assert resp.get_json()["user"]["faceEnrolled"] is True


def test_login_with_mismatched_face_is_rejected(client, db):
    make_user_with_face(db, "facemismatch@example.com", embedding=[0.2] * 128)

    with patch("app.routes.auth.FaceService.process_upload", return_value=[0.9] * 128), \
         patch("app.routes.auth.FaceService.matches", return_value=False):
        resp = client.post(
            "/api/auth/login",
            data={
                "email": "facemismatch@example.com",
                "password": "Password123!",
                "photo": _fake_photo(),
            },
            content_type="multipart/form-data",
        )
    assert resp.status_code == 401
    assert resp.get_json()["code"] == "face_mismatch"


def test_wrong_password_rejected_before_face_check(client, db):
    make_user_with_face(db, "wrongpw@example.com", embedding=[0.2] * 128)

    resp = client.post(
        "/api/auth/login",
        data={
            "email": "wrongpw@example.com",
            "password": "WrongPassword1",
            "photo": _fake_photo(),
        },
        content_type="multipart/form-data",
    )
    assert resp.status_code == 401
    assert resp.get_json().get("code") != "face_mismatch"


def test_photo_upload_requires_authentication(client):
    resp = client.post("/api/auth/photo", data={}, content_type="multipart/form-data")
    assert resp.status_code == 401


def test_photo_upload_rejects_missing_file(client):
    register_resp = client.post(
        "/api/auth/register", json={"email": "photoupload@example.com", "password": "Password123"}
    )
    token = register_resp.get_json()["accessToken"]
    resp = client.post(
        "/api/auth/photo",
        data={},
        content_type="multipart/form-data",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_photo_upload_rejects_wrong_extension(client):
    register_resp = client.post(
        "/api/auth/register", json={"email": "badext@example.com", "password": "Password123"}
    )
    token = register_resp.get_json()["accessToken"]
    resp = client.post(
        "/api/auth/photo",
        data={"photo": _fake_photo("photo.gif")},
        content_type="multipart/form-data",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_profile_summary_includes_photo_url(db):
    from app.utils.serializers import profile_summary
    from tests.conftest import make_user_with_profile

    user, _ = make_user_with_profile(db, "summaryphoto@example.com")
    user.photo_filename = "abc123.jpg"
    db.session.commit()

    summary = profile_summary(user.id)
    assert summary["photoUrl"] == "/api/photos/abc123.jpg"


def test_profile_summary_photo_url_none_without_photo(db):
    from app.utils.serializers import profile_summary
    from tests.conftest import make_user_with_profile

    user, _ = make_user_with_profile(db, "summarynophoto@example.com")

    summary = profile_summary(user.id)
    assert summary["photoUrl"] is None
