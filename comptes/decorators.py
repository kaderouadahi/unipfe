from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_requis(role):
    def decorateur(vue):
        @login_required
        @wraps(vue)
        def vue_protegee(request, *args, **kwargs):
            if request.user.role != role:
                raise PermissionDenied
            return vue(request, *args, **kwargs)
        return vue_protegee
    return decorateur
