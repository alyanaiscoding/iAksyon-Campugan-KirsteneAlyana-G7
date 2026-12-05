
from zoneinfo import ZoneInfo
from django.contrib import messages
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    UserPassesTestMixin
)
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe
from django.views.generic import (
    CreateView,
    ListView,
    UpdateView,
    DeleteView,
    TemplateView
)
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.db.models import Count, Q, Value
from django.db.models.functions import Concat, TruncMonth
from accounts.models import CustomUser
from .models import Report
from .forms import ReportForm, ReportStatusForm


class LockReportForWriteMixin:
    http_method_names = ["get", "head", "post", "options"]

    # Check ownership and status on a row that stays locked through the write.
    def dispatch(self, request, *args, **kwargs):
        if request.method == "POST":
            with transaction.atomic():
                return super().dispatch(request, *args, **kwargs)
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.method == "POST":
            return queryset.select_for_update()
        return queryset


# RESIDENT - CREATE REPORT

class ReportCreateView(
    LoginRequiredMixin,
    UserPassesTestMixin,
    CreateView
):
    model = Report
    form_class = ReportForm
    template_name = "reports/report_form.html"
    success_url = reverse_lazy("resident_dashboard")

    def test_func(self):
        return self.request.user.role == CustomUser.Role.RESIDENT

    def form_valid(self, form):
        form.instance.resident = self.request.user

        response = super().form_valid(form)

        messages.success(
            self.request,
            "Report submitted successfully!"
        )

        return response


# RESIDENT - VIEW REPORTS

class ReportListView(
    LoginRequiredMixin,
    UserPassesTestMixin,
    ListView
):
    model = Report
    template_name = "reports/report_list.html"
    context_object_name = "reports"

    def test_func(self):
        return self.request.user.role == CustomUser.Role.RESIDENT

    def get_queryset(self):
        queryset = Report.objects.filter(
            resident=self.request.user
        ).order_by("-created_at")

        self.resident_reports = queryset
        self.search_query = self.request.GET.get("q", "").strip()
        self.status_filter = self.request.GET.get("status", "").strip()
        self.category_filter = self.request.GET.get("category", "").strip()

        if self.search_query:
            queryset = queryset.filter(
                Q(title__icontains=self.search_query)
                | Q(location__icontains=self.search_query)
            )

        valid_statuses = {value for value, _ in Report.Status.choices}
        valid_categories = {value for value, _ in Report.Category.choices}
        if self.status_filter in valid_statuses:
            queryset = queryset.filter(status=self.status_filter)
        if self.category_filter in valid_categories:
            queryset = queryset.filter(category=self.category_filter)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.resident_reports.status_counts())
        context.update({
            "search_query": self.search_query,
            "status_filter": self.status_filter,
            "category_filter": self.category_filter,
            "category_choices": Report.Category.choices,
            "has_filters": bool(self.search_query or self.status_filter or self.category_filter),
        })
        return context


# RESIDENT - UPDATE REPORT

class ReportUpdateView(
    LoginRequiredMixin,
    UserPassesTestMixin,
    LockReportForWriteMixin,
    UpdateView
):
    model = Report
    form_class = ReportForm
    template_name = "reports/report_edit.html"
    success_url = reverse_lazy("report_list")

    def test_func(self):
        return self.request.user.role == CustomUser.Role.RESIDENT

    def get_queryset(self):
        return super().get_queryset().filter(
            resident=self.request.user,
            status=Report.Status.PENDING
        )

    def form_valid(self, form):
        response = super().form_valid(form)

        messages.success(
            self.request,
            "Report updated successfully!"
        )

        return response


# RESIDENT - DELETE REPORT

class ReportDeleteView(
    LoginRequiredMixin,
    UserPassesTestMixin,
    LockReportForWriteMixin,
    DeleteView
):
    model = Report
    template_name = "reports/report_confirm_delete.html"
    success_url = reverse_lazy("report_list")

    def test_func(self):
        return self.request.user.role == CustomUser.Role.RESIDENT

    def get_queryset(self):
        return super().get_queryset().filter(
            resident=self.request.user,
            status=Report.Status.PENDING
        )

    def form_valid(self, form):
        response = super().form_valid(form)

        messages.success(
            self.request,
            "Report deleted successfully!"
        )

        return response


# ADMIN - VIEW ALL REPORTS

