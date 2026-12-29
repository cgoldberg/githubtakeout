# Copyright (c) 2015-2026 Corey Goldberg
# SPDX-License-Identifier: MIT


"""Tests for githubtakeout."""

import os
import re
import tarfile
import zipfile
from pathlib import Path

import pytest
from dotenv import load_dotenv

import githubtakeout

USER = "cgoldberg"


@pytest.fixture(autouse=True, scope="session")
def require_token():
    load_dotenv()
    required = "GITHUB_TOKEN"
    if not os.getenv(required):
        pytest.skip(
            reason=f"{required} environment variable or .env file is "
            "required to avoid rate limiting"
        )


def _assert_archive_contains(archive_path, expected_path):
    if archive_path.name.endswith(".zip"):
        with zipfile.ZipFile(archive_path) as archive:
            assert any(expected_path in name for name in archive.namelist())
    elif archive_path.name.endswith(".tar.gz"):
        with tarfile.open(archive_path, "r:gz") as archive:
            assert any(expected_path in name for name in archive.getnames())


def test_run_list_1_match(tmp_path, caplog):
    caplog.set_level("INFO")
    repo = "githubtakeout"
    githubtakeout.run(
        username=USER,
        base_dir=tmp_path,
        pattern=repo,
        skip_pattern=None,
        archive_format="none",
        include_gists=False,
        include_history=False,
        bare=False,
        skip_forks=False,
        keep=False,
        list_only=True,
        prompt_for_token=False,
    )
    assert "creating archives" not in caplog.text
    assert f"found 1 repos for user '{USER}'" in caplog.text
    assert not re.search(r"found \d* gists", caplog.text)
    assert f"{USER}/{repo}" in caplog.text
    assert not Path(tmp_path / "backups" / repo).exists()


def test_run_list_0_match(tmp_path, caplog):
    caplog.set_level("INFO")
    repo = "this_repo_does_not_exist"
    githubtakeout.run(
        username=USER,
        base_dir=tmp_path,
        pattern=repo,
        skip_pattern=None,
        archive_format="none",
        include_gists=False,
        include_history=False,
        bare=False,
        skip_forks=False,
        keep=False,
        list_only=True,
        prompt_for_token=False,
    )
    assert "creating archives" not in caplog.text
    assert "found 0 repos" in caplog.text
    assert not re.search(r"found \d* gists", caplog.text)
    assert not Path(tmp_path / "backups" / repo).exists()


def test_run_list_0_match_with_gists(tmp_path, caplog):
    caplog.set_level("INFO")
    repo = "this_repo_does_not_exist"
    githubtakeout.run(
        username=USER,
        base_dir=tmp_path,
        pattern=repo,
        skip_pattern=None,
        archive_format="none",
        include_gists=True,
        include_history=False,
        bare=False,
        skip_forks=False,
        keep=False,
        list_only=True,
        prompt_for_token=False,
    )
    assert "creating archives" not in caplog.text
    assert "found 0 repos" in caplog.text
    assert re.search(r"found \d* gists", caplog.text)
    assert not Path(tmp_path / "backups" / repo).exists()


def test_run_list_skip_all(tmp_path, caplog):
    caplog.set_level("INFO")
    githubtakeout.run(
        username=USER,
        base_dir=tmp_path,
        pattern=".*",
        skip_pattern=".*",
        archive_format="none",
        include_gists=False,
        include_history=False,
        bare=False,
        skip_forks=False,
        keep=False,
        list_only=True,
        prompt_for_token=False,
    )
    assert "creating archives" not in caplog.text
    assert "found 0 repos" in caplog.text


@pytest.mark.parametrize("archive_format", ["zip", "tar"])
def test_run_archive_1_match(archive_format, tmp_path, caplog):
    caplog.set_level("INFO")
    backup_dir = "backups"
    repo = "githubtakeout"
    githubtakeout.run(
        username=USER,
        base_dir=tmp_path,
        pattern=repo,
        skip_pattern=None,
        archive_format=archive_format,
        include_gists=False,
        include_history=False,
        bare=False,
        skip_forks=False,
        keep=False,
        list_only=False,
        prompt_for_token=False,
    )
    assert re.search(f"creating archives in: .*{backup_dir}", caplog.text)
    assert f"found 1 repos for user '{USER}'" in caplog.text
    assert "gists" not in caplog.text
    assert re.search(f"cloning repo: {USER}/{repo}.git to: .*{backup_dir}", caplog.text)
    assert "creating archive:" in caplog.text
    assert "archive size:" in caplog.text
    assert "deleting repo" in caplog.text
    assert f"successfully backed up '{repo}' repo" in caplog.text
    assert not Path(tmp_path / backup_dir / repo).exists()
    extension = "tar.gz" if archive_format == "tar" else archive_format
    archive_file = Path(tmp_path / backup_dir / f"{repo}.{extension}")
    assert archive_file.exists()
    _assert_archive_contains(archive_file, "README.md")


