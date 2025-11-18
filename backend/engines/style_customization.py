"""
Style Customization Engine

Manages different presentation styles for virtual tours,
including pacing, transitions, colors, and visual treatment.
"""

from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class StylePreset(str, Enum):
    """Predefined style presets."""
    LUXURY = "luxury"
    MODERN = "modern"
    CLASSIC = "classic"
    FAMILY = "family"
    INVESTMENT = "investment"
    MINIMAL = "minimal"
    CINEMATIC = "cinematic"


class TransitionStyle(str, Enum):
    """Transition animation styles."""
    FADE = "fade"
    CROSSFADE = "crossfade"
    SLIDE = "slide"
    ZOOM = "zoom"
    DISSOLVE = "dissolve"
    WIPE = "wipe"


class PacingStyle(str, Enum):
    """Tour pacing styles."""
    SLOW = "slow"
    MODERATE = "moderate"
    FAST = "fast"
    DYNAMIC = "dynamic"


@dataclass
class ColorScheme:
    """Color scheme for tour styling."""
    primary: str = "#2563eb"  # Blue
    secondary: str = "#1e40af"
    accent: str = "#f59e0b"  # Amber
    text: str = "#ffffff"
    text_shadow: str = "#000000"
    overlay: str = "#000000"
    overlay_opacity: float = 0.3


@dataclass
class TypographyStyle:
    """Typography settings for text overlays."""
    title_font: str = "Arial"
    title_size: int = 72
    body_font: str = "Arial"
    body_size: int = 36
    feature_font: str = "Arial"
    feature_size: int = 48
    line_height: float = 1.4
    letter_spacing: float = 0.02


@dataclass
class MotionStyle:
    """Camera motion and animation settings."""
    pan_speed: float = 0.02
    zoom_speed: float = 0.02
    zoom_range: Tuple[float, float] = (1.0, 1.15)
    easing: str = "ease_in_out"
    movement_variance: float = 0.3


@dataclass
class TourStyle:
    """Complete tour style configuration."""
    name: str
    preset: StylePreset
    colors: ColorScheme = field(default_factory=ColorScheme)
    typography: TypographyStyle = field(default_factory=TypographyStyle)
    motion: MotionStyle = field(default_factory=MotionStyle)
    transition_type: TransitionStyle = TransitionStyle.CROSSFADE
    transition_duration: float = 1.0
    segment_duration: float = 5.0
    pacing: PacingStyle = PacingStyle.MODERATE
    include_text_overlays: bool = True
    text_animation: str = "fade"
    music_genre: str = "ambient"
    filter_preset: str = "none"


