"""Tests for the orchestrator helpers that touch the filesystem."""

from __future__ import annotations

import pytest

from src import github_client
from src.main import _parse_group_specs, _write_star_badges, main


class TestParseGroupSpecs:
    def test_splits_and_trims_names(self):
        assert _parse_group_specs(["focus=tidsro, ignite,"]) == [("focus", ["tidsro", "ignite"])]

    @pytest.mark.parametrize("entry", ["focus", "focus=", "focus=,", "focus= , ", "nope=tidsro"])
    def test_bad_entry_exits_with_the_entry_named(self, entry, capsys):
        with pytest.raises(SystemExit) as stop:
            _parse_group_specs([entry])
        assert stop.value.code == 2
        assert f"bad --group '{entry}'" in capsys.readouterr().err


class TestUnknownGroupName:
    def test_warns_and_still_renders_the_rest(self, monkeypatch, capsys):
        repo = {
            "id": 1,
            "name": "tidsro",
            "full_name": "malinfossum/tidsro",
            "html_url": "https://github.com/malinfossum/tidsro",
            "description": "Tray timer.",
        }
        monkeypatch.setenv("PROFILE_README_TOKEN", "test")
        monkeypatch.setattr(github_client, "fetch_user_repos", lambda *_: [])
        monkeypatch.setattr(github_client, "fetch_repo", lambda *_: repo)
        monkeypatch.setattr(github_client, "fetch_merged_upstream_prs", lambda *_: [])

        code = main(
            ["--repo", "malinfossum/malinfossum", "--dry-run"]
            + ["--feature-repo", "malinfossum/tidsro"]
            + ["--group", "play=gone", "--group", "focus=tidsro"]
        )

        out, err = capsys.readouterr()
        assert code == 0
        assert err == "warning: --group play: no featured repo named 'gone'; skipped.\n"
        assert out.count("<tr>") == 1


class TestWriteStarBadges:
    def test_one_file_per_distinct_count(self, tmp_path):
        assert _write_star_badges(tmp_path, {1, 2, 60883}) is True
        names = sorted(p.name for p in tmp_path.iterdir())
        assert names == ["stars-1.svg", "stars-2.svg", "stars-60.9k.svg"]

    def test_rerun_with_same_counts_writes_nothing(self, tmp_path):
        _write_star_badges(tmp_path, {1, 2})
        assert _write_star_badges(tmp_path, {1, 2}) is False

    def test_stale_badge_is_pruned(self, tmp_path):
        _write_star_badges(tmp_path, {1, 2})
        assert _write_star_badges(tmp_path, {2}) is True
        assert sorted(p.name for p in tmp_path.iterdir()) == ["stars-2.svg"]

    def test_pruning_leaves_other_assets_alone(self, tmp_path):
        (tmp_path / "chip-gold.svg").write_text("<svg/>", encoding="utf-8")
        (tmp_path / "oss-merged.svg").write_text("<svg/>", encoding="utf-8")
        _write_star_badges(tmp_path, set())
        assert sorted(p.name for p in tmp_path.iterdir()) == ["chip-gold.svg", "oss-merged.svg"]
