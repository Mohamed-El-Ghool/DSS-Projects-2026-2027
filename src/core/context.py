def roles(request):
    """Expose the user's roles to every template: {{ roles }} (a set of group names)."""
    if getattr(request, "user", None) and request.user.is_authenticated:
        if not hasattr(request, "_roles"):
            request._roles = set(request.user.groups.values_list("name", flat=True))
        return {"roles": request._roles}
    return {"roles": set()}
