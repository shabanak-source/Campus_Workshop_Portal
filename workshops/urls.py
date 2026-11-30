
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),

    path("signup/", views.signup, name="signup"),
    path("login/", views.CustomLoginView.as_view(), name="login"),
    path("logout/", views.CustomLogoutView.as_view(), name="logout"),

    path("dashboard/", views.dashboard, name="dashboard"),
    path("profile/", views.profile, name="profile"),

    path("workshops/", views.workshop_list, name="workshop_list"),
    path("workshops/<int:pk>/", views.workshop_detail, name="workshop_detail"),
    path("workshops/create/", views.workshop_create, name="workshop_create"),
    path("workshops/<int:pk>/edit/", views.workshop_update, name="workshop_update"),
    path("workshops/<int:pk>/delete/", views.workshop_delete, name="workshop_delete"),

    path("proposals/create/", views.proposal_create, name="proposal_create"),
    path("proposals/", views.proposal_list, name="proposal_list"),
    path("proposals/<int:pk>/approve/", views.proposal_approve, name="proposal_approve"),
    path("proposals/<int:pk>/reject/", views.proposal_reject, name="proposal_reject"),
]
