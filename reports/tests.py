from io import BytesIO
import os
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from PIL import Image
from django.core.exceptions import ImproperlyConfigured
from django.db.models.fields.files import FieldFile

from iaksyon import settings as project_settings

from .models import Report


class ReportCoreFeatureTests(TestCase):
    report_data = {
        "title": "Damaged road",
        "description": "A pothole is blocking part of the lane.",
        "category": Report.Category.ROAD,
        "location": "Main Street",
    }

    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        cls.resident = user_model.objects.create_user(
            username="resident",
            email="resident@example.com",
            role=user_model.Role.RESIDENT,
        )
        cls.other_resident = user_model.objects.create_user(
            username="other",
            email="other@example.com",
            role=user_model.Role.RESIDENT,
        )
        cls.admin = user_model.objects.create_user(
            username="administrator",
            email="administrator@example.com",
            role=user_model.Role.ADMIN,
        )

    def setUp(self):
        self.client.force_login(self.resident)

    def make_report(self, **overrides):
        data = self.report_data | {"resident": self.resident} | overrides
        return Report.objects.create(**data)

    def submit_report(self, **overrides):
        return self.client.post(reverse("report_create"), self.report_data | overrides)

    def assert_rejected_creation(self, response, **expected_errors):
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "reports/report_form.html")
        errors = response.context["form"].errors.as_data()
        for field, code in expected_errors.items():
            self.assertIn(code, [error.code for error in errors.get(field, [])], field)
        self.assertFalse(Report.objects.exists())

    def test_valid_report_creation(self):
        response = self.submit_report()

        self.assertRedirects(response, reverse("resident_dashboard"))
        report = Report.objects.get()
        self.assertEqual(report.resident_id, self.resident.pk)
        self.assertEqual(report.status, Report.Status.PENDING)
        for field, value in self.report_data.items():
            self.assertEqual(getattr(report, field), value)

    def test_empty_required_fields(self):
        response = self.submit_report(title="", description="", category="", location="")

        self.assert_rejected_creation(
            response, title="required", description="required",
            category="required", location="required",
        )

    def test_whitespace_only_input(self):
        response = self.submit_report(
            title=" \t ", description=" \n ", category=" ", location="   ",
        )

        self.assert_rejected_creation(
            response, title="required", description="required",
            category="invalid_choice", location="required",
        )

    def test_invalid_report_category(self):
        response = self.submit_report(category="UNKNOWN")

        self.assert_rejected_creation(response, category="invalid_choice")

    def test_exceeding_character_limit(self):
        title_limit = Report._meta.get_field("title").max_length
        location_limit = Report._meta.get_field("location").max_length
        response = self.submit_report(
            title="T" * (title_limit + 1), location="L" * (location_limit + 1),
        )

        self.assert_rejected_creation(response, title="max_length", location="max_length")

    def test_invalid_image_upload(self):
        photo = SimpleUploadedFile("invalid.png", b"plain text", content_type="image/png")

        response = self.submit_report(photo=photo)

        self.assert_rejected_creation(response, photo="invalid_image")

    def test_oversized_image_upload(self):
        with Image.new("RGB", (1400, 1400)) as image, BytesIO() as output:
            image.save(output, format="BMP")
            photo = SimpleUploadedFile("oversized.bmp", output.getvalue(), content_type="image/bmp")

        self.assertGreater(photo.size, 5 * 1024 * 1024)
        response = self.submit_report(photo=photo)

        self.assert_rejected_creation(response, photo="file_too_large")

    def test_unauthenticated_report_creation(self):
        self.client.logout()
        create_url = reverse("report_create")

        response = self.submit_report()

        self.assertRedirects(response, f"{reverse('login')}?next={create_url}")
        self.assertFalse(Report.objects.exists())

    def test_unauthorized_report_editing(self):
        report = self.make_report(resident=self.other_resident)
        edit_url = reverse("report_update", args=[report.pk])

        self.assertEqual(self.client.get(edit_url).status_code, 404)
        response = self.client.post(edit_url, self.report_data | {"title": "Unauthorized edit"})

        self.assertEqual(response.status_code, 404)
        report.refresh_from_db()
        self.assertEqual(report.title, self.report_data["title"])

    def test_unauthorized_report_deletion(self):
        report = self.make_report(resident=self.other_resident)

        response = self.client.post(reverse("report_delete", args=[report.pk]))

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Report.objects.filter(pk=report.pk).exists())

    @override_settings(STORAGES={
        "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    })
    def test_unauthorized_photo_access(self):
        with Image.new("RGB", (2, 2)) as image, BytesIO() as output:
            image.save(output, format="PNG")
            photo = SimpleUploadedFile("report.png", output.getvalue(), content_type="image/png")
        report = self.make_report(resident=self.other_resident, photo=photo)
        photo_url = reverse("report_photo", args=[report.pk])

        self.assertEqual(self.client.get(photo_url).status_code, 404)

        self.client.force_login(self.other_resident)
        response = self.client.get(photo_url)
        self.addCleanup(response.close)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/png")

    def test_photo_access_allows_admin(self):
        with Image.new("RGB", (2, 2)) as image, BytesIO() as output:
            image.save(output, format="PNG")
            photo = SimpleUploadedFile("report.png", output.getvalue(), content_type="image/png")
        report = self.make_report(photo=photo)
        self.client.force_login(self.admin)

        response = self.client.get(reverse("report_photo", args=[report.pk]))

        self.addCleanup(response.close)
        self.assertEqual(response.status_code, 200)

    def test_missing_photo_object_returns_404(self):
        report = self.make_report(photo="reports/photos/missing.png")

        response = self.client.get(reverse("report_photo", args=[report.pk]))

        self.assertEqual(response.status_code, 404)

    def test_storage_configuration_uses_isolated_test_storage(self):
        self.assertTrue(project_settings.RUNNING_TESTS)
        self.assertEqual(
            project_settings.STORAGES["default"]["BACKEND"],
            "django.core.files.storage.InMemoryStorage",
        )

    def test_s3_storage_configuration_requires_all_variables(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesMessage(ImproperlyConfigured, "SUPABASE_S3_ENDPOINT_URL"):
                project_settings.supabase_s3_storage_options()

    def test_s3_storage_configuration_is_private_path_style_and_non_overwriting(self):
        values = {
            "SUPABASE_S3_ENDPOINT_URL": "https://example.storage.supabase.co/storage/v1/s3",
            "SUPABASE_S3_REGION": "test-region",
            "SUPABASE_STORAGE_BUCKET": "report-photos",
            "SUPABASE_S3_ACCESS_KEY_ID": "placeholder-access-key",
            "SUPABASE_S3_SECRET_ACCESS_KEY": "placeholder-secret-key",
        }
        with patch.dict(os.environ, values, clear=True):
            options = project_settings.supabase_s3_storage_options()

        self.assertEqual(options["addressing_style"], "path")
        self.assertEqual(options["signature_version"], "s3v4")
        self.assertIsNone(options["default_acl"])
        self.assertTrue(options["querystring_auth"])
        self.assertFalse(options["file_overwrite"])
        self.assertEqual(options["bucket_name"], "report-photos")

    @override_settings(STORAGES={
        "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    })
    def test_remote_missing_photo_is_returned_as_not_found(self):
        report = self.make_report(photo="reports/photos/absent.png")
        class ClientError(Exception):
            response = {"Error": {"Code": "NoSuchKey", "Message": "private detail"}}

        error = ClientError("private detail")
        with patch.object(FieldFile, "open", side_effect=error):
            response = self.client.get(reverse("report_photo", args=[report.pk]))

        self.assertEqual(response.status_code, 404)

    def test_unauthorized_admin_dashboard_access(self):
        response = self.client.get(reverse("admin_panel"))

        self.assertEqual(response.status_code, 403)

    def test_edit_own_pending_report(self):
        report = self.make_report()
        updated_data = self.report_data | {"title": "Road damage at the intersection"}

        response = self.client.post(reverse("report_update", args=[report.pk]), updated_data)

        self.assertRedirects(response, reverse("report_list"))
        report.refresh_from_db()
        self.assertEqual(report.title, updated_data["title"])
        self.assertEqual(report.resident_id, self.resident.pk)
        self.assertEqual(report.status, Report.Status.PENDING)

    def test_delete_own_pending_report(self):
        report = self.make_report()
        delete_url = reverse("report_delete", args=[report.pk])

        confirmation = self.client.get(delete_url)
        self.assertEqual(confirmation.status_code, 200)
        self.assertTemplateUsed(confirmation, "reports/report_confirm_delete.html")
        self.assertTrue(Report.objects.filter(pk=report.pk).exists())

        response = self.client.post(delete_url)

        self.assertRedirects(response, reverse("report_list"))
        self.assertFalse(Report.objects.filter(pk=report.pk).exists())

    def test_restricted_editing_of_in_progress_reports(self):
        report = self.make_report(status=Report.Status.IN_PROGRESS)
        edit_url = reverse("report_update", args=[report.pk])

        self.assertEqual(self.client.get(edit_url).status_code, 404)
        response = self.client.post(edit_url, self.report_data | {"title": "Blocked edit"})

        self.assertEqual(response.status_code, 404)
        report.refresh_from_db()
        self.assertEqual(report.title, self.report_data["title"])
        self.assertEqual(report.status, Report.Status.IN_PROGRESS)

    def test_restricted_deletion_of_resolved_reports(self):
        report = self.make_report(status=Report.Status.RESOLVED)
        delete_url = reverse("report_delete", args=[report.pk])

        self.assertEqual(self.client.get(delete_url).status_code, 404)
        response = self.client.post(delete_url)

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Report.objects.filter(pk=report.pk, status=Report.Status.RESOLVED).exists())

    def test_admin_report_status_update(self):
        report = self.make_report()
        self.client.force_login(self.admin)

        response = self.client.post(
            reverse("admin_report_update", args=[report.pk]),
            {"status": Report.Status.IN_PROGRESS},
        )

        self.assertRedirects(response, reverse("admin_report_list"))
        report.refresh_from_db()
        self.assertEqual(report.status, Report.Status.IN_PROGRESS)

    def test_invalid_admin_status_update(self):
        report = self.make_report(status=Report.Status.IN_PROGRESS)
        self.client.force_login(self.admin)

        response = self.client.post(
            reverse("admin_report_update", args=[report.pk]), {"status": "UNKNOWN"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "reports/admin_report_detail.html")
        errors = response.context["form"].errors.as_data().get("status", [])
        self.assertIn("invalid_choice", [error.code for error in errors])
        report.refresh_from_db()
        self.assertEqual(report.status, Report.Status.IN_PROGRESS)

    def test_csrf_protection(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.resident)

        response = csrf_client.post(reverse("report_create"), self.report_data)

        self.assertEqual(response.status_code, 403)
        self.assertFalse(Report.objects.exists())

    @override_settings(DEBUG=False)
    def test_custom_404_error_page(self):
        response = self.client.get("/no-such-iaksyon-page/")

        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, "404.html")
        self.assertContains(response, "iAksyon | Page not found", status_code=404)
