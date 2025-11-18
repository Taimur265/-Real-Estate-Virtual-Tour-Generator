"""
Spatial Intelligence Engine

Analyzes property images and floor plans to develop three-dimensional
understanding of properties, including room identification, spatial
relationships, traffic flow, and sight lines.
"""

import cv2
import numpy as np
from PIL import Image
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class RoomCategory(str, Enum):
    """Categories of rooms detected in images."""
    LIVING_ROOM = "living_room"
    KITCHEN = "kitchen"
    DINING_ROOM = "dining_room"
    BEDROOM = "bedroom"
    BATHROOM = "bathroom"
    OFFICE = "office"
    GARAGE = "garage"
    OUTDOOR = "outdoor"
    HALLWAY = "hallway"
    ENTRY = "entry"
    OTHER = "other"


@dataclass
class SpatialAnalysis:
    """Results of spatial analysis on an image."""
    room_type: RoomCategory
    confidence: float
    dimensions_estimate: Dict[str, float]  # width, height, depth estimates
    focal_points: List[Tuple[int, int]]  # Key points of interest
    sight_lines: List[Dict[str, Any]]  # Viewing angles and directions
    lighting_analysis: Dict[str, Any]
    perspective_info: Dict[str, Any]
    color_palette: List[Tuple[int, int, int]]


@dataclass
class FloorPlanAnalysis:
    """Results of floor plan analysis."""
    rooms: List[Dict[str, Any]]
    connections: List[Dict[str, Any]]
    traffic_flow: List[List[Tuple[int, int]]]
    entry_points: List[Tuple[int, int]]
    optimal_tour_path: List[str]


