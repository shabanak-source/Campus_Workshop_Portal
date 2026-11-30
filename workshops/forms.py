
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.utils import timezone
from PIL import Image

from .models import Profile, Workshop, WorkshopProposal, MAX_IMAGE_SIZE


class SignupForm(UserCreationForm):

    email = forms.EmailField(required=True)

    profile_image = forms.ImageField(
        required=True,
        help_text="JPG, PNG or WEBP. Maximum size: 2 MB."
    )

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data["email"].lower()

        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("This email is already registered.")

        return email

    def clean_profile_image(self):
        image = self.cleaned_data["profile_image"]

        if image.size > MAX_IMAGE_SIZE:
            raise ValidationError("Image size must not exceed 2 MB.")

        try:
            image_file = Image.open(image)
            if image_file.format not in ["JPEG", "PNG", "WEBP"]:
                raise ValidationError("Only JPG, PNG and WEBP are allowed.")
            image_file.verify()
            image.seek(0)
        except (OSError, ValueError):
            raise ValidationError("Invalid image file.")

        return image

    def save(self, commit=True):
        user = super().save(commit=commit)

        if commit:
            Profile.objects.create(
                user=user,
                profile_image=self.cleaned_data["profile_image"]
            )

        return user


class WorkshopForm(forms.ModelForm):

    start_datetime = forms.DateTimeField(
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"})
    )

    end_datetime = forms.DateTimeField(
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"})
    )

    class Meta:
        model = Workshop
        fields = [
            "title",
            "speaker_name",
            "start_datetime",
            "end_datetime",
            "venue",
            "seat_limit",
            "description"
        ]

        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Workshop title"}),
            "speaker_name": forms.TextInput(attrs={"placeholder": "Speaker name"}),
            "venue": forms.TextInput(attrs={"placeholder": "Workshop venue"}),
            "seat_limit": forms.NumberInput(attrs={"min": "1"}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def clean(self):
        cleaned_data = super().clean()

        start = cleaned_data.get("start_datetime")
        end = cleaned_data.get("end_datetime")

        if start and start <= timezone.now():
            self.add_error(
                "start_datetime",
                "Workshop must be scheduled in the future."
            )

        if start and end and end <= start:
            self.add_error(
                "end_datetime",
                "End time must be after start time."
            )

        return cleaned_data


class WorkshopProposalForm(forms.ModelForm):

    start_datetime = forms.DateTimeField(
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"})
    )

    end_datetime = forms.DateTimeField(
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"})
    )

    class Meta:
        model = WorkshopProposal
        fields = [
            "title",
            "speaker_name",
            "start_datetime",
            "end_datetime",
            "venue",
            "seat_limit",
            "description"
        ]

        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Proposed workshop title"}),
            "speaker_name": forms.TextInput(attrs={"placeholder": "Speaker name"}),
            "venue": forms.TextInput(attrs={"placeholder": "Proposed venue"}),
            "seat_limit": forms.NumberInput(attrs={"min": "1"}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def clean(self):
        cleaned_data = super().clean()

        start = cleaned_data.get("start_datetime")
        end = cleaned_data.get("end_datetime")

        if start and start <= timezone.now():
            self.add_error(
                "start_datetime",
                "Proposed date must be in the future."
            )

        if start and end and end <= start:
            self.add_error(
                "end_datetime",
                "End time must be after start time."
            )

        return cleaned_data


class ProfileForm(forms.ModelForm):

    class Meta:
        model = Profile
        fields = ["profile_image"]

    def clean_profile_image(self):
        image = self.cleaned_data["profile_image"]

        if image.size > MAX_IMAGE_SIZE:
            raise ValidationError("Image must not exceed 2 MB.")

        try:
            image_file = Image.open(image)
            if image_file.format not in ["JPEG", "PNG", "WEBP"]:
                raise ValidationError("Only JPG, PNG and WEBP are allowed.")
            image_file.verify()
            image.seek(0)
        except (OSError, ValueError):
            raise ValidationError("Invalid image file.")

        return image
