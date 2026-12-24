from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone 

class User(AbstractUser):
    class Hostel(models.TextChoices):
        RAM = "RAM", "Ram Bhawan"
        BUDH = "BUDH","Budh Bhawan"
        SHANKAR = "SK", "Shankar Bhawan"
        VYAS = "VYAS", "Vyas Bhawan"
        GANDHI = "GN", "Gandhi Bhawan"
        KRISHNA = "KR", "Krishn Bhawan"
        ASHOK = "ASHOK", "Ashok Bhawan"
        RANA_PRATAP = "RP","Rana Pratap Bhawan"
        MALVIYA = "MALVIYA", "Malviya Bhawan"

    phone = models.CharField(max_length=15, blank=True)
    hostel = models.CharField(max_length=20,choices=Hostel.choices,blank=True)
    joining_year = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return self.email or self.username
    
    def year_of_study(self):
        if self.joining_year is None:
            return None
        today = timezone.localdate()
        year = today.year-self.joining_year
        if today.month>8:
            year += 1
        
        return year

    @property
    def has_completed_onboarding(self):
        return bool(self.phone and self.hostel)
    
