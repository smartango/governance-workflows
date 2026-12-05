i#!/usr/bin/env python3
"""Check GitHub App installations against active Deploy Keys on smartango/governance-engine."""

from __future__ import annotations

import base64
import json
import os
import subprocess
import time
import urllib.error
import urllib.request

API_BASE = "https://" + "api." + "github.com"


def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def generate_app_jwt(app_id: str, pem_key: str) -> str:
    now = int(time.time())
    header = b64url(json.dumps({"alg": "RS256", "typ": "JWT"}, separators=(",", ":")).encode("utf-8"))
    payload = b64url(
        json.dumps({"iat": now - 60, "exp": now + 540, "iss": app_id}, separators=(",", ":")).encode("utf-8")
    )
    signing_input = f"{header}.{payload}".encode("ascii")

    proc = subprocess.run(
        ["bash", "-c", 'openssl dgst -sha256 -sign <(printf "%s" "$APP_PEM")'],
        input=signing_input,
        env={**os.environ, "APP_PEM": pem_key},
        capture_output=True,
        check=True,
    )
    signature = b64url(proc.stdout)
    return f"{header}.{payload}.{signature}"


def github_api(path: str, token: str, method: str = "GET", payload: dict | None = None) -> dict | list:
    url = f"{API_BASE}{path}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API {exc.code} on {method} {path}: {err_body}") from exc


def main() -> None:
    app_id = os.environ["SMARTANGO_APP_ID"]
    app_pem = os.environ["SMARTANGO_APP_PRIVATE_KEY"]

    app_jwt = generate_app_jwt(app_id, app_pem)

    # 0. Inspect authenticated App & smartango installation directly
    app_info = github_api("/app", app_jwt)
    print(f"Authenticated as App: {app_info.get('slug')} (id={app_info.get('id')})")

    smartango_inst = github_api("/orgs/smartango/installation", app_jwt)
    smartango_inst_id = smartango_inst["id"]
    print("Smartango installation permissions:", json.dumps(smartango_inst.get("permissions", {})))

    # Mint token explicitly requesting administration + issues on governance-engine
    gov_token_resp = github_api(
        f"/app/installations/{smartango_inst_id}/access_tokens",
        app_jwt,
        method="POST",
        payload={
            "repositories": ["governance-engine"],
            "permissions": {"administration": "write", "issues": "write"},
        },
    )
    gov_token = gov_token_resp["token"]

    # 1. Fetch active Deploy Keys on smartango/governance-engine
    keys = github_api("/repos/smartango/governance-engine/keys", gov_token)
    active_repos = {k["title"] for k in keys}

    # 2. Fetch all installations of the GitHub App
    installations = github_api("/app/installations", app_jwt)
    pending_repos: list[str] = []

    for inst in installations:
        inst_id = inst["id"]
        token_resp = github_api(
            f"/app/installations/{inst_id}/access_tokens",
            app_jwt,
            method="POST",
        )
        inst_token = token_resp["token"]
        repos_resp = github_api("/installation/repositories", inst_token)
        for repo in repos_resp.get("repositories", []):
            full_name = repo["full_name"]
            if full_name == "smartango/governance-engine":
                continue
            if full_name not in active_repos:
                pending_repos.append(full_name)

    if not pending_repos:
        print("No pending installations found.")
        return

    print("Pending approval:", ", ".join(pending_repos))

    # 3. Open an issue on smartango/governance-engine for each new pending repo (deduplicated)
    open_issues = github_api(
        "/repos/smartango/governance-engine/issues?state=open&per_page=100",
        gov_token,
    )
    existing_titles = {issue["title"] for issue in open_issues}

    for repo in pending_repos:
        title = f"Activation request: {repo}"
        if title in existing_titles:
            print(f"Issue already open for {repo}, skipping.")
            continue
        owner, name = repo.split("/", 1)
        body = (
            f"Repository **`{repo}`** installed the Smartango Governance Engine GitHub App "
            f"and is awaiting commercial approval.\n\n"
            f"To activate it, run **Onboard Workflow User Repo** with:\n"
            f"- `target_owner`: `{owner}`\n"
            f"- `target_repo`: `{name}`\n"
        )
        github_api(
            "/repos/smartango/governance-engine/issues",
            gov_token,
            method="POST",
            payload={"title": title, "body": body},
        )
        print(f"Opened activation request issue for {repo}.")


if __name__ == "__main__":
    main()

