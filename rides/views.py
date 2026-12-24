from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from accounts.decorators import onboarding_required

@login_required
@onboarding_required


def home(request):
    return render(request, "rides/home.html")

