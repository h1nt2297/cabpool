from django.contrib.auth.models import AbstractUser
from django.db import models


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
    