class AdminReportListView(
    LoginRequiredMixin,
    UserPassesTestMixin,
    ListView
):
    model = Report
    template_name = "reports/admin_report_list.html"
    context_object_name = "reports"

    def test_func(self):
        return self.request.user.role == CustomUser.Role.ADMIN

    def get_queryset(self):
        queryset = Report.objects.select_related("resident").order_by("-created_at")
        self.all_reports = queryset
        self.search_query = self.request.GET.get("q", "").strip()
        self.status_filter = self.request.GET.get("status", "").strip()
        self.category_filter = self.request.GET.get("category", "").strip()

        if self.search_query:
            queryset = queryset.annotate(
                resident_full_name=Concat(
                    "resident__first_name",
                    Value(" "),
                    "resident__last_name",
                )
            ).filter(
                Q(title__icontains=self.search_query)
                | Q(location__icontains=self.search_query)
                | Q(resident_full_name__icontains=self.search_query)
                | Q(resident__first_name__icontains=self.search_query)
                | Q(resident__last_name__icontains=self.search_query)
                | Q(resident__username__icontains=self.search_query)
            )

        valid_statuses = {value for value, _ in Report.Status.choices}
        valid_categories = {value for value, _ in Report.Category.choices}
        if self.status_filter in valid_statuses:
            queryset = queryset.filter(status=self.status_filter)
        if self.category_filter in valid_categories:
            queryset = queryset.filter(category=self.category_filter)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.all_reports.status_counts())
        context.update({
            "search_query": self.search_query,
            "status_filter": self.status_filter,
            "category_filter": self.category_filter,
            "status_choices": Report.Status.choices,
            "category_choices": Report.Category.choices,
            "has_filters": bool(self.search_query or self.status_filter or self.category_filter),
        })
        return context


# ADMIN - UPDATE REPORT STATUS

class AdminReportUpdateView(
    LoginRequiredMixin,
    UserPassesTestMixin,
    LockReportForWriteMixin,
    UpdateView
):
    model = Report
    form_class = ReportStatusForm
    template_name = "reports/admin_report_detail.html"
    success_url = reverse_lazy("admin_report_list")

    def test_func(self):
        return self.request.user.role == CustomUser.Role.ADMIN

    def form_valid(self, form):
        response = super().form_valid(form)

        messages.success(
            self.request,
            "Report status updated successfully!"
        )

        return response


# SECURE REPORT PHOTO ACCESS

@login_required
@require_safe
@never_cache
def report_photo(request, pk):
    reports = Report.objects.only("photo")
    if request.user.role == CustomUser.Role.RESIDENT:
        reports = reports.filter(resident=request.user)
    elif request.user.role != CustomUser.Role.ADMIN:
        raise Http404("Photo not found.")

    report = get_object_or_404(reports, pk=pk)

    if not report.photo:
        raise Http404("No photo attached.")

    try:
        return FileResponse(report.photo.open("rb"))
    except Exception as exc:
        if isinstance(exc, (FileNotFoundError, OSError)):
            raise Http404("Photo file not found.") from None
        # Avoid importing the S3 client in local development and tests. Only
        # translate S3's missing-object response; surface other failures safely.
        error_code = getattr(exc, "response", {}).get("Error", {}).get("Code")
        if exc.__class__.__name__ == "ClientError" and error_code in {"NoSuchKey", "404", "NotFound"}:
            raise Http404("Photo file not found.") from None
        return HttpResponse("Photo storage is temporarily unavailable.", status=503)


# ADMIN - ANALYTICS DASHBOARD

class AnalyticsDashboardView(
    LoginRequiredMixin,
    UserPassesTestMixin,
    TemplateView
):
    template_name = "dashboard/analytics_dashboard.html"

    def test_func(self):
        return self.request.user.role == CustomUser.Role.ADMIN

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        reports = Report.objects.all()

        # SUMMARY CARDS

        statistics = reports.status_counts()
        context.update(statistics)
        total = statistics["total_reports"]
        resolved = statistics["resolved_reports"]

        context["resolution_rate"] = (
            round((resolved / total) * 100, 2)
            if total > 0 else 0
        )

        # REPORTS BY CATEGORY

        category_counts = dict(
            reports.values("category")
            .annotate(count=Count("id"))
            .order_by("category")
            .values_list("category", "count")
        )

        context["category_labels"] = [
            label
            for value, label in Report.Category.choices
        ]

        context["category_counts"] = [
            category_counts.get(value, 0)
            for value, label in Report.Category.choices
        ]

        # REPORTS BY LOCATION

        location_data = list(
            reports.values("location")
            .annotate(count=Count("id"))
            .order_by("-count", "location")[:10]
        )

        context["location_labels"] = [
            item["location"]
            for item in location_data
        ]

        context["location_counts"] = [
            item["count"]
            for item in location_data
        ]

        # MONTHLY REPORT TRENDS

        monthly_data = list(
            reports.annotate(
                month=TruncMonth(
                    "created_at",
                    tzinfo=ZoneInfo("Asia/Manila")
                )
            )
            .values("month")
            .annotate(count=Count("id"))
            .order_by("month")
        )

        monthly_counts = {
            item["month"].date(): item["count"]
            for item in monthly_data
        }

        monthly_labels = []
        monthly_values = []

        # Include months with zero reports

        if monthly_data:
            current = monthly_data[0]["month"].date()
            last = monthly_data[-1]["month"].date()

            while current <= last:
                monthly_labels.append(
                    current.strftime("%b %Y")
                )

                monthly_values.append(
                    monthly_counts.get(current, 0)
                )

                if current.month == 12:
                    current = current.replace(
                        year=current.year + 1,
                        month=1
                    )
                else:
                    current = current.replace(
                        month=current.month + 1
                    )

        context["monthly_labels"] = monthly_labels
        context["monthly_counts"] = monthly_values

        return context