class StyleCustomizationEngine:
    """
    Engine for managing and applying tour styles.
    """

    # Predefined style configurations
    PRESET_STYLES = {
        StylePreset.LUXURY: {
            "colors": ColorScheme(
                primary="#1a1a1a",
                secondary="#2d2d2d",
                accent="#c9a227",  # Gold
                text="#ffffff",
                overlay_opacity=0.4,
            ),
            "typography": TypographyStyle(
                title_font="Georgia",
                title_size=80,
                body_font="Georgia",
                letter_spacing=0.05,
            ),
            "motion": MotionStyle(
                pan_speed=0.015,
                zoom_speed=0.015,
                zoom_range=(1.0, 1.1),
                easing="ease_out",
            ),
            "transition_type": TransitionStyle.DISSOLVE,
            "transition_duration": 1.5,
            "segment_duration": 6.0,
            "pacing": PacingStyle.SLOW,
            "music_genre": "classical",
            "filter_preset": "warm",
        },
        StylePreset.MODERN: {
            "colors": ColorScheme(
                primary="#2563eb",
                secondary="#1e40af",
                accent="#06b6d4",  # Cyan
                text="#ffffff",
            ),
            "typography": TypographyStyle(
                title_font="Helvetica",
                body_font="Helvetica",
                letter_spacing=0.02,
            ),
            "motion": MotionStyle(
                pan_speed=0.02,
                zoom_speed=0.025,
                zoom_range=(1.0, 1.15),
            ),
            "transition_type": TransitionStyle.CROSSFADE,
            "transition_duration": 1.0,
            "segment_duration": 5.0,
            "pacing": PacingStyle.MODERATE,
            "music_genre": "electronic",
            "filter_preset": "none",
        },
        StylePreset.CLASSIC: {
            "colors": ColorScheme(
                primary="#4a3728",
                secondary="#6b4423",
                accent="#8b4513",
                text="#f5f5dc",
            ),
            "typography": TypographyStyle(
                title_font="Times New Roman",
                body_font="Times New Roman",
                title_size=68,
            ),
            "motion": MotionStyle(
                pan_speed=0.015,
                zoom_speed=0.015,
                zoom_range=(1.0, 1.08),
            ),
            "transition_type": TransitionStyle.FADE,
            "transition_duration": 1.2,
            "segment_duration": 5.5,
            "pacing": PacingStyle.MODERATE,
            "music_genre": "acoustic",
            "filter_preset": "vintage",
        },
        StylePreset.FAMILY: {
            "colors": ColorScheme(
                primary="#16a34a",  # Green
                secondary="#15803d",
                accent="#fbbf24",  # Yellow
                text="#ffffff",
            ),
            "typography": TypographyStyle(
                title_font="Arial Rounded MT Bold",
                body_font="Arial",
                title_size=70,
            ),
            "motion": MotionStyle(
                pan_speed=0.02,
                zoom_speed=0.02,
                zoom_range=(1.0, 1.12),
            ),
            "transition_type": TransitionStyle.SLIDE,
            "transition_duration": 0.8,
            "segment_duration": 4.5,
            "pacing": PacingStyle.MODERATE,
            "music_genre": "acoustic",
            "filter_preset": "bright",
        },
        StylePreset.INVESTMENT: {
            "colors": ColorScheme(
                primary="#1e3a5f",
                secondary="#0f172a",
                accent="#3b82f6",
                text="#ffffff",
            ),
            "typography": TypographyStyle(
                title_font="Arial",
                body_font="Arial",
                title_size=60,
                body_size=32,
            ),
            "motion": MotionStyle(
                pan_speed=0.025,
                zoom_speed=0.025,
                zoom_range=(1.0, 1.12),
            ),
            "transition_type": TransitionStyle.CROSSFADE,
            "transition_duration": 0.8,
            "segment_duration": 4.0,
            "pacing": PacingStyle.FAST,
            "music_genre": "corporate",
            "filter_preset": "none",
        },
        StylePreset.MINIMAL: {
            "colors": ColorScheme(
                primary="#ffffff",
                secondary="#f5f5f5",
                accent="#000000",
                text="#000000",
                overlay="#ffffff",
                overlay_opacity=0.2,
            ),
            "typography": TypographyStyle(
                title_font="Helvetica Neue",
                body_font="Helvetica Neue",
                title_size=64,
                letter_spacing=0.1,
            ),
            "motion": MotionStyle(
                pan_speed=0.01,
                zoom_speed=0.01,
                zoom_range=(1.0, 1.05),
            ),
            "transition_type": TransitionStyle.FADE,
            "transition_duration": 1.0,
            "segment_duration": 5.0,
            "pacing": PacingStyle.SLOW,
            "music_genre": "ambient",
            "filter_preset": "none",
        },
        StylePreset.CINEMATIC: {
            "colors": ColorScheme(
                primary="#000000",
                secondary="#1a1a1a",
                accent="#dc2626",  # Red
                text="#ffffff",
                overlay_opacity=0.5,
            ),
            "typography": TypographyStyle(
                title_font="Bebas Neue",
                body_font="Open Sans",
                title_size=96,
            ),
            "motion": MotionStyle(
                pan_speed=0.03,
                zoom_speed=0.03,
                zoom_range=(1.0, 1.2),
                movement_variance=0.5,
            ),
            "transition_type": TransitionStyle.CROSSFADE,
            "transition_duration": 1.5,
            "segment_duration": 6.0,
            "pacing": PacingStyle.DYNAMIC,
            "music_genre": "cinematic",
            "filter_preset": "cinematic",
        },
    }

    def __init__(self):
        """Initialize the style customization engine."""
        self.custom_styles: Dict[str, TourStyle] = {}

    def get_preset_style(self, preset: StylePreset) -> TourStyle:
        """Get a predefined style preset."""
        config = self.PRESET_STYLES.get(preset, self.PRESET_STYLES[StylePreset.MODERN])

        return TourStyle(
            name=preset.value,
            preset=preset,
            colors=config.get("colors", ColorScheme()),
            typography=config.get("typography", TypographyStyle()),
            motion=config.get("motion", MotionStyle()),
            transition_type=config.get("transition_type", TransitionStyle.CROSSFADE),
            transition_duration=config.get("transition_duration", 1.0),
            segment_duration=config.get("segment_duration", 5.0),
            pacing=config.get("pacing", PacingStyle.MODERATE),
            music_genre=config.get("music_genre", "ambient"),
            filter_preset=config.get("filter_preset", "none"),
        )

    def create_custom_style(
        self,
        name: str,
        base_preset: StylePreset,
        customizations: Dict[str, Any],
    ) -> TourStyle:
        """Create a custom style based on a preset with modifications."""
        # Start with base preset
        style = self.get_preset_style(base_preset)
        style.name = name

        # Apply customizations
        if "colors" in customizations:
            for key, value in customizations["colors"].items():
                if hasattr(style.colors, key):
                    setattr(style.colors, key, value)

        if "typography" in customizations:
            for key, value in customizations["typography"].items():
                if hasattr(style.typography, key):
                    setattr(style.typography, key, value)

        if "motion" in customizations:
            for key, value in customizations["motion"].items():
                if hasattr(style.motion, key):
                    setattr(style.motion, key, value)

        # Apply direct customizations
        direct_fields = [
            "transition_type", "transition_duration", "segment_duration",
            "pacing", "music_genre", "filter_preset", "include_text_overlays",
            "text_animation"
        ]
        for field in direct_fields:
            if field in customizations:
                setattr(style, field, customizations[field])

        # Store custom style
        self.custom_styles[name] = style

        return style

    def recommend_style(
        self,
        property_info: Dict[str, Any],
        features: List[str],
    ) -> StylePreset:
        """Recommend a style preset based on property characteristics."""
        price = property_info.get("price", 0)
        property_type = property_info.get("property_type", "residential")

        # Price-based recommendations
        if price > 1500000:
            return StylePreset.LUXURY
        elif price > 800000:
            if "pool" in features or "wine_cellar" in features:
                return StylePreset.LUXURY
            return StylePreset.MODERN

        # Type-based recommendations
        if property_type == "commercial":
            return StylePreset.INVESTMENT
        elif property_type == "investment":
            return StylePreset.INVESTMENT

        # Feature-based recommendations
        if "modern_kitchen" in features or "smart_home" in features:
            return StylePreset.MODERN
        elif "fireplace" in features or "hardwood_floors" in features:
            return StylePreset.CLASSIC
        elif "backyard" in features or "playground" in features:
            return StylePreset.FAMILY

        # Default
        return StylePreset.MODERN

    def get_pacing_multiplier(self, pacing: PacingStyle) -> float:
        """Get duration multiplier for pacing style."""
        multipliers = {
            PacingStyle.SLOW: 1.3,
            PacingStyle.MODERATE: 1.0,
            PacingStyle.FAST: 0.7,
            PacingStyle.DYNAMIC: 1.0,  # Dynamic varies per segment
        }
        return multipliers.get(pacing, 1.0)

    def get_dynamic_duration(
        self,
        base_duration: float,
        segment_index: int,
        total_segments: int,
        features_count: int,
    ) -> float:
        """Calculate dynamic duration for a segment."""
        # Start slower, speed up in middle, slow down at end
        position = segment_index / max(total_segments - 1, 1)

        if position < 0.2:  # First 20%
            multiplier = 1.2
        elif position > 0.8:  # Last 20%
            multiplier = 1.1
        else:  # Middle
            multiplier = 0.9

        # Increase for feature-rich segments
        feature_bonus = min(features_count * 0.1, 0.3)

        return base_duration * multiplier * (1 + feature_bonus)

    def apply_filter_preset(
        self, filter_name: str
    ) -> Dict[str, Any]:
        """Get filter parameters for a preset."""
        filters = {
            "none": {
                "brightness": 1.0,
                "contrast": 1.0,
                "saturation": 1.0,
                "warmth": 0,
            },
            "warm": {
                "brightness": 1.05,
                "contrast": 1.05,
                "saturation": 1.1,
                "warmth": 10,
            },
            "cool": {
                "brightness": 1.0,
                "contrast": 1.05,
                "saturation": 0.95,
                "warmth": -10,
            },
            "vintage": {
                "brightness": 0.95,
                "contrast": 1.1,
                "saturation": 0.8,
                "warmth": 15,
                "vignette": 0.3,
            },
            "bright": {
                "brightness": 1.15,
                "contrast": 1.05,
                "saturation": 1.15,
                "warmth": 5,
            },
            "cinematic": {
                "brightness": 0.95,
                "contrast": 1.2,
                "saturation": 0.9,
                "warmth": -5,
                "vignette": 0.2,
            },
        }
        return filters.get(filter_name, filters["none"])

    def generate_style_css(self, style: TourStyle) -> str:
        """Generate CSS for web-based tour display."""
        return f"""
        .tour-container {{
            font-family: {style.typography.body_font}, sans-serif;
        }}

        .tour-title {{
            font-family: {style.typography.title_font}, sans-serif;
            font-size: {style.typography.title_size}px;
            color: {style.colors.text};
            text-shadow: 2px 2px 4px {style.colors.text_shadow};
            letter-spacing: {style.typography.letter_spacing}em;
        }}

        .tour-feature-text {{
            font-family: {style.typography.feature_font}, sans-serif;
            font-size: {style.typography.feature_size}px;
            color: {style.colors.text};
        }}

        .tour-overlay {{
            background-color: {style.colors.overlay};
            opacity: {style.colors.overlay_opacity};
        }}

        .tour-accent {{
            color: {style.colors.accent};
        }}

        .tour-primary {{
            background-color: {style.colors.primary};
        }}
        """

    def export_style(self, style: TourStyle) -> Dict[str, Any]:
        """Export style configuration to dictionary."""
        return {
            "name": style.name,
            "preset": style.preset.value,
            "colors": {
                "primary": style.colors.primary,
                "secondary": style.colors.secondary,
                "accent": style.colors.accent,
                "text": style.colors.text,
                "text_shadow": style.colors.text_shadow,
                "overlay": style.colors.overlay,
                "overlay_opacity": style.colors.overlay_opacity,
            },
            "typography": {
                "title_font": style.typography.title_font,
                "title_size": style.typography.title_size,
                "body_font": style.typography.body_font,
                "body_size": style.typography.body_size,
                "feature_font": style.typography.feature_font,
                "feature_size": style.typography.feature_size,
            },
            "motion": {
                "pan_speed": style.motion.pan_speed,
                "zoom_speed": style.motion.zoom_speed,
                "zoom_range": style.motion.zoom_range,
                "easing": style.motion.easing,
            },
            "transition_type": style.transition_type.value,
            "transition_duration": style.transition_duration,
            "segment_duration": style.segment_duration,
            "pacing": style.pacing.value,
            "music_genre": style.music_genre,
            "filter_preset": style.filter_preset,
        }

    def import_style(self, config: Dict[str, Any]) -> TourStyle:
        """Import style configuration from dictionary."""
        colors = ColorScheme(**config.get("colors", {}))
        typography = TypographyStyle(**config.get("typography", {}))

        motion_config = config.get("motion", {})
        if "zoom_range" in motion_config:
            motion_config["zoom_range"] = tuple(motion_config["zoom_range"])
        motion = MotionStyle(**motion_config)

        return TourStyle(
            name=config.get("name", "Imported"),
            preset=StylePreset(config.get("preset", "modern")),
            colors=colors,
            typography=typography,
            motion=motion,
            transition_type=TransitionStyle(config.get("transition_type", "crossfade")),
            transition_duration=config.get("transition_duration", 1.0),
            segment_duration=config.get("segment_duration", 5.0),
            pacing=PacingStyle(config.get("pacing", "moderate")),
            music_genre=config.get("music_genre", "ambient"),
            filter_preset=config.get("filter_preset", "none"),
        )
