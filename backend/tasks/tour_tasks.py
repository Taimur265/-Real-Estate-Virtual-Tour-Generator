"""
Celery tasks for tour generation.
"""

import asyncio
from typing import List, Dict, Any
from celery import shared_task
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from backend.config import get_settings
from backend.services.tour_service import TourService
from backend.schemas.tour import TourGenerateRequest

settings = get_settings()


def get_async_session():
    """Create async session for task."""
    engine = create_async_engine(settings.database_url)
    return async_sessionmaker(engine, expire_on_commit=False)


@shared_task(bind=True, name="backend.tasks.tour_tasks.generate_tour_task")
def generate_tour_task(self, request_data: Dict[str, Any], creator_id: int):
    """
    Background task for generating a single tour.

    Args:
        request_data: Tour generation request data
        creator_id: ID of the user creating the tour
    """
    async def _generate():
        session_maker = get_async_session()
        async with session_maker() as db:
            service = TourService()
            request = TourGenerateRequest(**request_data)

            # Update task state
            self.update_state(state="PROCESSING", meta={"status": "Generating tour..."})

            tour = await service.generate_tour(db, request, creator_id)

            return {
                "tour_id": tour.id,
                "status": tour.status.value,
                "video_path": tour.video_path,
            }

    return asyncio.run(_generate())


@shared_task(bind=True, name="backend.tasks.tour_tasks.batch_generate_tours_task")
def batch_generate_tours_task(
    self,
    requests: List[Dict[str, Any]],
    creator_id: int,
):
    """
    Background task for generating multiple tours in batch.

    Args:
        requests: List of tour generation request data
        creator_id: ID of the user creating the tours
    """
    async def _batch_generate():
        session_maker = get_async_session()
        results = []

        for i, request_data in enumerate(requests):
            self.update_state(
                state="PROCESSING",
                meta={
                    "current": i + 1,
                    "total": len(requests),
                    "status": f"Generating tour {i + 1} of {len(requests)}",
                },
            )

            async with session_maker() as db:
                try:
                    service = TourService()
                    request = TourGenerateRequest(**request_data)
                    tour = await service.generate_tour(db, request, creator_id)

                    results.append({
                        "property_id": request.property_id,
                        "tour_id": tour.id,
                        "status": "success",
                    })
                except Exception as e:
                    results.append({
                        "property_id": request_data.get("property_id"),
                        "status": "failed",
                        "error": str(e),
                    })

        return {
            "total": len(requests),
            "successful": sum(1 for r in results if r["status"] == "success"),
            "failed": sum(1 for r in results if r["status"] == "failed"),
            "results": results,
        }

    return asyncio.run(_batch_generate())


@shared_task(name="backend.tasks.tour_tasks.cleanup_temp_files")
def cleanup_temp_files():
    """
    Periodic task to clean up temporary files.
    """
    import os
    import time
    from datetime import datetime, timedelta

    temp_dir = settings.temp_dir
    max_age = timedelta(hours=24)

    if not os.path.exists(temp_dir):
        return {"deleted": 0}

    deleted = 0
    now = time.time()

    for filename in os.listdir(temp_dir):
        filepath = os.path.join(temp_dir, filename)
        if os.path.isfile(filepath):
            file_age = now - os.path.getmtime(filepath)
            if file_age > max_age.total_seconds():
                os.remove(filepath)
                deleted += 1

    return {"deleted": deleted}
