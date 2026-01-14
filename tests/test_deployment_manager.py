import json
import os
from io import BytesIO

import pytest

from src.deployment_manager import (DeploymentConfig, DeploymentPlatform,
                                    TiinyDeploymentManager)


@pytest.fixture
def tiiny_manager():
    cfg = DeploymentConfig(
        platform=DeploymentPlatform.TIINY,
        region="n/a",
        bucket_name="tiiny",
        api_endpoint="https://tiiny.test",
    )
    return TiinyDeploymentManager(cfg)


def test_extract_url_from_html_simple(tiiny_manager):
    html = "<html><body>Deployed to https://abc123.tiiny.host some text</body></html>"
    url = tiiny_manager._extract_url_from_html(html)
    assert url == "https://abc123.tiiny.host"


def test_extract_url_from_html_json(tiiny_manager):
    html = '{"url": "https://share.tiiny.host/abcd"}'
    url = tiiny_manager._extract_url_from_html(html)
    assert url == "https://share.tiiny.host/abcd"


def test_create_deployment_archive(tmp_path, tiiny_manager):
    # Create some small files
    src_dir = tmp_path / "site"
    src_dir.mkdir()
    for i in range(3):
        p = src_dir / f"file{i}.txt"
        p.write_text("hello")

    buf, size = tiiny_manager.create_deployment_archive(str(src_dir))
    assert isinstance(buf, BytesIO)
    assert size > 0
    # Should be smaller than TIINY_MAX_FILE_SIZE
    from src.constants import TIINY_MAX_FILE_SIZE

    assert size <= TIINY_MAX_FILE_SIZE
