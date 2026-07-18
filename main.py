#!/usr/bin/env python
# SPDX-License-Identifier: GPL-2.0-or-later

import argparse
import sys
from pathlib import Path
from model.catalog import Catalog
from source.source import Source


def create_catalog(gh_token=None, source_filter=None):
    # If a previous catalog file exists, delete it...
    catalog_file = Path("catalog.json")
    if catalog_file.exists():
        catalog_file.unlink()

    catalog = Catalog()

    interrupted = False
    try:
        for s in Source.list_sources(gh_token):
            if source_filter and source_filter not in s.name():
                continue
            try:
                print(f"[+] Retrieving extensions from {s}...")
                for e in s.list_extensions():
                    catalog.add_extension(e)
            except Exception as e:
                print(f"[!] Could not retrieve extensions for {s}")
                print(e)
            print("\n\n")
    except KeyboardInterrupt:
        interrupted = True
        print("\n[!] Interrupted! Saving the catalog collected so far...")
    finally:
        catalog.write_to_file(catalog_file)
        print(f"[+] Catalog written to {catalog_file}")

    if interrupted:
        sys.exit(130)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gh-token", help="Github API token to avoid rate limiting")
    parser.add_argument(
        "--source-filter", help="Source name filter", type=str, default=None
    )
    args = parser.parse_args()
    create_catalog(args.gh_token, args.source_filter)


if __name__ == "__main__":
    main()
