from rest_framework import serializers
from video_app.models import Video

class VideoSerializer(serializers.ModelSerializer):
    thumbnail_url = serializers.FileField(source='thumbnail', read_only=True)
    
    class Meta:
        model = Video
        fields = ['id', 'title', 'description', 'video_file', 'thumbnail', 'thumbnail_url', 'created_at', 'category']