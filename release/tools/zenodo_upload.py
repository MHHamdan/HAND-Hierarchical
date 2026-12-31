#!/usr/bin/env python3
"""Archive the released weights on Zenodo (REST API), as a draft unless --publish is given.

The deposit holds exactly the files of the GitHub release (the three per-seed zips and
SHA256SUMS), so Zenodo, GitHub and Hugging Face serve byte-identical weights. Steps:

  1. fetch the files (default: GitHub release v1.2.0 of MHHamdan/Faster-HAND) and check them
     against SHA256SUMS;
  2. create a deposition (or, with --new-version-of <record id>, a new version of an existing
     one), reserve its DOI, upload the files to its bucket and set the metadata from
     release/zenodo/metadata.json;
  3. verify the MD5 Zenodo reports for every uploaded file;
  4. publish only with --publish. Publishing mints the DOI and cannot be undone; the draft can
     be reviewed at the printed URL first.

    export ZENODO_TOKEN=...            # zenodo.org > Account > Applications > Personal access
                                       # token, scopes deposit:write and deposit:actions
    python release/tools/zenodo_upload.py                 # draft; prints the reserved DOI
    python release/tools/zenodo_upload.py --sandbox       # same against sandbox.zenodo.org
    python release/tools/zenodo_upload.py --deposition <id> --publish   # publish that draft
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile

import requests

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_META = os.path.join(REPO, "release", "zenodo", "metadata.json")
FILES = ["hand-read2016-mixed-page-s0.zip", "hand-read2016-mixed-page-s1.zip",
         "hand-read2016-mixed-page-s2.zip", "SHA256SUMS"]


def digest(path, algo):
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(files_dir, tag, repo):
    if files_dir:
        d = files_dir
    else:
        d = tempfile.mkdtemp(prefix="hand_zenodo_")
        subprocess.run(["gh", "release", "download", tag, "-R", repo, "-D", d, "--clobber"], check=True)
    sums = {}
    for line in open(os.path.join(d, "SHA256SUMS"), encoding="utf-8"):
        h, name = line.split()
        sums[name.lstrip("*")] = h
    for name in FILES[:-1]:
        got = digest(os.path.join(d, name), "sha256")
        if sums.get(name) != got:
            sys.exit("sha256 mismatch for %s: %s vs SHA256SUMS %s" % (name, got, sums.get(name)))
        print("ok  %s  %s" % (got, name))
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--files-dir", help="directory holding the release files (default: download them)")
    ap.add_argument("--release-tag", default="v1.2.0")
    ap.add_argument("--release-repo", default="MHHamdan/Faster-HAND")
    ap.add_argument("--metadata", default=DEFAULT_META)
    ap.add_argument("--sandbox", action="store_true", help="use sandbox.zenodo.org")
    ap.add_argument("--deposition", type=int, help="continue an existing draft instead of creating one")
    ap.add_argument("--new-version-of", type=int, help="record id of a published version to extend")
    ap.add_argument("--publish", action="store_true", help="publish (mints the DOI; irreversible)")
    a = ap.parse_args()

    token = os.environ.get("ZENODO_TOKEN")
    if not token:
        sys.exit("set ZENODO_TOKEN (scopes deposit:write, deposit:actions)")
    api = "https://%szenodo.org/api" % ("sandbox." if a.sandbox else "")
    s = requests.Session()
    s.headers["Authorization"] = "Bearer " + token

    def call(method, url, **kw):
        r = s.request(method, url if url.startswith("http") else api + url, **kw)
        if r.status_code >= 400:
            sys.exit("%s %s -> %d\n%s" % (method, url, r.status_code, r.text))
        return r.json() if r.content else {}

    if a.deposition:
        dep = call("GET", "/deposit/depositions/%d" % a.deposition)
    else:
        files_dir = fetch(a.files_dir, a.release_tag, a.release_repo)
        if a.new_version_of:
            nv = call("POST", "/deposit/depositions/%d/actions/newversion" % a.new_version_of)
            dep = call("GET", nv["links"]["latest_draft"])
            for f in dep.get("files", []):           # a new version starts with the old files
                call("DELETE", f["links"]["self"])
        else:
            dep = call("POST", "/deposit/depositions", json={})
        meta = json.load(open(a.metadata, encoding="utf-8"))
        meta["prereserve_doi"] = True
        dep = call("PUT", "/deposit/depositions/%d" % dep["id"], json={"metadata": meta})
        bucket = dep["links"]["bucket"]
        for name in FILES:
            path = os.path.join(files_dir, name)
            print("upload %s (%.1f MB)" % (name, os.path.getsize(path) / 1e6))
            with open(path, "rb") as fh:
                up = call("PUT", "%s/%s" % (bucket, name), data=fh)
            want = digest(path, "md5")
            if up.get("checksum", "").replace("md5:", "") != want:
                sys.exit("md5 mismatch after upload of %s: %s vs %s" % (name, up.get("checksum"), want))
        dep = call("GET", "/deposit/depositions/%d" % dep["id"])

    doi = dep["metadata"].get("prereserve_doi", {}).get("doi") or dep.get("doi")
    print("deposition %d  state=%s  reserved DOI %s" % (dep["id"], dep["state"], doi))
    print("review: %s" % dep["links"]["html"])
    if a.publish:
        dep = call("POST", "/deposit/depositions/%d/actions/publish" % dep["id"])
        print("published: https://doi.org/%s  (record %s)" % (dep["doi"], dep["record_id"]))


if __name__ == "__main__":
    main()