def test_run_no_archive_1_match_with_history(tmp_path, caplog):
    caplog.set_level("INFO")
    backup_dir = "backups"
    repo = "githubtakeout"
    githubtakeout.run(
        username=USER,
        base_dir=tmp_path,
        pattern=repo,
        skip_pattern=None,
        archive_format="none",
        include_gists=False,
        include_history=True,
        bare=False,
        skip_forks=False,
        keep=False,
        list_only=False,
        prompt_for_token=False,
    )
    assert re.search(f"creating archives in: .*{backup_dir}", caplog.text)
    assert f"found 1 repos for user '{USER}'" in caplog.text
    assert "gists" not in caplog.text
    assert re.search(f"cloning repo: {USER}/{repo}.git to: .*{backup_dir}", caplog.text)
    assert "creating archive:" not in caplog.text
    assert "archive size:" not in caplog.text
    assert "deleting repo" not in caplog.text
    assert f"successfully backed up '{repo}' repo" in caplog.text
    assert Path(tmp_path / backup_dir / repo).exists()
    assert Path(tmp_path / backup_dir / repo / ".git").exists()
    for extension in ("tar.gz", "zip"):
        assert not Path(tmp_path / backup_dir / f"{repo}.{extension}").exists()


def test_run_no_archive_1_match_without_history(tmp_path, caplog):
    caplog.set_level("INFO")
    backup_dir = "backups"
    repo = "githubtakeout"
    githubtakeout.run(
        username=USER,
        base_dir=tmp_path,
        pattern=repo,
        skip_pattern=None,
        archive_format="none",
        include_gists=False,
        include_history=False,
        bare=False,
        skip_forks=False,
        keep=False,  # this doesn't matter when archive_format is "none"
        list_only=False,
        prompt_for_token=False,
    )
    assert re.search("creating archives in: .*backups", caplog.text)
    assert f"found 1 repos for user '{USER}'" in caplog.text
    assert "gists" not in caplog.text
    assert re.search(f"cloning repo: {USER}/{repo}.git to: .*backups", caplog.text)
    assert "creating archive:" not in caplog.text
    assert "archive size:" not in caplog.text
    assert "deleting repo" not in caplog.text
    assert f"successfully backed up '{repo}' repo" in caplog.text
    assert Path(tmp_path / backup_dir / repo).exists()
    assert not Path(tmp_path / backup_dir / repo / ".git").exists()
    for extension in ("tar.gz", "zip"):
        assert not Path(tmp_path / backup_dir / f"{repo}.{extension}").exists()


def test_run_archive_1_match_with_history_pull_with_keep(tmp_path, caplog):
    caplog.set_level("INFO")
    backup_dir = "backups"
    repo = "githubtakeout"
    githubtakeout.run(
        username=USER,
        base_dir=tmp_path,
        pattern=repo,
        skip_pattern=None,
        archive_format="none",
        include_gists=False,
        include_history=True,
        bare=False,
        skip_forks=False,
        keep=True,
        list_only=False,
        prompt_for_token=False,
    )
    assert f"found 1 repos for user '{USER}'" in caplog.text
    assert "gists" not in caplog.text
    assert re.search(f"cloning repo: {USER}/{repo}.git to: .*backups", caplog.text)
    assert "pulling changes" not in caplog.text
    assert "creating archive:" not in caplog.text
    assert "archive size:" not in caplog.text
    assert "deleting repo" not in caplog.text
    assert f"successfully backed up '{repo}' repo" in caplog.text
    assert Path(tmp_path / backup_dir / repo).exists()
    assert Path(tmp_path / backup_dir / repo / ".git").exists()
    caplog.clear()
    githubtakeout.run(
        username=USER,
        base_dir=tmp_path,
        pattern=repo,
        skip_pattern=None,
        archive_format="zip",
        include_gists=False,
        include_history=True,
        bare=False,
        skip_forks=False,
        keep=True,
        list_only=False,
        prompt_for_token=False,
    )
    assert f"found 1 repos for user '{USER}'" in caplog.text
    assert "gists" not in caplog.text
    assert not re.search(f"cloning repo: {USER}/{repo}.git to: .*backups", caplog.text)
    assert re.search(
        f"pulling changes from repo: {USER}/{repo}.git to: .*backups", caplog.text
    )
    assert "creating archive:" in caplog.text
    assert "archive size:" in caplog.text
    assert "deleting repo" not in caplog.text
    assert f"successfully backed up '{repo}' repo" in caplog.text
    assert Path(tmp_path / backup_dir / repo).exists()
    assert Path(tmp_path / backup_dir / repo / ".git").exists()
    archive_file = Path(tmp_path / backup_dir / f"{repo}.zip")
    assert archive_file.exists()
    _assert_archive_contains(archive_file, ".git")


