"""The publish stage writes only what can have changed (services/news_migration.migrate_news)."""
from __future__ import annotations

import json

import mongomock

from backend.repositories.news_repo import NewsRepository
from backend.services.news_migration import migrate_news


def _story(vid: str, headline: str) -> dict:
    return {"headline": headline, "summary_text": "s", "video_link": f"https://www.youtube.com/watch?v={vid}",
            "upload_date": "20261201", "language": "hi"}


def _write(path, items):
    path.write_text(json.dumps({"items": items}, ensure_ascii=False), encoding="utf-8")


def test_a_story_already_stored_as_legacy_is_not_written_again(tmp_path):
    repo = NewsRepository.__new__(NewsRepository)
    repo.collection = mongomock.MongoClient().db["news"]
    current, legacy = tmp_path / "current.json", tmp_path / "legacy.json"

    # First publish: one active story, one already in the archive.
    _write(current, [_story("aaaaaaaaaaa", "नई")])
    _write(legacy, [_story("bbbbbbbbbbb", "पुरानी")])
    first = migrate_news(repo, current, legacy, skip_frozen=True)
    assert (first.inserted, first.unchanged) == (2, 0)

    # The active one moves to the archive and a new one arrives; one more was never published.
    _write(current, [_story("ccccccccccc", "सबसे नई")])
    _write(legacy, [_story("bbbbbbbbbbb", "पुरानी"), _story("aaaaaaaaaaa", "नई"), _story("ddddddddddd", "छूटी")])
    second = migrate_news(repo, current, legacy, skip_frozen=True)

    # b is archived and stored as such: left alone. a is stored as current: written once,
    # as legacy. c and d are new.
    assert (second.inserted, second.updated, second.unchanged) == (2, 1, 1)
    assert repo.collection.find_one({"source_url": {"$regex": "aaaaaaaaaaa"}})["legacy_source"] == "legacy"
    assert repo.collection.count_documents({}) == 4

    third = migrate_news(repo, current, legacy, skip_frozen=True)
    assert (third.inserted, third.updated, third.unchanged) == (0, 1, 3)


def test_without_skip_frozen_everything_is_written_as_before(tmp_path):
    repo = NewsRepository.__new__(NewsRepository)
    repo.collection = mongomock.MongoClient().db["news"]
    current, legacy = tmp_path / "current.json", tmp_path / "legacy.json"
    _write(current, [])
    _write(legacy, [_story("bbbbbbbbbbb", "पुरानी")])
    migrate_news(repo, current, legacy)
    again = migrate_news(repo, current, legacy)
    assert (again.inserted, again.updated, again.unchanged) == (0, 1, 0)
