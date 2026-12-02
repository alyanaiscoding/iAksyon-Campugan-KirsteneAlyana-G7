from django.db import models
from django.conf import settings
from django.db.models import Count, Q


class ReportQuerySet(models.QuerySet):
    def status_counts(self):
        return self.aggregate(
            total_reports=Count("pk"),
            pending_reports=Count("pk", filter=Q(status=Report.Status.PENDING)),
            in_progress_reports=Count("pk", filter=Q(status=Report.Status.IN_PROGRESS)),
            resolved_reports=Count("pk", filter=Q(status=Report.Status.RESOLVED)),
        )


class Report(models.Model):

    class Category(models.TextChoices):
        ROAD = "ROAD", "Road Damage"
        GARBAGE = "GARBAGE", "Garbage"
        FLOODING = "FLOODING", "Flooding"
        STREETLIGHT = "STREETLIGHT", "Streetlight"
        OTHER = "OTHER", "Others"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        RESOLVED = "RESOLVED", "Resolved"

    resident = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reports"
    )

    title = models.CharField(max_length=150)

    description = models.TextField()

    category = models.CharField(
        max_length=20,
        choices=Category.choices
    )

    location = models.CharField(max_length=255)

    photo = models.ImageField(
    upload_to="reports/photos/",
    blank=True,
    null=True
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    objects = ReportQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(status__in=["PENDING", "IN_PROGRESS", "RESOLVED"]),
                name="report_valid_status",
            ),
            models.CheckConstraint(
                condition=Q(category__in=["ROAD", "GARBAGE", "FLOODING", "STREETLIGHT", "OTHER"]),
                name="report_valid_category",
            ),
            models.CheckConstraint(
                condition=Q(title__regex=r"\S", description__regex=r"\S", location__regex=r"\S"),
                name="report_required_text_nonblank",
            ),
        ]

    def __str__(self):
        return self.title