def test_run_bare_repo_clone_with_keep(tmp_path, caplog):
    caplog.set_level("INFO")
    backup_dir = "backups"
    repo = "githubtakeout"
    githubtakeout.run(
        username=USER,
        base_dir=tmp_path,
        pattern=repo,
        skip_pattern=None,
        archive_format="none",
        include_gists=False,
        include_history=False,
        bare=True,
        skip_forks=False,
        keep=True,
        list_only=False,
        prompt_for_token=False,
    )
    assert f"found 1 repos for user '{USER}'" in caplog.text
    assert re.search(f"cloning repo: {USER}/{repo}.git to: .*{backup_dir}", caplog.text)
    assert f"successfully backed up '{repo}' repo" in caplog.text
    bare_repo = Path(tmp_path / backup_dir / repo)
    assert bare_repo.exists()
    assert (bare_repo / "HEAD").exists()
    assert (bare_repo / "objects").exists()
    assert not (bare_repo / ".git").exists()


def test_run_bare_repo_fetch_with_keep(tmp_path, caplog):
    caplog.set_level("INFO")
    backup_dir = "backups"
    repo = "githubtakeout"
    githubtakeout.run(
        username=USER,
        base_dir=tmp_path,
        pattern=repo,
        skip_pattern=None,
        archive_format="none",
        include_gists=False,
        include_history=False,
        bare=True,
        skip_forks=False,
        keep=True,
        list_only=False,
        prompt_for_token=False,
    )
    caplog.clear()
    githubtakeout.run(
        username=USER,
        base_dir=tmp_path,
        pattern=repo,
        skip_pattern=None,
        archive_format="none",
        include_gists=False,
        include_history=False,
        bare=True,
        skip_forks=False,
        keep=True,
        list_only=False,
        prompt_for_token=False,
    )
    assert f"found 1 repos for user '{USER}'" in caplog.text
    assert not re.search(
        f"cloning repo: {USER}/{repo}.git to: .*{backup_dir}", caplog.text
    )
    assert re.search(
        f"pulling changes from repo: {USER}/{repo}.git to: .*{backup_dir}",
        caplog.text,
    )
    assert f"successfully backed up '{repo}' repo" in caplog.text
    bare_repo = Path(tmp_path / backup_dir / repo)
    assert bare_repo.exists()
    assert (bare_repo / "HEAD").exists()
    assert not (bare_repo / ".git").exists()


@pytest.mark.parametrize("archive_format", ["zip", "tar"])
def test_run_bare_repo_archive(archive_format, tmp_path, caplog):
    caplog.set_level("INFO")
    backup_dir = "backups"
    repo = "githubtakeout"
    githubtakeout.run(
        username=USER,
        base_dir=tmp_path,
        pattern=repo,
        skip_pattern=None,
        archive_format=archive_format,
        include_gists=False,
        include_history=False,
        bare=True,
        skip_forks=False,
        keep=False,
        list_only=False,
        prompt_for_token=False,
    )
    assert f"found 1 repos for user '{USER}'" in caplog.text
    assert "creating archive:" in caplog.text
    assert "archive size:" in caplog.text
    assert "deleting repo" in caplog.text
    assert f"successfully backed up '{repo}' repo" in caplog.text
    extension = "tar.gz" if archive_format == "tar" else archive_format
    archive_file = Path(tmp_path / backup_dir / f"{repo}.{extension}")
    assert archive_file.exists()
    _assert_archive_contains(archive_file, "HEAD")
    assert not Path(tmp_path / backup_dir / repo).exists()


@pytest.mark.parametrize("archive_format", ["zip", "tar"])
@pytest.mark.parametrize("description", ["Notes", "Notes" * 60, "メモ" * 60])
def test_gists_with_the_same_description(
    tmp_path, monkeypatch, archive_format, description
):
    def clone(repo_url, local_repo_dir, include_history, *, bare):
        local_repo_dir.mkdir()
        (local_repo_dir / "notes.txt").write_text(local_repo_dir.name, encoding="utf-8")

    monkeypatch.setattr(githubtakeout, "clone", clone)
    gist_ids = ["abc123", "def456"]
    for gist_id in gist_ids:
        githubtakeout.get_and_archive_repo(
            f"https://gist.github.com/{gist_id}.git",
            tmp_path / gist_id,
            archive_format,
            include_history=False,
            keep=False,
            description=description,
        )
    assert len(list(tmp_path.iterdir())) == len(gist_ids)
    for gist_id in gist_ids:
        (path,) = tmp_path.glob(f"gist - {gist_id} - {description[:2]}*")
        assert len(path.name.encode()) <= 255
        member = f"{gist_id}/notes.txt"
        if archive_format == "zip":
            with zipfile.ZipFile(path) as archive:
                assert archive.read(member) == gist_id.encode()
        else:
            with tarfile.open(path) as archive:
                assert archive.extractfile(member).read() == gist_id.encode()
