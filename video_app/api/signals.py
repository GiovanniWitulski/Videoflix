from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from ..models import Video
import django_rq
from .tasks import convert_to_hls
import django_rq
import os

@receiver(post_save, sender=Video)
def video_post_save(sender, instance, created, **kwargs):
    """
    Signal receiver that triggers HLS conversion after a new Video object is saved.

    Description:
    When a new `Video` instance is created, this function enqueues the `convert_to_hls` task 
    into the default Redis queue to process the video file asynchronously.
    """
    if created:
        queue = django_rq.get_queue('default', autocommit=True)
        queue.enqueue(convert_to_hls, instance.video_file.path, instance.id)