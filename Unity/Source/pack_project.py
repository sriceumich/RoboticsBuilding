"""Pack the published Unity assets into a directly openable Unity Hub project."""
import argparse
import json
import gzip
import io
from pathlib import Path
import re
import tarfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from build_unity import MODULES, UNITY_VERSION, PACKAGE, SOURCE


def pack(package, output):
    root = "RoboticsBuilding/"
    scenes = ["Assets/FordRobotics/" + n + ".unity" for n in ("Showcase", "RoofHeight")]
    guids = {}
    with ZipFile(output, "w") as archive:
        def add(name, data):
            entry = ZipInfo(root + name)
            entry.compress_type = ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data)

        # Import only this kit. Preserve each GUID so scene and prefab links survive.
        # The pathname follows the file contents in each GUID folder. Decompress
        # once so reading those earlier members doesn't replay the gzip stream.
        with gzip.open(package, "rb") as compressed:
            contents = io.BytesIO(compressed.read())
        with tarfile.open(fileobj=contents, mode="r:") as source:
            for m in source:
                if not m.isfile() or not m.name.endswith("/pathname"):
                    continue
                guid = m.name.split("/")[0]
                name = source.extractfile(m).read().decode("utf-8")
                if (not re.fullmatch(r"[0-9a-f]{32}", guid) or
                    not re.fullmatch(r"Assets/FordRobotics(?:/[\w. -]+)*", name) or
                    any(p in (".", "..") for p in name.split("/"))):
                    raise ValueError((guid, name))
                guids[name] = guid
                meta = source.extractfile(guid + "/asset.meta").read()
                add(name + ".meta", meta)
                if b"folderAsset: yes" not in meta:
                    add(name, source.extractfile(guid + "/asset").read())
        add("Assets/Editor/OpenShowcase.cs", (SOURCE / "OpenShowcase.cs").read_bytes())
        add("ProjectSettings/ProjectVersion.txt", f"m_EditorVersion: {UNITY_VERSION}\n")
        add("Packages/manifest.json", json.dumps({"dependencies": {
            "com.unity.modules." + name: "1.0.0" for name in MODULES}}, indent=2) + "\n")
        settings = """%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!1045 &1
EditorBuildSettings:
  m_ObjectHideFlags: 0
  serializedVersion: 2
  m_Scenes:
"""
        for scene in scenes:
            settings += f"  - enabled: 1\n    path: {scene}\n    guid: {guids[scene]}\n"
        add("ProjectSettings/EditorBuildSettings.asset", settings + "  m_configObjects: {}\n")
        for name in ("LICENSE", "CITATION.cff"):
            add(name, (SOURCE.parent.parent / name).read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, default=SOURCE.parent / PACKAGE)
    parser.add_argument("--out", type=Path, default=SOURCE.parent / "RoboticsBuilding-Unity.zip")
    args = parser.parse_args()
    pack(args.package, args.out)
