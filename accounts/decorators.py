from functools import wraps

from django.shortcuts import redirect


def onboarding_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.has_completed_onboarding:
            return redirect("onboarding")
        
        return view_func(request, *args, **kwargs)
    return wrapper