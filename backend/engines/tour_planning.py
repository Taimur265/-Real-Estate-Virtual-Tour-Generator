"""
Tour Path Planning Engine

Plans optimal virtual tour paths based on spatial understanding,
feature identification, and property layout.
"""

from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import logging
import random

from backend.engines.spatial_intelligence import SpatialAnalysis, RoomCategory
from backend.engines.feature_identification import FeatureAnalysis, DetectedFeature

logger = logging.getLogger(__name__)


class TourPace(str, Enum):
    """Tour pacing styles."""
    SLOW = "slow"
    MODERATE = "moderate"
    FAST = "fast"


class EmphasisLevel(str, Enum):
    """Feature emphasis levels."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class TourSegmentPlan:
    """Planned segment for a tour."""
    image_id: int
    order: int
    duration: float
    camera_movement: Dict[str, Any]
    transition_to_next: Dict[str, Any]
    text_overlays: List[Dict[str, Any]]
    emphasis_level: EmphasisLevel


@dataclass
class TourPlan:
    """Complete tour plan."""
    segments: List[TourSegmentPlan]
    total_duration: float
    style_recommendations: Dict[str, Any]
    music_recommendations: List[str]
    opening_text: str
    closing_text: str


class TourPlanningEngine:
    """
    Engine for planning optimal virtual tour paths and presentations.
    """

    # Standard room order for tours
    STANDARD_ROOM_ORDER = [
        RoomCategory.ENTRY,
        RoomCategory.LIVING_ROOM,
        RoomCategory.DINING_ROOM,
        RoomCategory.KITCHEN,
        RoomCategory.BEDROOM,
        RoomCategory.BATHROOM,
        RoomCategory.OFFICE,
        RoomCategory.GARAGE,
        RoomCategory.OUTDOOR,
    ]

    # Duration multipliers by room type
    DURATION_MULTIPLIERS = {
        RoomCategory.LIVING_ROOM: 1.2,
        RoomCategory.KITCHEN: 1.3,
        RoomCategory.BEDROOM: 1.0,
        RoomCategory.BATHROOM: 0.8,
        RoomCategory.OUTDOOR: 1.4,
        RoomCategory.ENTRY: 0.7,
        RoomCategory.DINING_ROOM: 0.9,
        RoomCategory.OFFICE: 0.9,
        RoomCategory.GARAGE: 0.6,
        RoomCategory.HALLWAY: 0.5,
        RoomCategory.OTHER: 0.8,
    }

    def __init__(self):
        """Initialize the tour planning engine."""
        self.default_segment_duration = 5.0
        self.default_transition_duration = 1.0

    async def create_tour_plan(
        self,
        images: List[Dict[str, Any]],
        spatial_analyses: List[SpatialAnalysis],
        feature_analyses: List[FeatureAnalysis],
        property_info: Dict[str, Any],
        user_preferences: Optional[Dict[str, Any]] = None,
    ) -> TourPlan:
        """
        Create a complete tour plan for a property.

        Args:
            images: List of image data with IDs and paths
            spatial_analyses: Spatial analysis for each image
            feature_analyses: Feature analysis for each image
            property_info: Property metadata
            user_preferences: User customization preferences

        Returns:
            TourPlan with all segments and recommendations
        """
        preferences = user_preferences or {}

        # Determine optimal image order
        ordered_images = self._determine_image_order(
            images, spatial_analyses, preferences.get("custom_order")
        )

        # Calculate durations for each segment
        durations = self._calculate_durations(
            ordered_images,
            spatial_analyses,
            feature_analyses,
            preferences.get("pace", TourPace.MODERATE),
        )

        # Plan camera movements
        camera_movements = self._plan_camera_movements(
            ordered_images, spatial_analyses, feature_analyses
        )

        # Plan transitions
        transitions = self._plan_transitions(
            ordered_images, spatial_analyses, preferences.get("transition_style")
        )

        # Generate text overlays
        text_overlays = self._generate_text_overlays(
            ordered_images, feature_analyses, property_info
        )

        # Create segments
        segments = []
        for i, img in enumerate(ordered_images):
            img_idx = images.index(img)
            emphasis = self._determine_emphasis(
                spatial_analyses[img_idx], feature_analyses[img_idx]
            )

            segment = TourSegmentPlan(
                image_id=img["id"],
                order=i,
                duration=durations[i],
                camera_movement=camera_movements[i],
                transition_to_next=transitions[i] if i < len(transitions) else {},
                text_overlays=text_overlays.get(img["id"], []),
                emphasis_level=emphasis,
            )
            segments.append(segment)

        # Calculate total duration
        total_duration = sum(s.duration for s in segments)
        total_duration += sum(t.get("duration", 0) for t in transitions)

        # Generate recommendations
        style_recs = self._generate_style_recommendations(property_info, feature_analyses)
        music_recs = self._recommend_music(property_info, style_recs)
        opening, closing = self._generate_opening_closing(property_info)

        return TourPlan(
            segments=segments,
            total_duration=total_duration,
            style_recommendations=style_recs,
            music_recommendations=music_recs,
            opening_text=opening,
            closing_text=closing,
        )

    def _determine_image_order(
        self,
        images: List[Dict[str, Any]],
        analyses: List[SpatialAnalysis],
        custom_order: Optional[List[int]] = None,
    ) -> List[Dict[str, Any]]:
        """Determine optimal order for tour images."""
        if custom_order:
            # Use user-specified order
            return [img for img in images if img["id"] in custom_order]

        # Group images by room type
        room_groups: Dict[RoomCategory, List[Tuple[Dict, SpatialAnalysis]]] = {}
        for img, analysis in zip(images, analyses):
            room_type = analysis.room_type
            if room_type not in room_groups:
                room_groups[room_type] = []
            room_groups[room_type].append((img, analysis))

        # Order by standard room sequence
        ordered = []
        for room_type in self.STANDARD_ROOM_ORDER:
            if room_type in room_groups:
                # Sort within room type by confidence
                room_images = sorted(
                    room_groups[room_type],
                    key=lambda x: x[1].confidence,
                    reverse=True
                )
                ordered.extend([img for img, _ in room_images])

        # Add any remaining images
        covered_ids = {img["id"] for img in ordered}
        for img in images:
            if img["id"] not in covered_ids:
                ordered.append(img)

        return ordered

    def _calculate_durations(
        self,
        ordered_images: List[Dict[str, Any]],
        spatial_analyses: List[SpatialAnalysis],
        feature_analyses: List[FeatureAnalysis],
        pace: TourPace,
    ) -> List[float]:
        """Calculate duration for each image segment."""
        base_duration = self.default_segment_duration

        # Adjust base by pace
        pace_multipliers = {
            TourPace.SLOW: 1.3,
            TourPace.MODERATE: 1.0,
            TourPace.FAST: 0.7,
        }
        base_duration *= pace_multipliers.get(pace, 1.0)

        durations = []
        for i, img in enumerate(ordered_images):
            # Get corresponding analysis
            analysis_idx = i if i < len(spatial_analyses) else 0
            spatial = spatial_analyses[analysis_idx]
            features = feature_analyses[analysis_idx] if i < len(feature_analyses) else None

            # Apply room type multiplier
            multiplier = self.DURATION_MULTIPLIERS.get(spatial.room_type, 1.0)
            duration = base_duration * multiplier

            # Increase for feature-rich images
            if features and len(features.features) > 3:
                duration *= 1.2

            # Increase for high-quality images
            if features and features.room_score > 0.8:
                duration *= 1.1

            durations.append(round(duration, 1))

        return durations

    def _plan_camera_movements(
        self,
        ordered_images: List[Dict[str, Any]],
        spatial_analyses: List[SpatialAnalysis],
        feature_analyses: List[FeatureAnalysis],
    ) -> List[Dict[str, Any]]:
        """Plan camera movements for each segment."""
        movements = []

        for i, img in enumerate(ordered_images):
            analysis_idx = i if i < len(spatial_analyses) else 0
            spatial = spatial_analyses[analysis_idx]
            features = feature_analyses[analysis_idx] if i < len(feature_analyses) else None

            # Get suggestion from spatial analysis
            suggestion = self._get_camera_suggestion(spatial)

            # Adjust for features
            if features and features.features:
                # Find the most important feature to focus on
                top_feature = max(features.features, key=lambda f: f.quality_score)
                suggestion["focus_point"] = top_feature.highlight_point

            # Add variation to keep tour interesting
            suggestion = self._add_movement_variation(suggestion, i, len(ordered_images))

            movements.append(suggestion)

        return movements

    def _get_camera_suggestion(self, spatial: SpatialAnalysis) -> Dict[str, Any]:
        """Get camera movement suggestion based on spatial analysis."""
        perspective = spatial.perspective_info
        pan_range = perspective.get("suggested_pan_range", {"x": 0.1, "y": 0.1})
        zoom_range = perspective.get("suggested_zoom_range", (1.0, 1.15))

        return {
            "start_zoom": zoom_range[0],
            "end_zoom": zoom_range[1],
            "pan_x": pan_range["x"] * (1 if random.random() > 0.5 else -1),
            "pan_y": pan_range["y"] * 0.5,
            "movement_type": "ken_burns",
            "easing": "ease_in_out",
        }

    def _add_movement_variation(
        self, suggestion: Dict[str, Any], index: int, total: int
    ) -> Dict[str, Any]:
        """Add variation to camera movements to keep tour dynamic."""
        # Alternate zoom direction
        if index % 2 == 1:
            suggestion["start_zoom"], suggestion["end_zoom"] = (
                suggestion["end_zoom"],
                suggestion["start_zoom"]
            )

        # Alternate pan direction
        if index % 3 == 0:
            suggestion["pan_x"] *= -1
        if index % 4 == 0:
            suggestion["pan_y"] *= -1

        # First and last images get special treatment
        if index == 0:
            suggestion["end_zoom"] = max(suggestion["end_zoom"], 1.1)
            suggestion["movement_type"] = "zoom_in"
        elif index == total - 1:
            suggestion["start_zoom"] = max(suggestion["start_zoom"], 1.1)
            suggestion["end_zoom"] = 1.0
            suggestion["movement_type"] = "zoom_out"

        return suggestion

    def _plan_transitions(
        self,
        ordered_images: List[Dict[str, Any]],
        spatial_analyses: List[SpatialAnalysis],
        style: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Plan transitions between segments."""
        transitions = []

        for i in range(len(ordered_images) - 1):
            current_idx = i if i < len(spatial_analyses) else 0
            next_idx = i + 1 if i + 1 < len(spatial_analyses) else 0

            current_room = spatial_analyses[current_idx].room_type
            next_room = spatial_analyses[next_idx].room_type

            # Determine transition type
            if style:
                transition_type = style
            elif current_room == next_room:
                transition_type = "crossfade"
            elif next_room == RoomCategory.OUTDOOR:
                transition_type = "fade_white"
            else:
                transition_type = "crossfade"

            # Determine duration
            duration = self.default_transition_duration
            if transition_type in ["fade_white", "fade_black"]:
                duration = 1.5

            transitions.append({
                "type": transition_type,
                "duration": duration,
                "easing": "ease_in_out",
            })

        return transitions

    def _generate_text_overlays(
        self,
        ordered_images: List[Dict[str, Any]],
        feature_analyses: List[FeatureAnalysis],
        property_info: Dict[str, Any],
    ) -> Dict[int, List[Dict[str, Any]]]:
        """Generate text overlays for feature callouts."""
        overlays = {}

        for i, img in enumerate(ordered_images):
            img_overlays = []

            if i < len(feature_analyses):
                features = feature_analyses[i]

                # Add room name for first image
                if i == 0:
                    img_overlays.append({
                        "text": property_info.get("title", "Property Tour"),
                        "position": "top_center",
                        "style": "title",
                        "duration": 3.0,
                    })

                # Add feature callouts
                if features.highlight_recommendations:
                    for rec in features.highlight_recommendations[:2]:
                        if "Highlight" in rec:
                            feature_text = rec.replace("Highlight ", "")
                            img_overlays.append({
                                "text": feature_text,
                                "position": "bottom_center",
                                "style": "feature",
                                "duration": 2.5,
                            })

            overlays[img["id"]] = img_overlays

        return overlays

    def _determine_emphasis(
        self, spatial: SpatialAnalysis, features: FeatureAnalysis
    ) -> EmphasisLevel:
        """Determine emphasis level for an image."""
        # High emphasis for outdoor and living rooms with good features
        if spatial.room_type in [RoomCategory.OUTDOOR, RoomCategory.LIVING_ROOM]:
            if features.room_score > 0.7:
                return EmphasisLevel.HIGH

        # High emphasis for feature-rich images
        if len(features.features) > 4 and features.room_score > 0.75:
            return EmphasisLevel.HIGH

        # Medium emphasis for most rooms
        if features.room_score > 0.5:
            return EmphasisLevel.MEDIUM

        return EmphasisLevel.LOW

    def _generate_style_recommendations(
        self, property_info: Dict[str, Any], feature_analyses: List[FeatureAnalysis]
    ) -> Dict[str, Any]:
        """Generate style recommendations based on property characteristics."""
        price = property_info.get("price", 0)
        property_type = property_info.get("property_type", "residential")

        # Determine style based on price point
        if price > 1000000:
            base_style = "luxury"
            pace = "slow"
            transitions = "elegant"
        elif price > 500000:
            base_style = "modern"
            pace = "moderate"
            transitions = "smooth"
        else:
            base_style = "clean"
            pace = "moderate"
            transitions = "simple"

        # Check for specific features that affect style
        all_features = []
        for analysis in feature_analyses:
            all_features.extend([f.name for f in analysis.features])

        if "pool" in all_features:
            base_style = "luxury" if base_style != "luxury" else base_style

        return {
            "base_style": base_style,
            "pace": pace,
            "transitions": transitions,
            "color_scheme": "warm" if "fireplace" in all_features else "neutral",
            "text_style": "elegant" if base_style == "luxury" else "modern",
        }

    def _recommend_music(
        self, property_info: Dict[str, Any], style_recs: Dict[str, Any]
    ) -> List[str]:
        """Recommend music genres based on property and style."""
        base_style = style_recs.get("base_style", "modern")

        music_map = {
            "luxury": ["cinematic", "classical", "jazz"],
            "modern": ["electronic", "ambient", "acoustic"],
            "clean": ["acoustic", "corporate", "ambient"],
            "family": ["acoustic", "upbeat", "ambient"],
        }

        return music_map.get(base_style, ["ambient", "acoustic"])

    def _generate_opening_closing(
        self, property_info: Dict[str, Any]
    ) -> Tuple[str, str]:
        """Generate opening and closing text for the tour."""
        address = property_info.get("address", "")
        city = property_info.get("city", "")
        price = property_info.get("price", 0)
        bedrooms = property_info.get("bedrooms", 0)
        bathrooms = property_info.get("bathrooms", 0)

        # Opening
        if price > 0:
            price_str = f"${price:,.0f}"
            opening = f"{address}\n{city}\n{price_str}"
        else:
            opening = f"{address}\n{city}"

        # Closing
        specs = []
        if bedrooms:
            specs.append(f"{bedrooms} Beds")
        if bathrooms:
            specs.append(f"{bathrooms} Baths")

        closing = " | ".join(specs) if specs else "Contact for details"

        return opening, closing

    def adjust_plan_for_duration(
        self, plan: TourPlan, target_duration: float
    ) -> TourPlan:
        """Adjust tour plan to meet a target duration."""
        current_duration = plan.total_duration
        ratio = target_duration / current_duration

        # Adjust segment durations
        for segment in plan.segments:
            segment.duration = round(segment.duration * ratio, 1)
            # Ensure minimum duration
            segment.duration = max(segment.duration, 2.0)

        # Recalculate total
        plan.total_duration = sum(s.duration for s in plan.segments)

        return plan

    def get_segment_for_feature(
        self, plan: TourPlan, feature_name: str
    ) -> Optional[TourSegmentPlan]:
        """Find the segment that best showcases a specific feature."""
        for segment in plan.segments:
            for overlay in segment.text_overlays:
                if feature_name.lower() in overlay.get("text", "").lower():
                    return segment
        return None
