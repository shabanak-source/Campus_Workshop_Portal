from django.contrib import admin
from .models import Profile, Workshop, WorkshopProposal


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "profile_image")


@admin.register(Workshop)
class WorkshopAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "speaker_name",
        "start_datetime",
        "venue",
        "seat_limit",
        "created_by",
    )

    search_fields = ("title", "speaker_name", "venue")
    list_filter = ("start_datetime",)


@admin.register(WorkshopProposal)
class WorkshopProposalAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "speaker_name",
        "submitted_by",
        "status",
        "submitted_at",
    )

    list_filter = ("status", "submitted_at")
    search_fields = ("title", "speaker_name", "submitted_by__username")
 