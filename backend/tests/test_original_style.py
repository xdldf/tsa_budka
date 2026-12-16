import asyncio
from types import SimpleNamespace
from uuid import uuid4

from app.models import JobState, PhotoFormat
from app.services.jobs import JobManager
from app.services.storage import StorageService
from app.services.styles import STYLES


def test_original_style_order_and_bypasses_generation(tmp_path):
    assert [style.id for style in STYLES[:2]] == ["original", "retro"]

    class NoGeneration:
        async def generate(self, *args, **kwargs):
            raise AssertionError("Original photos must bypass the image provider")

    async def run():
        storage = StorageService(tmp_path / "images")
        image_id = uuid4()
        source = storage.root / f"{image_id}.jpg"
        source.write_bytes(b"original camera bytes")
        settings = SimpleNamespace(job_max_attempts=1, saved_dir=tmp_path / "saved")
        manager = JobManager(storage, NoGeneration(), settings)
        job = manager.start_generation([image_id], "original", PhotoFormat.PORTRAIT)
        await manager.tasks[job.id]
        assert job.state == JobState.COMPLETED
        assert storage.path_for(job.result_image_id).read_bytes() == source.read_bytes()

    asyncio.run(run())
