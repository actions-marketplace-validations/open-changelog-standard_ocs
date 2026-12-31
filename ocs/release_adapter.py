#!/usr/bin/env python3
"""Translate actual release-tool outputs into a reviewed local OCS bundle."""
import argparse
import datetime as dt
import sys
import re
import subprocess
from pathlib import Path

if __package__:
    from . import from_commits as converter
    from . import validate_ocs as validator
else:
    import from_commits as converter
    import validate_ocs as validator


def publication_date(value):
    if not isinstance(value,str):
        converter.fail("Publication timestamp required.")
    try:
        stamp=dt.datetime.fromisoformat(value.replace("Z","+00:00"))
        if stamp.tzinfo is None:
            converter.fail("Publication timestamp needs a timezone.")
        return stamp.astimezone(dt.timezone.utc).date().isoformat()
    except ValueError:
        converter.fail("Invalid publication timestamp.")


def metadata(tool, raw, product, explicit_date=None, explicit_version=None):
    if tool=="github-event":
        release=raw.get("release",{})
        if raw.get("action")!="published" or not isinstance(release,dict) or release.get("draft") is not False:
            converter.fail("Use a published, non-draft GitHub release event.")
        # Tag formats are project-specific. Require explicit version for tags
        # that are not themselves valid OCS version identifiers.
        tag=release.get("tag_name")
        if not isinstance(tag,str) or not tag:
            converter.fail("Published release tag required.")
        if explicit_version is not None and re.fullmatch(validator.VERSION,tag,re.ASCII):
            if tag.lstrip("vV")!=explicit_version.lstrip("vV"):
                converter.fail("Explicit version does not match published version tag.")
        version=explicit_version or tag
        date=publication_date(release.get("published_at"))
        url=release.get("html_url")
    elif tool=="release-please":
        if raw.get("release_created") is not True and raw.get("release_created")!="true":
            converter.fail("Release Please did not create a release.")
        version=raw.get("version")
        date=explicit_date
        url=raw.get("html_url")
    elif tool=="changesets":
        if raw.get("published") is not True and raw.get("published")!="true":
            converter.fail("Changesets did not publish a package.")
        packages=raw.get("publishedPackages",raw.get("published-packages"))
        if isinstance(packages,str): packages=validator.parse_json(packages)
        if not isinstance(packages,list):
            converter.fail("Expected published package output.")
        matches=[p for p in packages if isinstance(p,dict) and p.get("name")==product]
        if len(matches)!=1:
            converter.fail("Exactly one published package must match the product.")
        version=matches[0].get("version")
        date=explicit_date
        url=None
    elif tool=="semantic-release":
        if raw.get("published") is not True:
            converter.fail("Use metadata from a successful publication.")
        version=raw.get("version")
        date=explicit_date
        url=raw.get("url")
    elif tool=="standard-version":
        # Standard Version only prepares a version/tag. Require explicit
        # publication confirmation from the downstream publishing stage.
        if raw.get("published") is not True:
            converter.fail("Standard Version tags alone are not proof of publication.")
        version=raw.get("version")
        date=explicit_date
        url=raw.get("url")
    else:
        converter.fail("Unsupported release-tool input.")
    if not isinstance(version,str) or not isinstance(date,str) or not validator.real_date(date):
        converter.fail("Actual released version and publication date are required.")
    if explicit_version is not None and version!=explicit_version:
        converter.fail("Release version does not match explicit version.")
    if explicit_date is not None and date!=explicit_date:
        converter.fail("Release date does not match explicit publication date.")
    if url is not None and not isinstance(url,str):
        converter.fail("Invalid release URL.")
    return version,date,url


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tool",choices=["github-event","release-please","changesets","semantic-release","standard-version"],required=True)
    p.add_argument("--metadata",type=Path,required=True)
    p.add_argument("--product",required=True);p.add_argument("--ecosystem",required=True)
    p.add_argument("--date");p.add_argument("--version")
    src=p.add_mutually_exclusive_group(required=True)
    src.add_argument("--commits-file",type=Path)
    src.add_argument("--from-ref")
    src.add_argument("--from-root",action="store_true")
    p.add_argument("--to-ref");p.add_argument("--repo",type=Path,default=Path("."))
    p.add_argument("--history",type=Path);p.add_argument("--output-dir",type=Path,required=True)
    p.add_argument("--allow-unmapped",action="store_true")
    args=p.parse_args()
    try:
        raw=validator.parse_json(validator.read_utf8(args.metadata))
        if not isinstance(raw,dict): converter.fail("Release metadata must be a JSON object.")
        version,date,url=metadata(args.tool,raw,args.product,args.date,args.version)
        if args.tool=="changesets" and not args.commits_file:
            converter.fail("Changesets requires a curated per-package commit list. Repository-wide history may include unrelated packages.")
        if args.commits_file and args.to_ref:
            converter.fail("Do not combine a commit list and Git range.")
        if not args.commits_file and not args.to_ref:
            converter.fail("An explicit release end ref is required.")
        if args.tool in ("github-event","release-please") and not args.commits_file:
            # Ensure the selected range ends at the actual published tag/SHA.
            published_ref=raw["release"].get("tag_name") if args.tool=="github-event" else raw.get("tag_name")
            if not isinstance(published_ref,str) or converter.resolve(args.repo,args.to_ref)!=converter.resolve(args.repo,published_ref):
                converter.fail("Git range does not end at the published release tag.")
            if args.tool=="release-please" and raw.get("sha") and converter.resolve(args.repo,args.to_ref)!=converter.resolve(args.repo,raw["sha"]):
                converter.fail("Git range does not match the released SHA.")
        messages=converter.load_messages(args.commits_file) if args.commits_file else converter.git_messages(args.repo,args.from_ref,args.to_ref,args.from_root)
        files,warnings=converter.make_bundle(messages,args.product,args.ecosystem,version,date,validator.load_schema(),args.allow_unmapped,args.history,url)
        converter.write_bundle(args.output_dir,files)
        print(f"Generated 3 structurally valid OCS files ({len(warnings)} editorial warning(s)); review before publication.")
        return 0
    except validator.InvalidOCS as error:
        print(str(error),file=sys.stderr);return 1
    except (OSError,ValueError,TypeError,subprocess.TimeoutExpired) as error:
        print("Release adaptation failed:",type(error).__name__,file=sys.stderr);return 1

if __name__=="__main__":
    sys.exit(main())
