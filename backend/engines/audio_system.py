"""
Ambient Audio System Engine

Generates and manages background music and ambient sounds
for virtual property tours.
"""

import os
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import logging
import wave
import struct
from scipy.io import wavfile
from scipy import signal
from pydub import AudioSegment

from backend.config import get_settings
from backend.engines.spatial_intelligence import RoomCategory

logger = logging.getLogger(__name__)
settings = get_settings()


class MusicMood(str, Enum):
    """Music mood categories."""
    CALM = "calm"
    UPLIFTING = "uplifting"
    ELEGANT = "elegant"
    MODERN = "modern"
    WARM = "warm"
    ENERGETIC = "energetic"


class AmbientType(str, Enum):
    """Types of ambient sounds."""
    CITY = "city"
    SUBURBAN = "suburban"
    RURAL = "rural"
    INDOOR = "indoor"
    NATURE = "nature"


@dataclass
class AudioProfile:
    """Audio profile for a tour."""
    music_tracks: List[str]
    ambient_sounds: List[Dict[str, Any]]
    voiceover_script: Optional[str]
    total_duration: float
    crossfade_duration: float = 2.0


@dataclass
class GeneratedAudio:
    """Result of audio generation."""
    file_path: str
    duration: float
    format: str
    channels: int
    sample_rate: int


