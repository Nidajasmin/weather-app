from django.db import models

# Create your models here.


class FavoriteLocation(models.Model):
    name = models.CharField(max_length=100)
    latitude = models.FloatField()
    longitude = models.FloatField()
    user_ip = models.GenericIPAddressField()

    def __str__(self):
        return self.name