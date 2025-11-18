"""
Video Generation Engine

Generates virtual tour videos with Ken Burns effects, transitions,
text overlays, and audio integration.
"""

import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import logging
import tempfile
from moviepy.editor import (
    ImageClip, VideoFileClip, CompositeVideoClip,
    concatenate_videoclips, AudioFileClip, CompositeAudioClip,
    TextClip, ColorClip
)
from moviepy.video.fx.all import fadein, fadeout, resize
import moviepy.video.fx.all as vfx

from backend.config import get_settings
from backend.engines.tour_planning import TourPlan, TourSegmentPlan

logger = logging.getLogger(__name__)
settings = get_settings()


@dataclass
class VideoConfig:
    """Configuration for video generation."""
    width: int = 1920
    height: int = 1080
    fps: int = 30
    codec: str = "libx264"
    audio_codec: str = "aac"
    preset: str = "medium"
    crf: int = 23  # Quality (lower = better)


@dataclass
class TextOverlayConfig:
    """Configuration for text overlays."""
    font: str = "Arial"
    font_size: int = 48
    color: str = "white"
    stroke_color: str = "black"
    stroke_width: int = 2
    position: str = "bottom_center"
    shadow: bool = True


class VideoGenerationEngine:
    """
    Engine for generating virtual tour videos with professional effects.
    """

    def __init__(self, config: Optional[VideoConfig] = None):
        """Initialize the video generation engine."""
        self.config = config or VideoConfig()
        self.temp_dir = settings.temp_dir
        os.makedirs(self.temp_dir, exist_ok=True)

    async def generate_tour_video(
        self,
        tour_plan: TourPlan,
        image_paths: Dict[int, str],
        output_path: str,
        audio_path: Optional[str] = None,
        branding: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Generate a complete tour video from a tour plan.

        Args:
            tour_plan: The planned tour with segments
            image_paths: Mapping of image IDs to file paths
            output_path: Path for the output video
            audio_path: Optional background audio
            branding: Optional branding configuration

        Returns:
            Path to the generated video
        """
        logger.info(f"Starting video generation with {len(tour_plan.segments)} segments")

        # Generate video clips for each segment
        clips = []
        for segment in tour_plan.segments:
            if segment.image_id not in image_paths:
                logger.warning(f"Image {segment.image_id} not found, skipping")
                continue

            image_path = image_paths[segment.image_id]
            clip = self._create_segment_clip(segment, image_path)

            # Add text overlays
            if segment.text_overlays:
                clip = self._add_text_overlays(clip, segment.text_overlays)

            clips.append(clip)

        if not clips:
            raise ValueError("No valid clips generated")

        # Apply transitions between clips
        video = self._apply_transitions(clips, tour_plan)

        # Add intro and outro
        if branding:
            video = self._add_branding(video, branding, tour_plan)

        # Add audio
        if audio_path:
            video = self._add_audio(video, audio_path)

        # Write final video
        logger.info(f"Writing video to {output_path}")
        video.write_videofile(
            output_path,
            fps=self.config.fps,
            codec=self.config.codec,
            audio_codec=self.config.audio_codec,
            preset=self.config.preset,
            threads=4,
            logger=None,  # Suppress moviepy logs
        )

        # Clean up
        video.close()
        for clip in clips:
            clip.close()

        logger.info("Video generation complete")
        return output_path

    def _create_segment_clip(
        self, segment: TourSegmentPlan, image_path: str
    ) -> ImageClip:
        """Create a video clip for a single segment with Ken Burns effect."""
        # Load and prepare image
        image = Image.open(image_path)
        image = self._prepare_image(image)

        # Convert to numpy array
        img_array = np.array(image)

        # Get camera movement parameters
        movement = segment.camera_movement
        start_zoom = movement.get("start_zoom", 1.0)
        end_zoom = movement.get("end_zoom", 1.1)
        pan_x = movement.get("pan_x", 0)
        pan_y = movement.get("pan_y", 0)
        duration = segment.duration

        # Create the Ken Burns effect
        def make_frame(t):
            # Calculate current zoom and position
            progress = t / duration

            # Apply easing
            eased_progress = self._ease_in_out(progress)

            current_zoom = start_zoom + (end_zoom - start_zoom) * eased_progress
            current_pan_x = pan_x * eased_progress
            current_pan_y = pan_y * eased_progress

            # Apply zoom and pan
            frame = self._apply_ken_burns(
                img_array, current_zoom, current_pan_x, current_pan_y
            )

            return frame

        # Create clip with Ken Burns effect
        clip = ImageClip(img_array, duration=duration)
        clip = clip.fl(lambda gf, t: make_frame(t))

        return clip

    def _prepare_image(self, image: Image.Image) -> Image.Image:
        """Prepare image for video (resize, pad to aspect ratio)."""
        target_width = self.config.width
        target_height = self.config.height
        target_ratio = target_width / target_height

        # Get current dimensions
        width, height = image.size
        current_ratio = width / height

        # Resize maintaining aspect ratio
        if current_ratio > target_ratio:
            # Image is wider - scale to height
            new_height = target_height
            new_width = int(target_height * current_ratio)
        else:
            # Image is taller - scale to width
            new_width = target_width
            new_height = int(target_width / current_ratio)

        # Add padding for Ken Burns (10% extra)
        new_width = int(new_width * 1.2)
        new_height = int(new_height * 1.2)

        image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        return image

    def _apply_ken_burns(
        self,
        image: np.ndarray,
        zoom: float,
        pan_x: float,
        pan_y: float,
    ) -> np.ndarray:
        """Apply Ken Burns effect (zoom and pan) to an image."""
        height, width = image.shape[:2]
        target_width = self.config.width
        target_height = self.config.height

        # Calculate crop region
        crop_width = int(target_width / zoom)
        crop_height = int(target_height / zoom)

        # Calculate center with pan offset
        center_x = width // 2 + int(pan_x * width * 0.1)
        center_y = height // 2 + int(pan_y * height * 0.1)

        # Calculate crop bounds
        x1 = max(0, center_x - crop_width // 2)
        y1 = max(0, center_y - crop_height // 2)
        x2 = min(width, x1 + crop_width)
        y2 = min(height, y1 + crop_height)

        # Adjust if bounds are exceeded
        if x2 - x1 < crop_width:
            x1 = max(0, x2 - crop_width)
        if y2 - y1 < crop_height:
            y1 = max(0, y2 - crop_height)

        # Crop and resize
        cropped = image[y1:y2, x1:x2]
        result = cv2.resize(cropped, (target_width, target_height))

        return result

    def _ease_in_out(self, t: float) -> float:
        """Apply ease-in-out easing function."""
        if t < 0.5:
            return 2 * t * t
        else:
            return 1 - pow(-2 * t + 2, 2) / 2

    def _add_text_overlays(
        self, clip: ImageClip, overlays: List[Dict[str, Any]]
    ) -> CompositeVideoClip:
        """Add text overlays to a clip."""
        text_clips = []

        for overlay in overlays:
            text = overlay.get("text", "")
            position = overlay.get("position", "bottom_center")
            style = overlay.get("style", "default")
            duration = overlay.get("duration", clip.duration)

            # Create text clip
            try:
                text_clip = TextClip(
                    text,
                    fontsize=self._get_font_size(style),
                    color="white",
                    font="Arial",
                    stroke_color="black",
                    stroke_width=2,
                )
            except Exception as e:
                # Fallback if font not available
                logger.warning(f"Could not create text clip: {e}")
                continue

            # Set position
            text_clip = text_clip.set_position(self._get_position(position))
            text_clip = text_clip.set_duration(min(duration, clip.duration))

            # Add fade effects
            text_clip = fadein(text_clip, 0.5)
            text_clip = fadeout(text_clip, 0.5)

            text_clips.append(text_clip)

        if text_clips:
            return CompositeVideoClip([clip] + text_clips)
        return clip

    def _get_font_size(self, style: str) -> int:
        """Get font size for text style."""
        sizes = {
            "title": 72,
            "subtitle": 48,
            "feature": 36,
            "default": 32,
        }
        return sizes.get(style, 32)

    def _get_position(self, position: str) -> Tuple[str, str]:
        """Convert position string to moviepy position tuple."""
        positions = {
            "top_left": ("left", "top"),
            "top_center": ("center", "top"),
            "top_right": ("right", "top"),
            "center": ("center", "center"),
            "bottom_left": ("left", "bottom"),
            "bottom_center": ("center", "bottom"),
            "bottom_right": ("right", "bottom"),
        }
        return positions.get(position, ("center", "bottom"))

    def _apply_transitions(
        self, clips: List[ImageClip], tour_plan: TourPlan
    ) -> CompositeVideoClip:
        """Apply transitions between clips."""
        if len(clips) <= 1:
            return clips[0] if clips else None

        result_clips = []
        current_time = 0

        for i, clip in enumerate(clips):
            # Set start time
            clip = clip.set_start(current_time)

            # Apply transition effects
            if i < len(tour_plan.segments) and tour_plan.segments[i].transition_to_next:
                transition = tour_plan.segments[i].transition_to_next
                transition_type = transition.get("type", "crossfade")
                transition_duration = transition.get("duration", 1.0)

                # Add fade out for crossfade
                if transition_type in ["crossfade", "fade"]:
                    clip = fadeout(clip, transition_duration)
                    if i > 0:
                        clip = fadein(clip, transition_duration)

            result_clips.append(clip)
            current_time += clip.duration

            # Overlap for crossfade
            if i < len(tour_plan.segments) - 1:
                transition = tour_plan.segments[i].transition_to_next
                if transition:
                    overlap = transition.get("duration", 1.0) * 0.5
                    current_time -= overlap

        return CompositeVideoClip(result_clips)

    def _add_branding(
        self,
        video: CompositeVideoClip,
        branding: Dict[str, Any],
        tour_plan: TourPlan,
    ) -> CompositeVideoClip:
        """Add intro/outro and watermark branding."""
        clips = []

        # Create intro
        if branding.get("include_intro", True) and tour_plan.opening_text:
            intro = self._create_title_card(
                tour_plan.opening_text,
                duration=3.0,
                background_color=branding.get("brand_color", "#2563eb"),
            )
            clips.append(intro)

        # Add main video
        if clips:
            video = video.set_start(clips[-1].duration)
        clips.append(video)

        # Create outro
        if branding.get("include_outro", True) and tour_plan.closing_text:
            outro = self._create_title_card(
                tour_plan.closing_text,
                duration=3.0,
                background_color=branding.get("brand_color", "#2563eb"),
            )
            outro = outro.set_start(video.end)
            clips.append(outro)

        # Add watermark/logo
        if branding.get("logo_path"):
            result = CompositeVideoClip(clips)
            result = self._add_watermark(result, branding["logo_path"])
            return result

        return CompositeVideoClip(clips)

    def _create_title_card(
        self,
        text: str,
        duration: float = 3.0,
        background_color: str = "#2563eb",
    ) -> CompositeVideoClip:
        """Create a title card with text."""
        # Create background
        bg = ColorClip(
            size=(self.config.width, self.config.height),
            color=self._hex_to_rgb(background_color),
        )
        bg = bg.set_duration(duration)

        # Create text
        try:
            text_clip = TextClip(
                text,
                fontsize=60,
                color="white",
                font="Arial",
                method="caption",
                size=(self.config.width - 200, None),
                align="center",
            )
            text_clip = text_clip.set_position("center")
            text_clip = text_clip.set_duration(duration)
            text_clip = fadein(text_clip, 0.5)
            text_clip = fadeout(text_clip, 0.5)

            return CompositeVideoClip([bg, text_clip])
        except Exception:
            return bg

    def _hex_to_rgb(self, hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to RGB tuple."""
        hex_color = hex_color.lstrip("#")
        return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))

    def _add_watermark(
        self, video: CompositeVideoClip, logo_path: str
    ) -> CompositeVideoClip:
        """Add a watermark logo to the video."""
        try:
            logo = ImageClip(logo_path)
            # Resize logo
            logo = logo.resize(height=50)
            logo = logo.set_opacity(0.7)
            logo = logo.set_position(("right", "bottom"))
            logo = logo.set_duration(video.duration)

            return CompositeVideoClip([video, logo])
        except Exception as e:
            logger.warning(f"Could not add watermark: {e}")
            return video

    def _add_audio(
        self, video: CompositeVideoClip, audio_path: str
    ) -> CompositeVideoClip:
        """Add background audio to the video."""
        try:
            audio = AudioFileClip(audio_path)

            # Loop audio if shorter than video
            if audio.duration < video.duration:
                loops_needed = int(video.duration / audio.duration) + 1
                audio = audio.fx(vfx.loop, n=loops_needed)

            # Trim to video length
            audio = audio.subclip(0, video.duration)

            # Add fade out
            audio = audio.audio_fadeout(2)

            return video.set_audio(audio)
        except Exception as e:
            logger.warning(f"Could not add audio: {e}")
            return video

    def generate_thumbnail(
        self, image_path: str, output_path: str, size: Tuple[int, int] = (1280, 720)
    ) -> str:
        """Generate a thumbnail for the tour."""
        image = Image.open(image_path)

        # Resize maintaining aspect ratio
        image.thumbnail(size, Image.Resampling.LANCZOS)

        # Create canvas of exact size
        canvas = Image.new("RGB", size, (0, 0, 0))

        # Paste centered
        offset = ((size[0] - image.width) // 2, (size[1] - image.height) // 2)
        canvas.paste(image, offset)

        # Save
        canvas.save(output_path, quality=85)
        return output_path

    async def generate_preview(
        self,
        tour_plan: TourPlan,
        image_paths: Dict[int, str],
        output_path: str,
        max_duration: float = 30.0,
    ) -> str:
        """Generate a short preview version of the tour."""
        # Select subset of segments
        total_segments = len(tour_plan.segments)
        if total_segments > 5:
            # Pick evenly distributed segments
            indices = [0, total_segments // 4, total_segments // 2,
                      3 * total_segments // 4, total_segments - 1]
            preview_segments = [tour_plan.segments[i] for i in indices]
        else:
            preview_segments = tour_plan.segments

        # Reduce durations
        for segment in preview_segments:
            segment.duration = min(segment.duration, max_duration / len(preview_segments))

        # Create modified plan
        preview_plan = TourPlan(
            segments=preview_segments,
            total_duration=sum(s.duration for s in preview_segments),
            style_recommendations=tour_plan.style_recommendations,
            music_recommendations=tour_plan.music_recommendations,
            opening_text="",
            closing_text="",
        )

        return await self.generate_tour_video(preview_plan, image_paths, output_path)
