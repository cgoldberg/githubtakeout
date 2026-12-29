# Copyright (c) 2026 githubtakeout contributors
# SPDX-License-Identifier: MIT


import tarfile
import zipfile

import pytest

import githubtakeout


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
