"""Vault watcher for Asterocrypta policy packs.

The watcher rejects malformed files before any cryptographic operation, then
verifies trust/TTL/replay/signature before decrypting and printing the spec.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import time

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from .crypto import AgentPackVerifier, EncryptedPack, ReplayCache, TrustedKeyRegistry
from .envelope_schema import validate_envelope_shape


def wait_for_stable_file(path: Path, timeout_seconds: float = 3.0) -> None:
    start = time.time()
    last_size = -1
    stable_reads = 0
    while time.time() - start < timeout_seconds:
        if not path.exists():
            time.sleep(0.05)
            continue
        size = path.stat().st_size
        if size == last_size and size > 0:
            stable_reads += 1
            if stable_reads >= 2:
                return
        else:
            stable_reads = 0
            last_size = size
        time.sleep(0.05)
    raise TimeoutError(f"file did not stabilize: {path}")


class VaultWatcherHandler(FileSystemEventHandler):
    def __init__(self, passphrase: str, trusted_keys: TrustedKeyRegistry, replay_cache: ReplayCache) -> None:
        self.verifier = AgentPackVerifier(passphrase, trusted_keys, replay_cache)

    def on_created(self, event) -> None:  # type: ignore[override]
        self._handle(event)

    def on_modified(self, event) -> None:  # type: ignore[override]
        self._handle(event)

    def _handle(self, event) -> None:
        if event.is_directory or not str(event.src_path).endswith(".enc"):
            return
        path = Path(event.src_path)
        try:
            wait_for_stable_file(path)
            envelope = json.loads(path.read_text(encoding="utf-8"))
            validate_envelope_shape(envelope)
            pack = EncryptedPack.from_dict(envelope)
            spec = self.verifier.verify_and_decrypt(pack)
            print(json.dumps({"event": "accepted_pack", "path": str(path), "project": spec.get("identity", {}).get("project")}, indent=2))
        except Exception as exc:
            print(json.dumps({"event": "rejected_pack", "path": str(path), "reason": str(exc)}, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vault", default="vault")
    parser.add_argument("--trusted-keys", default=".asterocrypta/trusted_keys.json")
    parser.add_argument("--replay-cache", default=".asterocrypta/seen_packs.json")
    args = parser.parse_args()

    passphrase = os.environ.get("ASTEROCRYPTA_PASSPHRASE")
    if not passphrase:
        raise RuntimeError("ASTEROCRYPTA_PASSPHRASE must be set")

    vault = Path(args.vault)
    vault.mkdir(parents=True, exist_ok=True)
    handler = VaultWatcherHandler(passphrase, TrustedKeyRegistry(args.trusted_keys), ReplayCache(args.replay_cache))

    for existing in vault.glob("*.enc"):
        fake_event = type("Event", (), {"is_directory": False, "src_path": str(existing)})()
        handler._handle(fake_event)

    observer = Observer()
    observer.schedule(handler, str(vault), recursive=False)
    observer.start()
    print(f"Monitoring for *.enc files in {vault}")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()


if __name__ == "__main__":
    main()
