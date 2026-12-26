"""Check staged Git files and reachable history for potential credential leaks."""
import re
import subprocess
from pathlib import Path

from dotenv import dotenv_values


def git(*args, input_text=None):
    return subprocess.run(
        ["git", *args], input=input_text, text=True,
        encoding="utf-8", errors="replace", capture_output=True
    )


if not Path(".env").is_file():
    raise SystemExit("CHECK INCOMPLETE: Run from the project folder containing .env.")

config = dotenv_values(".env")
secrets = sorted({
    value for name, value in config.items()
    if value and re.search(r"KEY|TOKEN|PASSWORD|SECRET", name, re.I)
})

if not secrets or not config.get("OPENAI_API_KEY") or not config.get("NEO4J_PASSWORD"):
    raise SystemExit("CHECK INCOMPLETE: Verify your .env credential variable names and values.")

if any("\n" in value or "\r" in value for value in secrets):
    raise SystemExit("CHECK INCOMPLETE: Multiline credentials need a separate check.")

# Send values privately through standard input, not as command-line arguments.
secret_input = "\n".join(secrets) + "\n"

# Additional patterns catch some older/unknown provider tokens.
token_pattern = (
    r"sk-[A-Za-z0-9_-]{20,}|"
    r"hf_[A-Za-z0-9]{15,}|"
    r"ghp_[A-Za-z0-9]{20,}|"
    r"github_pat_[A-Za-z0-9_]{20,}|"
    r"lsv2_(pt|sk)_[A-Za-z0-9_-]{12,}"
)


def redact(text):
    for secret in secrets:
        text = text.replace(secret, "[REDACTED]")
    return text


def scan(label, scope):
    matches = set()
    commands = [
        (["grep", "-l", "-F", "-f", "-", *scope, "--"], secret_input),
        (["grep", "-l", "-E", "-e", token_pattern, *scope, "--"], None),
    ]
    for command, data in commands:
        result = git(*command, input_text=data)
        if result.returncode not in (0, 1):
            raise SystemExit("CHECK INCOMPLETE: Git search failed. Do not push yet.")
        matches.update(result.stdout.splitlines())

    if matches:
        print(f"WARNING: Potential credential match in {label}:")
        for filename in sorted(matches):
            print(" -", redact(filename))
        return True
    return False


staged = git("ls-files")
if staged.returncode != 0 or not staged.stdout.strip():
    raise SystemExit("CHECK INCOMPLETE: Initialise Git and stage the intended files first.")

# Sensitive configuration files should not be present in the index,
# even when the credentials have changed.
private_files = git("ls-files", "--", ".env", ".streamlit/secrets.toml")
if private_files.returncode != 0:
    raise SystemExit("CHECK INCOMPLETE: Could not check tracked private files.")

problem = False
if private_files.stdout.strip():
    print("WARNING: A private configuration file is tracked by Git.")
    problem = True

problem = scan("the Git index (files prepared for upload)", ["--cached"]) or problem

history = git("rev-list", "--all")
if history.returncode != 0:
    raise SystemExit("CHECK INCOMPLETE: Could not check Git history.")

commits = history.stdout.splitlines()
for commit in commits:
    problem = scan(f"commit {commit[:8]}", [commit]) or problem

print(f"Reachable commits checked: {len(commits)}")
if problem:
    print("RESULT: REVIEW REQUIRED. Do not push yet.")
    raise SystemExit(1)

print("RESULT: No matching credentials detected in the index or reachable commits.")
print("This is a limited check. Manually review code and GitHub history as well.")
