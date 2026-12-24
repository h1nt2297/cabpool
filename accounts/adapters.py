import re

from django.contrib import messages
from django.shortcuts import redirect
from allauth.core.exceptions import ImmediateHttpResponse
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter

BITS_DOMAIN = "@pilani.bits-pilani.ac.in"


class BitsSocialAccountAdapter(DefaultSocialAccountAdapter):

    def pre_social_login(self, request, sociallogin):
        email = (sociallogin.user.email or "").lower()
        if not email.endswith(BITS_DOMAIN):
            messages.error(request,"Please login using a BITS email id")
            raise ImmediateHttpResponse(redirect("account_login"))
        
    def save_user(self, request, sociallogin, form=None):
        user = super().save_user(request, sociallogin, form)
        match = re.fullmatch(r"f(\d{4})\d+@pilani\.bits-pilani\.ac\.in", user.email.lower())
        #r before the string makes it a raw string so that python doesnt treat \d as escape sequence
        if match:
            user.joining_year = int(match.group(1))
            user.save()
        return user
    ## Non-student emails (faculty, PhD) keep joining_year = None, so they can't request rides.