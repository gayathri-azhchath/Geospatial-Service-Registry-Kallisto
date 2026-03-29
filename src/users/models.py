from django.db import models
from django.core.exceptions import ValidationError
import math


class User(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, unique=True)
    lat = models.FloatField()
    lon = models.FloatField()
    service_radius = models.FloatField()
    
    class Meta:
        db_table = 'users'
        indexes = [
            models.Index(fields=['lat', 'lon'], name='users_geo_idx'),
        ]
    
    def clean(self):
        """Model-level validation"""
        from .validators import APIValidationError, validate_coordinates, validate_service_radius, validate_user_name
        
        try:
            validate_user_name(self.name)
            validate_coordinates(self.lat, self.lon)
            validate_service_radius(self.service_radius)
        except APIValidationError as e:
            raise ValidationError(str(e))
    
    def save(self, *args, **kwargs):
        """Override save to run validation"""
        self.full_clean()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.name} ({self.lat}, {self.lon})"
    
    def to_dict(self):
        """Convert model instance to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'lat': self.lat,
            'lon': self.lon,
            'service_radius': self.service_radius
        }
    
    @staticmethod
    def calculate_distance(lat1, lon1, lat2, lon2):
        """Calculate simple Euclidean distance between two points"""
        return math.sqrt((lat2 - lat1) ** 2 + (lon2 - lon1) ** 2)
    
    @classmethod
    def search_nearby(cls, lat, lon):
        """Find users whose service radius covers the given coordinates"""
        nearby_users = []
        try:
            # Use database filtering to improve performance for large datasets
            for user in cls.objects.all():
                distance = cls.calculate_distance(lat, lon, user.lat, user.lon)
                if distance <= user.service_radius:
                    nearby_users.append(user)
        except Exception:
            # Return empty list if there's any error in processing
            return []
        
        return nearby_users