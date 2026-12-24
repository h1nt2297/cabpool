from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import OnboardingForm


@login_required
def onboarding(request):
    if request.method == "POST":
        form = OnboardingForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile saved.")
            return redirect("home")
    else:
        form = OnboardingForm(instance=request.user)
    return render(request, "accounts/onboarding.html", {"form": form})