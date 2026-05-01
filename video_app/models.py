from django.db import models
from django.conf import settings
import os

class Video(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    video_file = models.FileField(upload_to='videos/')
    thumbnail = models.ImageField(upload_to='thumbnails/')
    created_at = models.DateTimeField(auto_now_add=True)
    
    CATEGORY_CHOICES = (
        ('drama', 'Drama'),
        ('romance', 'Romance'),
        ('documentary', 'Documentary'),
        ('action', 'Action'),
        ('comedy', 'Comedy'),
        ('horror', 'Horror'),
        ('sci-fi', 'Sci-Fi'),
        ('thriller', 'Thriller'),
        ('animation', 'Animation'),
        ('fantasy', 'Fantasy'),
        ('mystery', 'Mystery'),
        ('adventure', 'Adventure'),
        ('crime', 'Crime'),
        ('biography', 'Biography'),
        ('family', 'Family'),
        ('musical', 'Musical'),
        ('war', 'War'),
        ('western', 'Western'),
        ('history', 'History'),
        ('sport', 'Sport'),
        ('reality', 'Reality TV'),
        ('other', 'Other'),
    )
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='action')

    def __str__(self):
        return self.title