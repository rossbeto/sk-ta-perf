"""Locust: browse the notes, read one, sometimes create one (a read-heavy mix)."""

from __future__ import annotations

import uuid

from locust import HttpUser, between, task


class NotesUser(HttpUser):
    wait_time = between(0.5, 2)

    @task(8)
    def list_notes(self) -> None:
        self.client.get("/api/v1/notes", name="GET /api/v1/notes")

    @task(3)
    def read_page(self) -> None:
        self.client.get("/", name="GET /")

    @task(1)
    def create_note(self) -> None:
        self.client.post("/api/v1/notes", json={"title": f"perf-{uuid.uuid4().hex[:8]}"}, name="POST /api/v1/notes")
