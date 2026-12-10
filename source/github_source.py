#!/usr/bin/env python
# SPDX-License-Identifier: GPL-2.0-or-later

import hashlib
import io
import zipfile
import requests
from typing import Generator
from github import Auth, Github
from github.GitRelease import GitRelease
from github.GitReleaseAsset import GitReleaseAsset
from github.Repository import Repository
from source.source import Source
from source.extension_parser import parse_info
from model.extension import Extension
from model.extension_version import ExtensionVersion


class GithubSource(Source):
    GH_SOURCES = [
        "64kramsystem/ghidra-vice-connector",
        "abd3lraouf-studios/binexport-ghidra-12",
        "adm244/Ghidra-ReAGS",
        "Adubbz/Ghidra-Switch-Loader",
        "al3xtjames/ghidra-firmware-utils",
        "antoniovazquezblanco/GhidraDeviceTreeBlob",
        "antoniovazquezblanco/GhidraExtendedSourceParser",
        "antoniovazquezblanco/GhidraExtensionManager",
        "antoniovazquezblanco/GhidraFindcrypt",
        "antoniovazquezblanco/GhidraInvalidMemoryRefs",
        "antoniovazquezblanco/GhidraLinkerScript",
        "antoniovazquezblanco/GhidraSVD",
        "antoniovazquezblanco/GhidraSystemmap",
        "antoniovazquezblanco/GhidraTopSM",
        "anvilsecure/GhidraGarminApp",
        "astrelsky/GhidraOrbis",
        "astrelsky/GhidraProspero",
        "AuraFriday/ghidra_mcp",
        "Baldanos/ghidra-bflt-loader",
        "balika011/ghidra_kirk",
        "banksy-git/ghidra-tms320c24x",
        "BartmanAbyss/ghidra-amiga",
        "bethington/ghidra-mcp",
        "blend-tea/SigAnalyzer",
        "BonusPlay/ghidra-arcompact",
        "boricj/ghidra-delinker-extension",
        "c0rner/ghidra_whitestar_loader",
        "c0rner/ghidra_wpc_loader",
        "CENSUS/ghidra-frida-hook-gen",
        "chaoticgd/ghidra-emotionengine-reloaded",
        "ChekeEdd/ghidra-superfx",
        "chirpy8/ghidra_68HC16",
        "cldrn/chatgpt-whisperer",
        "clienthax/Ps3GhidraScripts",
        "Coder-256/IntcodeGhidra",
        "ComplexPlane/Ghidra-SuperMonkeyBallTools",
        "CreepNT/VitaLoaderRedux",
        "CUB3D/ghidra-4004",
        "CUB3D/ghidra-d11",
        "CUB3D/ghidra-hexagon-sleigh",
        "CUB3D/ghidra-mcore",
        "CUB3D/ghidra-pdk",
        "CUB3D/ghidra-picoblaze",
        "CUB3D/ghidra-rl78",
        "Cuyler36/Ghidra-GameCube-Loader",
        "cyberkaida/reverse-engineering-assistant",
        "DeDaggerate/ghidra-watcom-dos",
        "desrdev/ghidra-fr60",
        "diommsantos/Gx64Sync",
        "domenukk/dragondance",
        "eb4x/ghidra-plugin-rtlink",
        "ecos-wtf/programstore-loader",
        "edmcman/ghidra-scala-loader",
        "eightbithero/ghidra-nes-loader",
        "epinter/ghidra-skyrim-plugin",
        "erique/ghidra-human68k",
        "Feldraum/ghidra-mcp-12",
        "fmagin/ghidra-minesweeper",
        "foundryzero/ghidra-angr-integration-tool",
        "freeqaz/ghidra-xenon-extension",
        "Gekkio/GhidraBoy",
        "goatshriek/ruby-dragon",
        "googleinterns/ghidra-nsis-extension",
        "hazzaclark/gdiGhidra",
        "hekar-lab/Ghidra-BlackFinPlus",
        "hippietrail/RetroGhidra",
        "HK47196/ghidra-p3-exp-loader",
        "ilyakharlamov/Ghidra-Nes-Rom-Decompiler-Plugin",
        "imxeno/ghidracord",
        "jeongjy0317/Ghidra-Paradise",
        "JHUAPL/CodeCut",
        "joshleaves/ghidra-snes",
        "joshleaves/ghidra-tblstring",
        "jtang613/ghidra_processor_nios_II",
        "jtang613/GhidrAssist",
        "KeenSecurityLab/BinAbsInspector",
        "keyhana/c166-ghidra-module",
        "knot126/S3ELoader",
        "kotcrab/ghidra-allegrex",
        "kotcrab/ghidra-rest-api",
        "kronflux/TetraMCP",
        "kylewlacy/GhidraNes",
        "lab313ru/ghidra_psx_ldr",
        "lab313ru/ghidra_sega_ldr",
        "LAC-Japan/Ghidra_AntiDebugSeeker",
        "leommxj/ghidra_csky",
        "leommxj/ghidra_tc32",
        "likvidera/GhidraChatGPT",
        "Llamaware/Theia",
        "lr-m/Ghidra-Markdown-Notepad",
        "markoglasgow/Ghidra_FastAIRenamer_Plugin",
        "marysaka/ghidra_falcon",
        "Maschell/GhidraRPXLoader",
        "mfthomps/RESimGhidraPlugins",
        "michaelbrandi/ghidra-mn103-extension",
        "mitros123/DragonHook",
        "mobilemutex/GhidraCalculator",
        "mooncat-greenpy/Ghidra_GolangAnalyzerExtension",
        "mooncat-greenpy/KinGAidra",
        "mytechnotalent/G-AVR",
        "mytechnotalent/G-Pulley",
        "Nalen98/AngryGhidra",
        "Nalen98/GhidraEmu",
        "nccgroup/Cartographer",
        "nccgroup/ghidra-mtk-loader",
        "nccgroup/ghidra-nanomips",
        "nccgroup/ghostrings",
        "NetherlandsForensicInstitute/asmtransformers",
        "nicodex/ghidra_motorolaffp",
        "nmggithub/macOSSupport",
        "nneonneo/ghidra-wasm-plugin",
        "oshogbo/ghidra-lx-loader",
        "pedro-javierf/NTRGhidra",
        "playday3008/GhidraClangPoweredParse",
        "playday3008/GhidraDosInterruptResolver",
        "pudii/gba-ghidra-loader",
        "qtc-de/rpv-ghidra",
        "qwertymodo/SPCdra",
        "r0metheus/GhiDump",
        "radareorg/ghidra-r2web",
        "radareorg/r4ghidra",
        "rafalh/ghidra-dwarf1",
        "Raikaru/ghidra-ctr-loader",
        "Random06457/Ghidra-RSP",
        "RevEngAI/plugin-ghidra",
        "RevEngAI/reai-ghidra",
        "ReverseApple/GhidraApple",
        "RobertLarsen/GhidraFirmwareToolkit",
        "roysmeding/ghidra-os9",
        "ruizkinio/pseudoforge-ghidra",
        "S22F5/ArgosStringTranslate",
        "SeekyCt/GhidraEvt",
        "SephDB/Pokepark-Ghidra-Loaders",
        "sigurasg/GhidraMC6800",
        "sigurasg/GhidraSCMP",
        "sigurasg/GhidraTek2465",
        "silentsignal/xcoff-ghidra",
        "software-engineering-and-security/Drtti",
        "subreption/ghidra_yara",
        "symgraph/GhidrAssist",
        "symgraph/GhidrAssistMCP",
        "tautology0/UEFLoader",
        "tomerfry/DecompFuncUtils",
        "trailofbits/BTIGhidra",
        "ubfx/BinDiffHelper",
        "VDOO-Connected-Trust/KotlinScriptProvider",
        "Viuleeenz/ghidra-llm-explainer",
        "Washi1337/ghidra-nativeaot",
        "weirdmachine64/GhidraGPT",
        "westfox-5/GhidraMetrics",
        "XboxDev/ghidra-xbe",
        "XYFC128/GhidraLookup",
        "yetmorecode/ghidra-lx-loader",
        "zeroKilo/C64LoaderWV",
        "zeroKilo/N64LoaderWV",
        "zeroKilo/XEXLoaderWV",
        "Ziemas/ghidra_irx",
        "Zoxemik/GhidraRichPresence",
    ]

    def __init__(self, repo, token=None):
        auth = Auth.Token(token=token) if token else None
        self._gh = Github(auth=auth)
        self._repo = repo
        self._asset_name_suffix = ".zip"

    def _get_latest_release(self, repo: Repository) -> GitRelease:
        release = repo.get_latest_release()
        print(f"[+] Found release with title '{release.title}'")
        return release

    def _get_release_assets(self, release: GitRelease) -> list[GitReleaseAsset]:
        # Filter out the non-zip assets...
        assets = [
            asset
            for asset in release.assets
            if asset.name.endswith(self._asset_name_suffix)
        ]
        return assets

    def _download_asset(self, asset: GitReleaseAsset) -> bytes:
        r = requests.get(asset.browser_download_url)
        return r.content

    def _get_props_from_zip(self, content: bytes) -> dict:
        z = zipfile.ZipFile(io.BytesIO(content))
        props = parse_info(z)
        return props

    def _get_extension_version_from_asset(
        self, repo: Repository, release: GitRelease, asset: GitReleaseAsset
    ) -> Extension | None:
        print(f"[+] Processing asset '{asset.name}'")
        content = self._download_asset(asset)
        props = self._get_props_from_zip(content)
        # Parse extension info
        extension = Extension(
            name=props["name"],
            description=props["description"],
            author=props["author"],
            created_on=props["createdOn"],
            repository=repo.html_url,
        )
        # Add found version
        extension.add_version(
            ExtensionVersion(
                extension_version=release.tag_name,
                ghidra_version=props["version"],
                is_prerelease=release.prerelease,
                url=asset.browser_download_url,
                sha256=hashlib.sha256(content).hexdigest(),
            )
        )
        print(f"[+] Found version for Ghidra {props['version']}")
        return extension

    def list_extensions(self) -> list[Extension]:
        extensions = []
        repo = self._gh.get_repo(self._repo)
        release = self._get_latest_release(repo)
        assets = self._get_release_assets(release)
        for asset in assets:
            extensions.append(
                self._get_extension_version_from_asset(repo, release, asset)
            )
        if not extensions or len(extensions) == 0:
            print("[!] Could not locate a valid asset for this extension...")
        return extensions

    def name(self) -> str:
        return str(self)

    def __str__(self) -> str:
        return f"GithubSource@{self._repo}"

    @staticmethod
    def list_sources(github_token=None) -> Generator[Source]:
        for n in GithubSource.GH_SOURCES:
            yield GithubSource(n, github_token)
