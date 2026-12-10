#!/usr/bin/env python
# SPDX-License-Identifier: GPL-2.0-or-later

import json


class ExtensionVersion:
    def __init__(self, extension_version, ghidra_version, is_prerelease, url, sha256):
        # Internal format version to keep readers compatible whenever the format changes.
        # If a field of this class changes, changing the encoder, it should be bumped.
        self._fmt_version = 1
        self._extension_version = extension_version
        self._ghidra_version = ghidra_version
        self._is_prerelease = is_prerelease
        self._url = url
        self._sha256 = sha256

    def _key(self):
        # A release usually ships one build per supported Ghidra version, so
        # neither version identifies a build on its own.
        return (self._extension_version, self._ghidra_version)

    def __eq__(self, other):
        if not isinstance(other, ExtensionVersion):
            return False
        return self._key() == other._key()

    def __hash__(self):
        return hash(self._key())

    def __lt__(self, other):
        if not isinstance(other, ExtensionVersion):
            raise NotImplementedError()
        return self._key() < other._key()


class ExtensionVersionEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, ExtensionVersion):
            return {
                "extension_version": o._extension_version,
                "ghidra_version": o._ghidra_version,
                "is_prerelease": o._is_prerelease,
                "url": o._url,
                "sha256": o._sha256,
            }
        return super().default(o)
