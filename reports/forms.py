from django import forms
from PIL import Image
from .models import Report


class ReportPhotoWidget(forms.ClearableFileInput):
    template_name = "reports/widgets/photo_input.html"


class ReportPhotoField(forms.ImageField):
    def to_python(self, data):
        if data and data.size > 5 * 1024 * 1024:
            raise forms.ValidationError(
                "Photo size must not exceed 5 MB.", code="file_too_large"
            )

        photo = super().to_python(data)
        if photo is not None:
            # Pillow's verify() can accept files whose pixels cannot be decoded.
            try:
                with Image.open(photo) as image:
                    image.load()
            except (OSError, ValueError) as exc:
                raise forms.ValidationError(
                    self.error_messages["invalid_image"], code="invalid_image"
                ) from exc
            finally:
                photo.seek(0)

        return photo


class ReportForm(forms.ModelForm):

    class Meta:
        model = Report

        fields = [
            "title",
            "description",
            "category",
            "location",
            "photo",
        ]

        field_classes = {"photo": ReportPhotoField}

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Enter report title"
            }),
            "description": forms.Textarea(attrs={
                "placeholder": "Describe the community issue",
                "rows": 5
            }),
            "location": forms.TextInput(attrs={
                "placeholder": "Enter the location of the issue"
            }),
            "photo": ReportPhotoWidget(attrs={
                "accept": "image/*",
                "class": "photo-file-input",
            }),
        }


class ReportStatusForm(forms.ModelForm):
    status = forms.ChoiceField(
        choices=[("", "Select a status"), *Report.Status.choices],
    )

    class Meta:
        model = Report
        fields = ["status"]