class SpatialIntelligenceEngine:
    """
    Engine for analyzing spatial properties of real estate images and floor plans.
    """

    def __init__(self):
        """Initialize the spatial intelligence engine."""
        self.room_classifiers = self._load_room_classifiers()

    def _load_room_classifiers(self) -> Dict:
        """Load pre-trained models for room classification."""
        # In production, this would load actual ML models
        return {
            "room_type": None,
            "feature_detector": None,
        }

    async def analyze_image(self, image_path: str) -> SpatialAnalysis:
        """
        Analyze a property image for spatial characteristics.

        Args:
            image_path: Path to the image file

        Returns:
            SpatialAnalysis object with analysis results
        """
        # Load image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not load image: {image_path}")

        # Convert to RGB for some analyses
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        # Perform various analyses
        room_type, confidence = self._classify_room(image_rgb)
        dimensions = self._estimate_dimensions(image)
        focal_points = self._find_focal_points(image)
        sight_lines = self._analyze_sight_lines(image)
        lighting = self._analyze_lighting(image_rgb)
        perspective = self._analyze_perspective(image)
        colors = self._extract_color_palette(image_rgb)

        return SpatialAnalysis(
            room_type=room_type,
            confidence=confidence,
            dimensions_estimate=dimensions,
            focal_points=focal_points,
            sight_lines=sight_lines,
            lighting_analysis=lighting,
            perspective_info=perspective,
            color_palette=colors,
        )

    def _classify_room(self, image: np.ndarray) -> Tuple[RoomCategory, float]:
        """
        Classify the type of room shown in the image.

        Uses color analysis, edge detection, and feature matching to determine room type.
        """
        # Analyze image characteristics
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)

        # Calculate various metrics
        avg_brightness = np.mean(hsv[:, :, 2])
        edge_density = self._calculate_edge_density(image)
        blue_ratio = np.mean(image[:, :, 2]) / (np.mean(image) + 1)
        green_ratio = np.mean(image[:, :, 1]) / (np.mean(image) + 1)

        # Simple heuristic-based classification (would use ML in production)
        scores = {
            RoomCategory.KITCHEN: 0.0,
            RoomCategory.BATHROOM: 0.0,
            RoomCategory.BEDROOM: 0.0,
            RoomCategory.LIVING_ROOM: 0.0,
            RoomCategory.OUTDOOR: 0.0,
            RoomCategory.OTHER: 0.0,
        }

        # Kitchen indicators: high edge density (appliances), specific colors
        if edge_density > 0.15:
            scores[RoomCategory.KITCHEN] += 0.3

        # Bathroom indicators: high brightness, blue/white colors
        if avg_brightness > 150 and blue_ratio > 1.0:
            scores[RoomCategory.BATHROOM] += 0.3

        # Bedroom indicators: warm colors, medium brightness
        if avg_brightness < 140 and edge_density < 0.12:
            scores[RoomCategory.BEDROOM] += 0.3

        # Living room indicators: balanced metrics
        if 100 < avg_brightness < 160 and 0.08 < edge_density < 0.15:
            scores[RoomCategory.LIVING_ROOM] += 0.3

        # Outdoor indicators: high green ratio, high brightness
        if green_ratio > 1.1 and avg_brightness > 140:
            scores[RoomCategory.OUTDOOR] += 0.4

        # Get the highest scoring room type
        best_room = max(scores, key=scores.get)
        confidence = min(scores[best_room] + 0.5, 1.0)  # Baseline confidence

        return best_room, confidence

    def _calculate_edge_density(self, image: np.ndarray) -> float:
        """Calculate the density of edges in the image."""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        return np.sum(edges > 0) / edges.size

    def _estimate_dimensions(self, image: np.ndarray) -> Dict[str, float]:
        """
        Estimate room dimensions from perspective cues.

        Returns relative dimension estimates based on vanishing point analysis.
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Detect lines using Hough transform
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        lines = cv2.HoughLines(edges, 1, np.pi / 180, 100)

        # Analyze vanishing points for depth estimation
        vanishing_points = self._find_vanishing_points(lines)

        # Calculate relative dimensions based on perspective
        height, width = image.shape[:2]

        return {
            "estimated_width": 1.0,  # Relative scale
            "estimated_depth": self._estimate_depth_from_vanishing(vanishing_points, height),
            "estimated_height": 1.0,
            "aspect_ratio": width / height,
            "vanishing_points": vanishing_points,
        }

    def _find_vanishing_points(self, lines) -> List[Tuple[float, float]]:
        """Find vanishing points from detected lines."""
        if lines is None:
            return []

        vanishing_points = []

        # Group lines by angle
        horizontal_lines = []
        vertical_lines = []

        for line in lines:
            rho, theta = line[0]
            angle = np.degrees(theta)

            if 80 < angle < 100:  # Roughly vertical
                vertical_lines.append((rho, theta))
            elif angle < 10 or angle > 170:  # Roughly horizontal
                horizontal_lines.append((rho, theta))

        # Find intersection points (simplified)
        if len(horizontal_lines) >= 2 and len(vertical_lines) >= 2:
            # Simplified vanishing point estimation
            vanishing_points.append((0.5, 0.4))  # Placeholder

        return vanishing_points

    def _estimate_depth_from_vanishing(
        self, vanishing_points: List, image_height: int
    ) -> float:
        """Estimate depth from vanishing point position."""
        if not vanishing_points:
            return 1.0

        # Simple heuristic: lower vanishing point = shallower room
        vp_y = vanishing_points[0][1] if vanishing_points else 0.5
        return 1.0 + (0.5 - vp_y)

    def _find_focal_points(self, image: np.ndarray) -> List[Tuple[int, int]]:
        """
        Find key focal points in the image that should be highlighted.

        Uses corner detection and saliency analysis.
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Harris corner detection
        corners = cv2.cornerHarris(gray, 2, 3, 0.04)
        corners = cv2.dilate(corners, None)

        # Get top focal points
        threshold = 0.01 * corners.max()
        focal_points = np.where(corners > threshold)

        # Convert to list of points and cluster
        points = list(zip(focal_points[1], focal_points[0]))

        # Return top clustered points (simplified)
        if len(points) > 20:
            # Sample evenly distributed points
            step = len(points) // 20
            points = points[::step]

        return points[:10]

    def _analyze_sight_lines(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Analyze natural viewing directions and sight lines in the image.

        Determines optimal camera movement paths.
        """
        height, width = image.shape[:2]

        # Find dominant lines that guide the eye
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        lines = cv2.HoughLinesP(edges, 1, np.pi / 180, 50, minLineLength=50, maxLineGap=10)

        sight_lines = []

        if lines is not None:
            for line in lines[:5]:  # Top 5 dominant lines
                x1, y1, x2, y2 = line[0]
                angle = np.degrees(np.arctan2(y2 - y1, x2 - x1))

                sight_lines.append({
                    "start": (x1, y1),
                    "end": (x2, y2),
                    "angle": angle,
                    "length": np.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2),
                })

        # Add center-based sight line as default
        sight_lines.append({
            "start": (0, height // 2),
            "end": (width, height // 2),
            "angle": 0,
            "length": width,
            "primary": True,
        })

        return sight_lines

    def _analyze_lighting(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Analyze lighting conditions in the image.

        Returns information about light sources, shadows, and overall brightness.
        """
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        brightness = hsv[:, :, 2]

        # Find bright regions (potential light sources)
        bright_mask = brightness > 200
        bright_regions = np.sum(bright_mask) / brightness.size

        # Calculate lighting distribution
        height, width = image.shape[:2]
        top_brightness = np.mean(brightness[:height // 2, :])
        bottom_brightness = np.mean(brightness[height // 2:, :])
        left_brightness = np.mean(brightness[:, :width // 2])
        right_brightness = np.mean(brightness[:, width // 2:])

        return {
            "average_brightness": float(np.mean(brightness)),
            "brightness_std": float(np.std(brightness)),
            "bright_region_ratio": float(bright_regions),
            "lighting_direction": self._determine_light_direction(
                top_brightness, bottom_brightness, left_brightness, right_brightness
            ),
            "contrast": float(np.max(brightness) - np.min(brightness)),
            "is_well_lit": float(np.mean(brightness)) > 100,
        }

    def _determine_light_direction(
        self, top: float, bottom: float, left: float, right: float
    ) -> str:
        """Determine the primary direction of lighting."""
        max_brightness = max(top, bottom, left, right)

        if max_brightness == top:
            return "top"
        elif max_brightness == right:
            return "right"
        elif max_brightness == left:
            return "left"
        else:
            return "bottom"

    def _analyze_perspective(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Analyze perspective and camera angle of the image.
        """
        height, width = image.shape[:2]
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Detect lines for perspective analysis
        edges = cv2.Canny(gray, 50, 150)
        lines = cv2.HoughLines(edges, 1, np.pi / 180, 100)

        # Analyze line orientations
        angles = []
        if lines is not None:
            for line in lines:
                _, theta = line[0]
                angles.append(np.degrees(theta))

        # Determine perspective type
        if len(angles) > 0:
            angle_std = np.std(angles)
            if angle_std < 10:
                perspective_type = "frontal"
            elif angle_std < 30:
                perspective_type = "angular"
            else:
                perspective_type = "complex"
        else:
            perspective_type = "unknown"

        return {
            "perspective_type": perspective_type,
            "image_center": (width // 2, height // 2),
            "suggested_pan_range": self._calculate_pan_range(width, height),
            "suggested_zoom_range": (1.0, 1.15),
        }

    def _calculate_pan_range(self, width: int, height: int) -> Dict[str, float]:
        """Calculate suggested pan range based on image dimensions."""
        aspect = width / height

        if aspect > 1.5:  # Wide image
            return {"x": 0.15, "y": 0.05}
        elif aspect < 0.8:  # Tall image
            return {"x": 0.05, "y": 0.15}
        else:
            return {"x": 0.1, "y": 0.1}

    def _extract_color_palette(self, image: np.ndarray, n_colors: int = 5) -> List[Tuple[int, int, int]]:
        """
        Extract dominant colors from the image.

        Uses k-means clustering on pixel colors.
        """
        # Resize for faster processing
        small = cv2.resize(image, (100, 100))
        pixels = small.reshape(-1, 3).astype(np.float32)

        # K-means clustering
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
        _, labels, centers = cv2.kmeans(
            pixels, n_colors, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS
        )

        # Sort by frequency
        unique, counts = np.unique(labels, return_counts=True)
        sorted_indices = np.argsort(-counts)

        colors = []
        for idx in sorted_indices:
            color = centers[idx].astype(int)
            colors.append(tuple(color))

        return colors

    async def analyze_floor_plan(self, floor_plan_path: str) -> FloorPlanAnalysis:
        """
        Analyze a floor plan to extract room layout and traffic flow.

        Args:
            floor_plan_path: Path to the floor plan image

        Returns:
            FloorPlanAnalysis with room layout and tour path suggestions
        """
        image = cv2.imread(floor_plan_path)
        if image is None:
            raise ValueError(f"Could not load floor plan: {floor_plan_path}")

        # Convert to grayscale for processing
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Detect rooms (contours representing enclosed spaces)
        rooms = self._detect_rooms_in_floor_plan(gray)

        # Find connections between rooms
        connections = self._find_room_connections(rooms)

        # Calculate optimal traffic flow
        traffic_flow = self._calculate_traffic_flow(rooms, connections)

        # Find entry points
        entry_points = self._find_entry_points(gray, rooms)

        # Generate optimal tour path
        optimal_path = self._generate_optimal_tour_path(rooms, connections, entry_points)

        return FloorPlanAnalysis(
            rooms=rooms,
            connections=connections,
            traffic_flow=traffic_flow,
            entry_points=entry_points,
            optimal_tour_path=optimal_path,
        )

    def _detect_rooms_in_floor_plan(self, gray: np.ndarray) -> List[Dict[str, Any]]:
        """Detect individual rooms in a floor plan."""
        # Apply threshold to get binary image
        _, binary = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)

        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        rooms = []
        for i, contour in enumerate(contours):
            area = cv2.contourArea(contour)
            if area > 1000:  # Filter small contours
                x, y, w, h = cv2.boundingRect(contour)
                center = (x + w // 2, y + h // 2)

                rooms.append({
                    "id": f"room_{i}",
                    "bounds": (x, y, w, h),
                    "center": center,
                    "area": area,
                    "contour": contour.tolist(),
                })

        return rooms

    def _find_room_connections(self, rooms: List[Dict]) -> List[Dict[str, Any]]:
        """Find connections (doorways) between rooms."""
        connections = []

        for i, room1 in enumerate(rooms):
            for j, room2 in enumerate(rooms[i + 1:], i + 1):
                # Check if rooms are adjacent
                distance = np.sqrt(
                    (room1["center"][0] - room2["center"][0]) ** 2 +
                    (room1["center"][1] - room2["center"][1]) ** 2
                )

                # Simplified adjacency check
                avg_size = (np.sqrt(room1["area"]) + np.sqrt(room2["area"])) / 2
                if distance < avg_size * 1.5:
                    connections.append({
                        "from": room1["id"],
                        "to": room2["id"],
                        "distance": distance,
                    })

        return connections

    def _calculate_traffic_flow(
        self, rooms: List[Dict], connections: List[Dict]
    ) -> List[List[Tuple[int, int]]]:
        """Calculate natural traffic flow patterns through the space."""
        flows = []

        # Generate paths between connected rooms
        for conn in connections:
            from_room = next((r for r in rooms if r["id"] == conn["from"]), None)
            to_room = next((r for r in rooms if r["id"] == conn["to"]), None)

            if from_room and to_room:
                path = [from_room["center"], to_room["center"]]
                flows.append(path)

        return flows

    def _find_entry_points(
        self, gray: np.ndarray, rooms: List[Dict]
    ) -> List[Tuple[int, int]]:
        """Find likely entry points to the property."""
        if not rooms:
            height, width = gray.shape
            return [(width // 2, height - 50)]

        # Assume entry is at the bottom or leftmost room
        sorted_rooms = sorted(rooms, key=lambda r: r["center"][1], reverse=True)
        return [sorted_rooms[0]["center"]]

    def _generate_optimal_tour_path(
        self,
        rooms: List[Dict],
        connections: List[Dict],
        entry_points: List[Tuple[int, int]],
    ) -> List[str]:
        """Generate the optimal path for a virtual tour."""
        if not rooms:
            return []

        # Simple greedy path generation
        visited = set()
        path = []

        # Start from entry point (nearest room)
        if entry_points and rooms:
            start_room = min(
                rooms,
                key=lambda r: np.sqrt(
                    (r["center"][0] - entry_points[0][0]) ** 2 +
                    (r["center"][1] - entry_points[0][1]) ** 2
                ),
            )
            path.append(start_room["id"])
            visited.add(start_room["id"])

        # Visit connected rooms
        while len(path) < len(rooms):
            current = path[-1] if path else None
            next_room = None

            # Find unvisited connected room
            for conn in connections:
                if conn["from"] == current and conn["to"] not in visited:
                    next_room = conn["to"]
                    break
                elif conn["to"] == current and conn["from"] not in visited:
                    next_room = conn["from"]
                    break

            if next_room:
                path.append(next_room)
                visited.add(next_room)
            else:
                # Find nearest unvisited room
                unvisited = [r for r in rooms if r["id"] not in visited]
                if unvisited:
                    path.append(unvisited[0]["id"])
                    visited.add(unvisited[0]["id"])
                else:
                    break

        return path

    def get_camera_movement_suggestion(
        self, analysis: SpatialAnalysis
    ) -> Dict[str, Any]:
        """
        Get suggested camera movement parameters based on spatial analysis.

        Returns:
            Dictionary with pan, zoom, and timing suggestions
        """
        pan_range = analysis.perspective_info.get("suggested_pan_range", {"x": 0.1, "y": 0.1})
        zoom_range = analysis.perspective_info.get("suggested_zoom_range", (1.0, 1.15))

        # Adjust based on room type
        if analysis.room_type == RoomCategory.OUTDOOR:
            zoom_range = (1.0, 1.2)  # More zoom for outdoor scenes
            pan_range = {"x": 0.15, "y": 0.1}

        elif analysis.room_type == RoomCategory.BATHROOM:
            zoom_range = (1.0, 1.08)  # Less zoom for small spaces
            pan_range = {"x": 0.05, "y": 0.05}

        # Determine pan direction based on sight lines
        primary_sight_line = next(
            (sl for sl in analysis.sight_lines if sl.get("primary")),
            analysis.sight_lines[0] if analysis.sight_lines else None,
        )

        pan_direction = "center_out"
        if primary_sight_line:
            angle = primary_sight_line.get("angle", 0)
            if -45 < angle < 45:
                pan_direction = "left_to_right"
            elif angle > 135 or angle < -135:
                pan_direction = "right_to_left"

        return {
            "start_zoom": zoom_range[0],
            "end_zoom": zoom_range[1],
            "pan_x_range": pan_range["x"],
            "pan_y_range": pan_range["y"],
            "pan_direction": pan_direction,
            "focal_points": analysis.focal_points[:3],  # Top 3 focal points
            "suggested_duration": 5.0 if analysis.room_type != RoomCategory.OUTDOOR else 6.0,
        }
