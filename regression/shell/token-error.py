#!/usr/bin/env python3
"""Check that a failed upload-token request shows PGYER's error code and message.

Runs the real getUploadToken function with curl replaced locally, once with the
host's JSON tools and once with only sed and head on PATH (the fallback used on
minimal CI images). No network requests are made.
"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

repo = Path(__file__).resolve().parents[2]
bash = shutil.which("bash")
if not bash:
    raise SystemExit("These regressions require Bash.")

cases = [
    ("wrong-key", '{"code":1002,"message":"_api_key not found"}',
     ["code 1002", "_api_key not found"]),
    ("quota", '{"code":1216,"message":"App failed to publish."}',
     ["code 1216", "App failed to publish."]),
    ("unicode-message", '{"code":1081,"message":"没有权限"}',
     ["code 1081", "没有权限"]),
    ("missing-message", '{"code":1002}', ["code 1002", "Unknown error"]),
    ("not-json", "<html>502 Bad Gateway</html>", ["unexpected response"]),
    ("success-without-params", '{"code":0,"data":{"key":"x.apk"}}', ["unexpected response"]),
]
command = r"""
source "$REPO/shell-demo/pgyer_upload.sh"
LOG_ENABLE=0
api_key=fixture
buildType=apk
API_BASE_URL=https://api.invalid/apiv2
curl() { printf '%s' "$PAYLOAD"; }
getUploadToken
"""


def run(mode, path):
    for name, payload, expected in cases:
        env = dict(os.environ, REPO=str(repo), PAYLOAD=payload, LC_ALL="C.UTF-8")
        if path is not None:
            env["PATH"] = path
        result = subprocess.run(
            [bash, "--noprofile", "--norc", "-c", command],
            env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            universal_newlines=True, timeout=10,
        )
        output = result.stdout + result.stderr
        assert result.returncode != 0, (mode, name, output)
        assert "Token obtained" not in output, (mode, name, output)
        for text in expected:
            assert text in output, (mode, name, text, output)
        print("PASS Shell token error (%s) %s" % (mode, name))


run("host tools", None)
with tempfile.TemporaryDirectory(prefix="pgyer-token-error-") as folder:
    # Hide python3 and jq without changing the host system.
    for tool in ("sed", "head"):
        Path(folder, tool).symlink_to(shutil.which(tool))
    run("sed fallback", folder)
