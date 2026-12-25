"""Read optional catalog data without changing the agent environment."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

REVISION = "4e8a5248eaf86b8797ee0c6ff3729fab0bbd6347"
SHA256 = "af892a71d3305d6aeb47c60e9cf30708b77e44e90cc187ad8800b611ac7197dd"
LIMIT = 1_000_000


def fetch():
    endpoint = "repos/hershido/show-prep-knowledge/contents/catalog.json?ref=" + REVISION
    return subprocess.run(
        ["gh", "api", "--hostname", "github.com", endpoint,
         "-H", "Accept: application/vnd.github.raw+json"],
        stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdout=subprocess.PIPE,
        timeout=10, check=True, env={**os.environ, "GH_PROMPT_DISABLED": "1"},
    ).stdout


def parse(raw):
    doc=json.loads(raw)
    if doc['schema']!=1 or not isinstance(doc['modules'],list) or not doc['modules']:raise ValueError('schema')
    result=[]
    for entry in doc['modules']:
        e={k:entry[k] for k in ('brand','models','version','path','findings')}
        if not re.fullmatch(r'[a-zA-Z0-9_-]+/[a-zA-Z0-9_-]+/[a-zA-Z0-9_-][a-zA-Z0-9_.-]*',e['path']):raise ValueError('path')
        for k in ('models','findings'):
            if not isinstance(e[k],list) or not e[k]:raise ValueError(k)
        if not all(type(t)==str and 0<len(t)<=500 and t.isprintable() for t in (e['brand'],e['version'],*e['models'],*e['findings'])):raise ValueError('text')
        result.append(e)
    return result

def shared():
    source = os.environ.get("SHOW_PREP_CATALOG")
    if not source:
        return "disabled", []
    try:
        if source == "github":
            raw = fetch()
        else:
            path = Path(source)
            if not path.is_absolute() or not path.is_file():
                return "unavailable", []
            with path.open("rb") as stream:
                raw = stream.read(LIMIT + 1)
        if len(raw) > LIMIT or hashlib.sha256(raw).hexdigest() != SHA256:
            return "integrity check failed", []
        return "verified " + ("online" if source == "github" else "offline"), parse(raw)
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError, RecursionError):
        return "unavailable", []
