import subprocess
import os
import shutil

def convert_to_hls(video_path, video_id):
    """
    Converts a source video file into HLS (HTTP Live Streaming) format with multiple resolutions.

    Description:
    Iterates through defined resolutions (480p, 720p, 1080p). For each resolution, it uses `ffmpeg` to:
    1. Scale the video.
    2. Encode video to H.264 (libx264) and audio to AAC.
    3. Segment the output into 10-second chunks (`.ts` files).
    4. Generate a corresponding `index.m3u8` playlist.

    Args:
    - `video_path` (str): The absolute file path to the source video.
    - `video_id` (int/str): The ID of the video object, used to create a unique output directory structure.

    Output Structure:
    Creates a directory structure like: `media/hls/<video_id>/<resolution>/` containing the `.m3u8` playlist and `.ts` segment files.
    """
    base_output_dir = f"media/hls/{video_id}"
    
    resolutions = [
        ("480p", "854:480"),
        ("720p", "1280:720"),
        ("1080p", "1920:1080")
    ]

    for res_name, scale in resolutions:
        output_dir = os.path.join(base_output_dir, res_name)
        os.makedirs(output_dir, exist_ok=True)
        
        output_file = os.path.join(output_dir, "index.m3u8")
        
        cmd = [
            'ffmpeg',
            '-i', video_path,
            '-vf', f'scale={scale}',      
            '-c:v', 'libx264',            
            '-crf', '23',                 
            '-preset', 'fast',            
            '-c:a', 'aac',                
            '-b:a', '128k',               
            '-hls_time', '10',            
            '-hls_playlist_type', 'vod',
            '-hls_segment_filename', os.path.join(output_dir, "%03d.ts"),
            output_file
        ]
        
        subprocess.run(cmd, check=False)