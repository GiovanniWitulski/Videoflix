from rest_framework.generics import ListAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.http import FileResponse, Http404
from ..models import Video
from .serializers import VideoSerializer
import os
from django.conf import settings

class VideoListView(ListAPIView):
    """
    Handles the retrieval of video lists.
    """
    queryset = Video.objects.all().order_by('-created_at') 
    serializer_class = VideoSerializer
    permission_classes = [IsAuthenticated]

class VideoHLSView(APIView):
    """
    Handles serving of HLS playlist files.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, movie_id, resolution):
        """
        Retrieves the HLS master playlist for a specific video and resolution.

        Description:
        Serves the `index.m3u8` file required for streaming the video in the requested resolution.

        URL Parameters:
        - `movie_id` (int): The ID of the video.
        - `resolution` (str): The desired resolution (e.g., '480p', '720p', '1080p').

        Permissions:
        - JWT Authentication required.

        Success Response:
        - Status Code: 200 OK
        - Content-Type: `application/vnd.apple.mpegurl`
        - Content: The HLS manifest file content.

        Error Responses:
        - 404 Not Found: The video or the specific resolution playlist does not exist.
        """
        path = os.path.join(settings.MEDIA_ROOT, f'hls/{movie_id}/{resolution}/index.m3u8')
        
        if os.path.exists(path):
            return FileResponse(open(path, 'rb'), content_type='application/vnd.apple.mpegurl')
        raise Http404

class VideoSegmentView(APIView):
    """
    Handles serving of HLS video segments.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, movie_id, resolution, segment):
        """
        Retrieves a specific HLS video segment.

        Description:
        Serves the binary `.ts` (Transport Stream) file for a specific segment of the video stream.

        URL Parameters:
        - `movie_id` (int): The ID of the video.
        - `resolution` (str): The resolution of the segment (e.g., '480p').
        - `segment` (str): The filename of the segment (e.g., '000.ts').

        Permissions:
        - JWT Authentication required.

        Success Response:
        - Status Code: 200 OK
        - Content-Type: `video/MP2T`
        - Content: Binary video segment data.

        Error Responses:
        - 404 Not Found: The video segment does not exist.
        """
        path = os.path.join(settings.MEDIA_ROOT, f'hls/{movie_id}/{resolution}/{segment}')
        
        if os.path.exists(path):
            return FileResponse(open(path, 'rb'), content_type='video/MP2T')
        raise Http404