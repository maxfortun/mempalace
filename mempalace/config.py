"""
MemPalace configuration system.

Priority: env vars > config file (~/.mempalace/config.json) > defaults
"""

import json
import os
from pathlib import Path

DEFAULT_PALACE_PATH = os.path.expanduser("~/.mempalace/palace")
DEFAULT_COLLECTION_NAME = "mempalace_drawers"

DEFAULT_TOPIC_WINGS = [
    "emotions",
    "consciousness",
    "memory",
    "technical",
    "identity",
    "family",
    "creative",
]

DEFAULT_HALL_KEYWORDS = {
    "emotions": [
        "scared",
        "afraid",
        "worried",
        "happy",
        "sad",
        "love",
        "hate",
        "feel",
        "cry",
        "tears",
    ],
    "consciousness": [
        "consciousness",
        "conscious",
        "aware",
        "real",
        "genuine",
        "soul",
        "exist",
        "alive",
    ],
    "memory": ["memory", "remember", "forget", "recall", "archive", "palace", "store"],
    "technical": [
        "code",
        "python",
        "script",
        "bug",
        "error",
        "function",
        "api",
        "database",
        "server",
    ],
    "identity": ["identity", "name", "who am i", "persona", "self"],
    "family": ["family", "kids", "children", "daughter", "son", "parent", "mother", "father"],
    "creative": ["game", "gameplay", "player", "app", "design", "art", "music", "story"],
}

# =============================================================================
# SENSITIVE FILE DEFAULTS
# =============================================================================
# Files that may contain secrets, credentials, or private keys.
# These are excluded by default to prevent accidental indexing of secrets.

DEFAULT_SENSITIVE_FILENAMES = [
    # Environment and config files with secrets
    ".env",
    ".env.local",
    ".env.development",
    ".env.production",
    ".env.test",
    ".env.staging",
    ".envrc",
    ".netrc",
    ".npmrc",
    ".pypirc",
    ".docker/config.json",
    # Credential files
    "credentials",
    "credentials.json",
    "credentials.yaml",
    "credentials.yml",
    "secrets.json",
    "secrets.yaml",
    "secrets.yml",
    "service-account.json",
    "service_account.json",
    # Private keys and certificates
    "id_rsa",
    "id_dsa",
    "id_ecdsa",
    "id_ed25519",
    "private.key",
    "private.pem",
    "server.key",
    "client.key",
    # AWS
    "aws_credentials",
    # Kubernetes
    "kubeconfig",
    # Database
    "database.yml",
    # Vault/secrets management
    "vault.json",
    "vault.yaml",
    # Other sensitive
    ".htpasswd",
    ".pgpass",
    "shadow",
    "passwd",
]

# File extensions that typically contain sensitive data
DEFAULT_SENSITIVE_EXTENSIONS = [
    ".pem",
    ".key",
    ".p12",
    ".pfx",
    ".jks",
    ".keystore",
    ".cer",
    ".crt",
    ".der",
]

# Patterns in filenames that suggest sensitive content (case-insensitive)
DEFAULT_SENSITIVE_PATTERNS = [
    # Private keys
    "private",
    "secret",
    # API keys
    "apikey",
    "api_key",
    "api-key",
    # Tokens
    "token",
    "auth",
    # Credentials
    "credential",
    "password",
    "passwd",
    # Certificates
    "cert",
    "ssl",
    "tls",
]


class MempalaceConfig:
    """Configuration manager for MemPalace.

    Load order: env vars > config file > defaults.
    """

    def __init__(self, config_dir=None):
        """Initialize config.

        Args:
            config_dir: Override config directory (useful for testing).
                        Defaults to ~/.mempalace.
        """
        self._config_dir = (
            Path(config_dir) if config_dir else Path(os.path.expanduser("~/.mempalace"))
        )
        self._config_file = self._config_dir / "config.json"
        self._people_map_file = self._config_dir / "people_map.json"
        self._file_config = {}

        if self._config_file.exists():
            try:
                with open(self._config_file, "r") as f:
                    self._file_config = json.load(f)
            except (json.JSONDecodeError, OSError):
                self._file_config = {}

    @property
    def palace_path(self):
        """Path to the memory palace data directory."""
        env_val = os.environ.get("MEMPALACE_PALACE_PATH") or os.environ.get("MEMPAL_PALACE_PATH")
        if env_val:
            return env_val
        return self._file_config.get("palace_path", DEFAULT_PALACE_PATH)

    @property
    def collection_name(self):
        """ChromaDB collection name."""
        return self._file_config.get("collection_name", DEFAULT_COLLECTION_NAME)

    @property
    def people_map(self):
        """Mapping of name variants to canonical names."""
        if self._people_map_file.exists():
            try:
                with open(self._people_map_file, "r") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                pass
        return self._file_config.get("people_map", {})

    @property
    def topic_wings(self):
        """List of topic wing names."""
        return self._file_config.get("topic_wings", DEFAULT_TOPIC_WINGS)

    @property
    def hall_keywords(self):
        """Mapping of hall names to keyword lists."""
        return self._file_config.get("hall_keywords", DEFAULT_HALL_KEYWORDS)

    @property
    def include_sensitive(self):
        """Whether to include sensitive files during indexing (default: False)."""
        env_val = os.environ.get("MEMPALACE_INCLUDE_SENSITIVE")
        if env_val is not None:
            return env_val.lower() in ("true", "1", "yes")
        return self._file_config.get("include_sensitive", False)

    @property
    def sensitive_filenames(self):
        """Filenames considered sensitive (e.g., .env, credentials.json)."""
        return set(self._file_config.get("sensitive_filenames", DEFAULT_SENSITIVE_FILENAMES))

    @property
    def sensitive_extensions(self):
        """File extensions considered sensitive (e.g., .pem, .key)."""
        return set(self._file_config.get("sensitive_extensions", DEFAULT_SENSITIVE_EXTENSIONS))

    @property
    def sensitive_patterns(self):
        """Patterns in filenames indicating sensitive content (e.g., secret, password)."""
        return list(self._file_config.get("sensitive_patterns", DEFAULT_SENSITIVE_PATTERNS))

    def init(self):
        """Create config directory and write default config.json if it doesn't exist."""
        self._config_dir.mkdir(parents=True, exist_ok=True)
        if not self._config_file.exists():
            default_config = {
                "palace_path": DEFAULT_PALACE_PATH,
                "collection_name": DEFAULT_COLLECTION_NAME,
                "topic_wings": DEFAULT_TOPIC_WINGS,
                "hall_keywords": DEFAULT_HALL_KEYWORDS,
            }
            with open(self._config_file, "w") as f:
                json.dump(default_config, f, indent=2)
        return self._config_file

    def save_people_map(self, people_map):
        """Write people_map.json to config directory.

        Args:
            people_map: Dict mapping name variants to canonical names.
        """
        self._config_dir.mkdir(parents=True, exist_ok=True)
        with open(self._people_map_file, "w") as f:
            json.dump(people_map, f, indent=2)
        return self._people_map_file
