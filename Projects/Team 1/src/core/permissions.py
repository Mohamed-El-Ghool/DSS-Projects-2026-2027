from functools import wraps

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from core import constants as C

COACH_OR_ANALYST = (C.COACH, C.ANALYST)
STAFF = (C.COACH, C.ANALYST, C.MEDICAL)


def user_roles(user):
    return set(user.groups.values_list("name", flat=True))


def role_required(*roles):
    """Login + membership in at least one of the given role groups, otherwise 403 page."""
    def deco(view):
        @wraps(view)
        @login_required
        def wrapper(request, *args, **kwargs):
            if not (user_roles(request.user) & set(roles)):
                return render(request, "access_denied.html", status=403)
            return view(request, *args, **kwargs)
        return wrapper
    return deco