class AudioSystemEngine:
    """
    Engine for generating and managing tour audio.
    """

    # Sample rates and formats
    SAMPLE_RATE = 44100
    CHANNELS = 2

    # Frequency mappings for ambient sounds
    AMBIENT_FREQUENCIES = {
        AmbientType.CITY: {"base": 200, "variation": 100},
        AmbientType.SUBURBAN: {"base": 150, "variation": 50},
        AmbientType.RURAL: {"base": 100, "variation": 80},
        AmbientType.INDOOR: {"base": 80, "variation": 30},
        AmbientType.NATURE: {"base": 120, "variation": 60},
    }

    def __init__(self):
        """Initialize the audio system engine."""
        self.temp_dir = settings.temp_dir
        os.makedirs(self.temp_dir, exist_ok=True)

    async def create_audio_profile(
        self,
        room_types: List[RoomCategory],
        property_style: str,
        duration: float,
        preferences: Optional[Dict[str, Any]] = None,
    ) -> AudioProfile:
        """
        Create an audio profile for a property tour.

        Args:
            room_types: Types of rooms in the tour
            property_style: Overall property style (luxury, modern, etc.)
            duration: Total tour duration in seconds
            preferences: User audio preferences

        Returns:
            AudioProfile with recommended audio elements
        """
        preferences = preferences or {}

        # Select music tracks based on style
        music_tracks = self._select_music_tracks(property_style, duration)

        # Determine ambient sounds based on room types
        ambient_sounds = self._select_ambient_sounds(room_types, property_style)

        # Generate voiceover script if requested
        voiceover = None
        if preferences.get("include_voiceover"):
            voiceover = preferences.get("voiceover_text", "")

        return AudioProfile(
            music_tracks=music_tracks,
            ambient_sounds=ambient_sounds,
            voiceover_script=voiceover,
            total_duration=duration,
            crossfade_duration=preferences.get("crossfade_duration", 2.0),
        )

    def _select_music_tracks(self, style: str, duration: float) -> List[str]:
        """Select appropriate music tracks for the property style."""
        # Map styles to music moods
        style_mood_map = {
            "luxury": [MusicMood.ELEGANT, MusicMood.CALM],
            "modern": [MusicMood.MODERN, MusicMood.UPLIFTING],
            "classic": [MusicMood.ELEGANT, MusicMood.WARM],
            "family": [MusicMood.WARM, MusicMood.UPLIFTING],
            "minimal": [MusicMood.CALM, MusicMood.MODERN],
            "cinematic": [MusicMood.ELEGANT, MusicMood.ENERGETIC],
        }

        moods = style_mood_map.get(style, [MusicMood.CALM])

        # In production, this would query the database for matching tracks
        # For now, return placeholder paths
        return [f"music/{mood.value}_track.mp3" for mood in moods]

    def _select_ambient_sounds(
        self, room_types: List[RoomCategory], style: str
    ) -> List[Dict[str, Any]]:
        """Select ambient sounds based on room types."""
        sounds = []

        # Determine if property has outdoor spaces
        has_outdoor = RoomCategory.OUTDOOR in room_types

        if has_outdoor:
            sounds.append({
                "type": AmbientType.NATURE,
                "volume": 0.15,
                "segments": ["outdoor"],
            })

        # Add subtle indoor ambience
        sounds.append({
            "type": AmbientType.INDOOR,
            "volume": 0.1,
            "segments": ["all"],
        })

        # Add kitchen sounds for kitchen segments
        if RoomCategory.KITCHEN in room_types:
            sounds.append({
                "type": AmbientType.INDOOR,
                "subtype": "kitchen",
                "volume": 0.08,
                "segments": ["kitchen"],
            })

        return sounds

    async def generate_background_audio(
        self,
        profile: AudioProfile,
        output_path: str,
    ) -> GeneratedAudio:
        """
        Generate complete background audio track for a tour.

        Args:
            profile: Audio profile to use
            output_path: Path for output file

        Returns:
            GeneratedAudio with file information
        """
        duration = profile.total_duration

        # Generate or load music
        music_audio = await self._create_music_track(
            profile.music_tracks, duration
        )

        # Generate ambient layer
        ambient_audio = await self._create_ambient_layer(
            profile.ambient_sounds, duration
        )

        # Mix audio layers
        mixed = self._mix_audio_layers([
            (music_audio, settings.default_background_music_volume),
            (ambient_audio, settings.default_ambient_volume),
        ])

        # Export
        mixed.export(output_path, format="mp3")

        return GeneratedAudio(
            file_path=output_path,
            duration=duration,
            format="mp3",
            channels=self.CHANNELS,
            sample_rate=self.SAMPLE_RATE,
        )

    async def _create_music_track(
        self, track_paths: List[str], duration: float
    ) -> AudioSegment:
        """Create music track, either from files or generated."""
        # Try to load existing tracks
        for path in track_paths:
            if os.path.exists(path):
                audio = AudioSegment.from_file(path)
                # Loop or trim to duration
                return self._adjust_duration(audio, duration)

        # Generate placeholder music if no tracks found
        return self._generate_ambient_music(duration, MusicMood.CALM)

    def _generate_ambient_music(
        self, duration: float, mood: MusicMood
    ) -> AudioSegment:
        """Generate simple ambient background music."""
        samples = int(duration * self.SAMPLE_RATE)

        # Generate base tone
        t = np.linspace(0, duration, samples, False)

        # Choose frequencies based on mood
        mood_frequencies = {
            MusicMood.CALM: [220, 277, 330],  # A minor chord
            MusicMood.ELEGANT: [261, 329, 392],  # C major chord
            MusicMood.MODERN: [220, 293, 349],  # D minor chord
            MusicMood.WARM: [246, 311, 369],  # B major chord
            MusicMood.UPLIFTING: [261, 329, 392],  # C major chord
            MusicMood.ENERGETIC: [293, 369, 440],  # D major chord
        }

        frequencies = mood_frequencies.get(mood, [220, 277, 330])

        # Generate layered tones
        audio = np.zeros(samples)
        for freq in frequencies:
            # Add sine wave with envelope
            wave = np.sin(2 * np.pi * freq * t)
            # Apply slow envelope
            envelope = np.sin(np.pi * t / duration) ** 0.5
            audio += wave * envelope * 0.2

        # Normalize
        audio = audio / np.max(np.abs(audio)) * 0.7

        # Convert to 16-bit
        audio_int = (audio * 32767).astype(np.int16)

        # Create stereo
        stereo = np.column_stack([audio_int, audio_int])

        # Convert to AudioSegment
        return AudioSegment(
            stereo.tobytes(),
            frame_rate=self.SAMPLE_RATE,
            sample_width=2,
            channels=2,
        )

    async def _create_ambient_layer(
        self, ambient_sounds: List[Dict[str, Any]], duration: float
    ) -> AudioSegment:
        """Create ambient sound layer."""
        if not ambient_sounds:
            # Return silence
            return AudioSegment.silent(duration=int(duration * 1000))

        # Generate ambient sounds
        combined = AudioSegment.silent(duration=int(duration * 1000))

        for sound_config in ambient_sounds:
            ambient_type = sound_config.get("type", AmbientType.INDOOR)
            volume = sound_config.get("volume", 0.1)

            # Generate ambient sound
            ambient = self._generate_ambient_sound(
                ambient_type, duration, volume
            )
            combined = combined.overlay(ambient)

        return combined

    def _generate_ambient_sound(
        self,
        ambient_type: AmbientType,
        duration: float,
        volume: float,
    ) -> AudioSegment:
        """Generate ambient background sound."""
        samples = int(duration * self.SAMPLE_RATE)

        # Get frequency parameters
        freq_params = self.AMBIENT_FREQUENCIES.get(
            ambient_type, {"base": 100, "variation": 50}
        )

        # Generate filtered noise for ambient effect
        noise = np.random.randn(samples)

        # Design low-pass filter for ambient sound
        nyquist = self.SAMPLE_RATE / 2
        cutoff = freq_params["base"] / nyquist
        b, a = signal.butter(4, min(cutoff, 0.99), btype="low")
        filtered = signal.filtfilt(b, a, noise)

        # Add some variation
        t = np.linspace(0, duration, samples, False)
        modulation = np.sin(2 * np.pi * 0.1 * t) * 0.3 + 0.7
        filtered = filtered * modulation

        # Normalize and apply volume
        filtered = filtered / np.max(np.abs(filtered)) * volume

        # Convert to 16-bit
        audio_int = (filtered * 32767).astype(np.int16)

        # Create stereo
        stereo = np.column_stack([audio_int, audio_int])

        return AudioSegment(
            stereo.tobytes(),
            frame_rate=self.SAMPLE_RATE,
            sample_width=2,
            channels=2,
        )

    def _mix_audio_layers(
        self, layers: List[Tuple[AudioSegment, float]]
    ) -> AudioSegment:
        """Mix multiple audio layers with specified volumes."""
        if not layers:
            return AudioSegment.silent(duration=1000)

        # Start with first layer
        mixed = layers[0][0] + (layers[0][1] * 10 - 10)  # Convert to dB adjustment

        # Overlay remaining layers
        for audio, volume in layers[1:]:
            adjusted = audio + (volume * 10 - 10)  # Convert to dB
            mixed = mixed.overlay(adjusted)

        return mixed

    def _adjust_duration(
        self, audio: AudioSegment, target_duration: float
    ) -> AudioSegment:
        """Adjust audio to target duration (loop or trim)."""
        target_ms = int(target_duration * 1000)
        current_ms = len(audio)

        if current_ms < target_ms:
            # Loop audio
            loops_needed = (target_ms // current_ms) + 1
            audio = audio * loops_needed

        # Trim to exact duration
        audio = audio[:target_ms]

        # Add fade out
        audio = audio.fade_out(2000)

        return audio

    async def generate_voiceover(
        self,
        script: str,
        output_path: str,
        voice_settings: Optional[Dict[str, Any]] = None,
    ) -> GeneratedAudio:
        """
        Generate voiceover from script.

        Note: In production, this would use a TTS service.
        """
        # Placeholder - would integrate with TTS service
        # For now, return empty audio
        duration = len(script.split()) * 0.5  # Rough estimate

        silence = AudioSegment.silent(duration=int(duration * 1000))
        silence.export(output_path, format="mp3")

        return GeneratedAudio(
            file_path=output_path,
            duration=duration,
            format="mp3",
            channels=1,
            sample_rate=self.SAMPLE_RATE,
        )

    def get_music_recommendations(
        self, property_style: str, features: List[str]
    ) -> List[Dict[str, Any]]:
        """Get music recommendations based on property characteristics."""
        recommendations = []

        # Base recommendations by style
        style_recs = {
            "luxury": [
                {"genre": "classical", "mood": "elegant", "tempo": "slow"},
                {"genre": "jazz", "mood": "sophisticated", "tempo": "moderate"},
            ],
            "modern": [
                {"genre": "electronic", "mood": "modern", "tempo": "moderate"},
                {"genre": "ambient", "mood": "calm", "tempo": "slow"},
            ],
            "family": [
                {"genre": "acoustic", "mood": "warm", "tempo": "moderate"},
                {"genre": "pop", "mood": "uplifting", "tempo": "moderate"},
            ],
        }

        recommendations = style_recs.get(property_style, [
            {"genre": "ambient", "mood": "calm", "tempo": "slow"}
        ])

        # Adjust based on features
        if "pool" in features or "outdoor" in features:
            recommendations.append({
                "genre": "tropical",
                "mood": "relaxed",
                "tempo": "slow",
            })

        if "fireplace" in features:
            recommendations.append({
                "genre": "acoustic",
                "mood": "warm",
                "tempo": "slow",
            })

        return recommendations

    def calculate_audio_timeline(
        self,
        segments: List[Dict[str, Any]],
        audio_profile: AudioProfile,
    ) -> List[Dict[str, Any]]:
        """Calculate timeline for audio elements across tour segments."""
        timeline = []
        current_time = 0

        for segment in segments:
            duration = segment.get("duration", 5.0)

            entry = {
                "start_time": current_time,
                "end_time": current_time + duration,
                "music_volume": settings.default_background_music_volume,
                "ambient_volume": settings.default_ambient_volume,
            }

            # Adjust volumes for specific segments
            room_type = segment.get("room_type", "")
            if room_type == "outdoor":
                entry["ambient_volume"] *= 1.5  # Louder ambient for outdoor
            elif room_type == "bathroom":
                entry["music_volume"] *= 0.8  # Quieter music for bathroom

            timeline.append(entry)
            current_time += duration

        return timeline
