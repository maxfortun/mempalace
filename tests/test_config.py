import os
import json
import tempfile
from mempalace.config import MempalaceConfig


def test_default_config():
    cfg = MempalaceConfig(config_dir=tempfile.mkdtemp())
    assert "palace" in cfg.palace_path
    assert cfg.collection_name == "mempalace_drawers"


def test_config_from_file():
    tmpdir = tempfile.mkdtemp()
    with open(os.path.join(tmpdir, "config.json"), "w") as f:
        json.dump({"palace_path": "/custom/palace"}, f)
    cfg = MempalaceConfig(config_dir=tmpdir)
    assert cfg.palace_path == "/custom/palace"


def test_env_override():
    os.environ["MEMPALACE_PALACE_PATH"] = "/env/palace"
    cfg = MempalaceConfig(config_dir=tempfile.mkdtemp())
    assert cfg.palace_path == "/env/palace"
    del os.environ["MEMPALACE_PALACE_PATH"]


def test_init():
    tmpdir = tempfile.mkdtemp()
    cfg = MempalaceConfig(config_dir=tmpdir)
    cfg.init()
    assert os.path.exists(os.path.join(tmpdir, "config.json"))


def test_include_sensitive_default():
    """Test that include_sensitive defaults to False."""
    cfg = MempalaceConfig(config_dir=tempfile.mkdtemp())
    assert cfg.include_sensitive is False


def test_include_sensitive_from_config():
    """Test that include_sensitive can be set from config file."""
    tmpdir = tempfile.mkdtemp()
    with open(os.path.join(tmpdir, "config.json"), "w") as f:
        json.dump({"include_sensitive": True}, f)
    cfg = MempalaceConfig(config_dir=tmpdir)
    assert cfg.include_sensitive is True


def test_include_sensitive_env_override():
    """Test that MEMPALACE_INCLUDE_SENSITIVE env var overrides config."""
    tmpdir = tempfile.mkdtemp()
    with open(os.path.join(tmpdir, "config.json"), "w") as f:
        json.dump({"include_sensitive": False}, f)

    os.environ["MEMPALACE_INCLUDE_SENSITIVE"] = "true"
    try:
        cfg = MempalaceConfig(config_dir=tmpdir)
        assert cfg.include_sensitive is True
    finally:
        del os.environ["MEMPALACE_INCLUDE_SENSITIVE"]


def test_include_sensitive_env_false():
    """Test that MEMPALACE_INCLUDE_SENSITIVE=false works."""
    os.environ["MEMPALACE_INCLUDE_SENSITIVE"] = "false"
    try:
        cfg = MempalaceConfig(config_dir=tempfile.mkdtemp())
        assert cfg.include_sensitive is False
    finally:
        del os.environ["MEMPALACE_INCLUDE_SENSITIVE"]


def test_sensitive_config_defaults():
    """Test that sensitive file config returns default values."""
    cfg = MempalaceConfig(config_dir=tempfile.mkdtemp())
    assert ".env" in cfg.sensitive_filenames
    assert ".pem" in cfg.sensitive_extensions
    assert "secret" in cfg.sensitive_patterns


def test_sensitive_config_customization():
    """Test that sensitive file config can be customized."""
    tmpdir = tempfile.mkdtemp()
    with open(os.path.join(tmpdir, "config.json"), "w") as f:
        json.dump({
            "sensitive_filenames": ["custom.txt"],
            "sensitive_extensions": [".custom"],
            "sensitive_patterns": ["custom_pattern"],
        }, f)
    cfg = MempalaceConfig(config_dir=tmpdir)
    assert "custom.txt" in cfg.sensitive_filenames
    assert ".env" not in cfg.sensitive_filenames  # replaced, not merged
    assert ".custom" in cfg.sensitive_extensions
    assert "custom_pattern" in cfg.sensitive_patterns
