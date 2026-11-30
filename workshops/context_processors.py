
def campus_context(request):
    is_coordinator = False

    if request.user.is_authenticated:
        is_coordinator = (
            request.user.is_superuser
            or request.user.groups.filter(name="Coordinator").exists()
        )

    return {
        "is_coordinator": is_coordinator
    }
