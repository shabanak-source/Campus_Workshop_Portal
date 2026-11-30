
from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, FileExtensionValidator
from django.utils import timezone
from PIL import Image


MAX_IMAGE_SIZE = 2 * 1024 * 1024  # 2 MB


def validate_profile_image(image):
    if image.size > MAX_IMAGE_SIZE:
        raise ValidationError("Profile image must not exceed 2 MB.")

    try:
        image_file = Image.open(image)
        if image_file.format not in ["JPEG", "PNG", "WEBP"]:
            raise ValidationError("Only JPG, PNG and WEBP images are allowed.")
        image_file.verify()
        image.seek(0)
    except (OSError, ValueError):
        raise ValidationError("Please upload a valid image file.")


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    profile_image = models.ImageField(
        upload_to="profiles/",
        validators=[
            FileExtensionValidator(
                allowed_extensions=["jpg", "jpeg", "png", "webp"]
            ),
            validate_profile_image
        ]
    )

    def __str__(self):
        return f"{self.user.username}'s Profile"


class Workshop(models.Model):

    title = models.CharField(max_length=200)
    speaker_name = models.CharField(max_length=150)

    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()

    venue = models.CharField(max_length=200)

    seat_limit = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    description = models.TextField()

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="managed_workshops"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        super().clean()

        if self.start_datetime and self.start_datetime <= timezone.now():
            raise ValidationError({
                "start_datetime": "Workshop must be scheduled in the future."
            })

        if (
            self.start_datetime
            and self.end_datetime
            and self.end_datetime <= self.start_datetime
        ):
            raise ValidationError({
                "end_datetime": "End date and time must be after start date and time."
            })

        if self.seat_limit is not None and self.seat_limit < 1:
            raise ValidationError({
                "seat_limit": "Seat capacity must be at least 1."
            })

    @property
    def status(self):
        now = timezone.now()

        if self.start_datetime <= now < self.end_datetime:
            return "Ongoing"
        elif self.end_datetime <= now:
            return "Completed"
        return "Upcoming"

    def __str__(self):
        return self.title


class WorkshopProposal(models.Model):

    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
    ]

    title = models.CharField(max_length=200)
    speaker_name = models.CharField(max_length=150)

    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()

    venue = models.CharField(max_length=200)

    seat_limit = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    description = models.TextField()

    submitted_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="workshop_proposals"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending"
    )

    submitted_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        super().clean()

        if self.start_datetime and self.start_datetime <= timezone.now():
            raise ValidationError({
                "start_datetime": "Proposed workshop date must be in the future."
            })

        if (
            self.start_datetime
            and self.end_datetime
            and self.end_datetime <= self.start_datetime
        ):
            raise ValidationError({
                "end_datetime": "End date and time must be after start date and time."
            })

        if self.seat_limit is not None and self.seat_limit < 1:
            raise ValidationError({
                "seat_limit": "Seat capacity must be positive."
            })

    def __str__(self):
        return f"{self.title} - {self.status}"
