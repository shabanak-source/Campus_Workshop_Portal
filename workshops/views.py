
from functools import wraps

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Workshop, WorkshopProposal, Profile
from .forms import (
    SignupForm,
    WorkshopForm,
    WorkshopProposalForm,
    ProfileForm,
)


def is_coordinator(user):
    return (
        user.is_authenticated
        and (
            user.is_superuser
            or user.groups.filter(name="Coordinator").exists()
        )
    )


def coordinator_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not is_coordinator(request.user):
            messages.error(request, "Coordinator access required.")
            return redirect("dashboard")
        return view_func(request, *args, **kwargs)
    return wrapper


def home(request):
    workshops = Workshop.objects.filter(
        start_datetime__gt=timezone.now()
    ).order_by("start_datetime")[:3]

    return render(request, "home.html", {"workshops": workshops})


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = SignupForm(request.POST, request.FILES)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created successfully!")
            return redirect("dashboard")
    else:
        form = SignupForm()

    return render(request, "signup.html", {"form": form})


class CustomLoginView(LoginView):
    template_name = "login.html"
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    next_page = "home"


@login_required
def dashboard(request):
    if is_coordinator(request.user):
        workshops = Workshop.objects.order_by("-created_at")
        proposals = WorkshopProposal.objects.filter(
            status="Pending"
        ).order_by("-submitted_at")

        return render(request, "coordinator_dashboard.html", {
            "workshops": workshops,
            "proposals": proposals,
        })

    proposals = WorkshopProposal.objects.filter(
        submitted_by=request.user
    ).order_by("-submitted_at")

    return render(request, "participant_dashboard.html", {
        "proposals": proposals,
    })


def workshop_list(request):
    query = request.GET.get("q", "").strip()

    workshops = Workshop.objects.all().order_by("start_datetime")

    if query:
        workshops = workshops.filter(title__icontains=query)

    paginator = Paginator(workshops, 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "workshop_list.html", {
        "page_obj": page_obj,
        "workshops": page_obj,
        "query": query,
    })


def workshop_detail(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)

    return render(request, "workshop_detail.html", {
        "workshop": workshop,
    })


@coordinator_required
def workshop_create(request):
    if request.method == "POST":
        form = WorkshopForm(request.POST)

        if form.is_valid():
            workshop = form.save(commit=False)
            workshop.created_by = request.user
            workshop.save()

            messages.success(request, "Workshop created successfully!")
            return redirect("workshop_list")
    else:
        form = WorkshopForm()

    return render(request, "workshop_form.html", {
        "form": form,
        "heading": "Create Workshop",
    })


@coordinator_required
def workshop_update(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)

    if request.method == "POST":
        form = WorkshopForm(request.POST, instance=workshop)

        if form.is_valid():
            form.save()
            messages.success(request, "Workshop updated successfully!")
            return redirect("workshop_detail", pk=workshop.pk)
    else:
        form = WorkshopForm(instance=workshop)

    return render(request, "workshop_form.html", {
        "form": form,
        "heading": "Update Workshop",
    })


@coordinator_required
@require_POST
def workshop_delete(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)
    workshop.delete()

    messages.success(request, "Workshop deleted successfully!")
    return redirect("workshop_list")


@login_required
def proposal_create(request):
    if request.method == "POST":
        form = WorkshopProposalForm(request.POST)

        if form.is_valid():
            proposal = form.save(commit=False)
            proposal.submitted_by = request.user
            proposal.save()

            messages.success(request, "Your proposal has been submitted!")
            return redirect("dashboard")
    else:
        form = WorkshopProposalForm()

    return render(request, "proposal_form.html", {
        "form": form,
    })


@coordinator_required
def proposal_list(request):
    proposals = WorkshopProposal.objects.all().order_by("-submitted_at")

    return render(request, "proposal_list.html", {
        "proposals": proposals,
    })


@coordinator_required
@require_POST
def proposal_approve(request, pk):
    with transaction.atomic():
        proposal = get_object_or_404(
            WorkshopProposal.objects.select_for_update(),
            pk=pk
        )

        if proposal.status != "Pending":
            messages.warning(request, "This proposal has already been reviewed.")
            return redirect("proposal_list")

        workshop = Workshop(
            title=proposal.title,
            speaker_name=proposal.speaker_name,
            start_datetime=proposal.start_datetime,
            end_datetime=proposal.end_datetime,
            venue=proposal.venue,
            seat_limit=proposal.seat_limit,
            description=proposal.description,
            created_by=request.user,
        )

        workshop.full_clean()
        workshop.save()

        proposal.status = "Approved"
        proposal.save(update_fields=["status"])

    messages.success(request, "Proposal approved and workshop published!")
    return redirect("proposal_list")


@coordinator_required
@require_POST
def proposal_reject(request, pk):
    proposal = get_object_or_404(WorkshopProposal, pk=pk)

    if proposal.status == "Pending":
        proposal.status = "Rejected"
        proposal.save(update_fields=["status"])
        messages.success(request, "Proposal rejected.")

    return redirect("proposal_list")


@login_required
def profile(request):
    profile_obj, _ = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":
        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=profile_obj
        )

        if form.is_valid():
            old_image = profile_obj.profile_image.name
            updated_profile = form.save()

            if old_image and old_image != updated_profile.profile_image.name:
                profile_obj.profile_image.storage.delete(old_image)

            messages.success(request, "Profile photo updated!")
            return redirect("profile")
    else:
        form = ProfileForm(instance=profile_obj)

    return render(request, "profile.html", {
        "profile": profile_obj,
        "form": form,
    })
