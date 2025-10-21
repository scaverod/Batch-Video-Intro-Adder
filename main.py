

import os
import argparse
from moviepy import VideoFileClip, ImageClip, concatenate_videoclips

def add_intro_to_videos(video_folder, image_path, output_folder, duration):
    """
    Iterates through a folder of videos, adds an intro with the
    specified image and saves the result to an output folder.
    """
    
    # --- 1. Initial validations ---
    if not os.path.exists(image_path):
        print(f"Error: Image not found at '{image_path}'")
        return
        
    if not os.path.exists(video_folder):
        print(f"Error: Video folder not found at '{video_folder}'")
        return

    # Create output folder if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Output folder created at: {output_folder}")

    # --- 2. Search for video files ---
    # Common video extensions
    video_extensions = ('.mkv', '.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm')
    video_files = [f for f in os.listdir(video_folder) 
                   if f.lower().endswith(video_extensions)]
    
    if not video_files:
        print(f"No video files found in '{video_folder}'.")
        return

    print(f"Process started. Found {len(video_files)} videos.")
    print("-" * 30)

    # --- 3. Process each video ---
    for filename in video_files:
        video_path = os.path.join(video_folder, filename)
        output_path = os.path.join(output_folder, filename)
        
        # Skip files that already exist in the output folder
        if os.path.exists(output_path):
            print(f"Skipping '{filename}' (already exists in output folder).")
            continue

        print(f"Processing: {filename}...")
        
        main_clip = None
        intro_clip = None
        final_clip = None
        
        try:
            # 1. Load the main video
            main_clip = VideoFileClip(video_path)
            
            # 2. Create the image clip with specified duration
            intro_clip = ImageClip(image_path).with_duration(duration)
            
            # 3. Resize the image to match the video size
            # (Warning: this may stretch the image if aspect ratios don't match)
            intro_clip = intro_clip.resized(main_clip.size)
            
            # 4. Set FPS for the image clip (crucial for concatenation)
            # Use the main video's FPS, or 24 if the video has no FPS defined
            intro_clip = intro_clip.with_fps(main_clip.fps if main_clip.fps else 24)
        
            # 5. Concatenate (intro first, then the video)
            final_clip = concatenate_videoclips([intro_clip, main_clip], method="compose")
            
            # 6. Write the final file
            # Determine codec based on original file extension
            file_extension = os.path.splitext(filename)[1].lower()
            
            print(f"  Saving to: {output_path}")
            
            # Configure parameters based on extension
            if file_extension == '.mkv':
                final_clip.write_videofile(
                    output_path, 
                    codec='libx264',
                    audio_codec='aac',
                    temp_audiofile=f'temp-audio-{filename}.m4a',
                    remove_temp=True,
                    logger='bar'
                )
            elif file_extension == '.mp4':
                final_clip.write_videofile(
                    output_path, 
                    codec='libx264',
                    audio_codec='aac',
                    temp_audiofile=f'temp-audio-{filename}.m4a',
                    remove_temp=True,
                    logger='bar'
                )
            else:
                # For other extensions, use default configuration
                final_clip.write_videofile(
                    output_path,
                    temp_audiofile=f'temp-audio-{filename}.m4a',
                    remove_temp=True,
                    logger='bar'
                )
            
            print(f"  Completed: {filename}")

        except Exception as e:
            print(f"ERROR processing {filename}: {e}")
            print("  Make sure FFmpeg is installed (MoviePy requires it).")

        finally:
            # 7. Close clips to free memory (very important in loops)
            if main_clip:
                main_clip.close()
            if intro_clip:
                intro_clip.close()
            if final_clip:
                final_clip.close()

    print("-" * 30)
    print("Process finished.")

def main():
    # --- ArgParse configuration ---
    parser = argparse.ArgumentParser(
        description="Add an intro image to all videos in a folder.",
        formatter_class=argparse.RawTextHelpFormatter
    )
    
    # Argument 1: Video folder
    parser.add_argument(
        "video_folder", 
        help="Path to the folder containing videos (mkv, mp4, avi, mov, etc.)."
    )
    
    # Argument 2: Image path
    parser.add_argument(
        "image_path", 
        help="Path to the .jpg (or .png) image to use as intro."
    )
    
    # Argument 3: Output folder
    parser.add_argument(
        "output_folder", 
        help="Path to the folder where processed videos will be saved."
    )
    
    # Argument 4: Duration (optional, with default value)
    parser.add_argument(
        "-d", "--duration", 
        type=float, 
        default=5.0, 
        help="Duration (in seconds) of the intro image.\nDefault value: 5.0"
    )
    
    args = parser.parse_args()
    
    # --- Call to main function ---
    add_intro_to_videos(
        args.video_folder, 
        args.image_path, 
        args.output_folder, 
        args.duration
    )

if __name__ == "__main__":
    # Note: MoviePy may require FFmpeg to be installed on the system.
    # If you get an error, visit: https://ffmpeg.org/download.html
    main()
