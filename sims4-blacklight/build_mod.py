"""Build a .ts4script archive; deploy only when explicitly requested."""

import argparse
import os
import py_compile
import shutil
import sys
import tempfile
import zipfile


HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_DIR = os.path.join(HERE, "src")
OUT_ARCHIVE = os.path.join(HERE, "dist", "SUPRANODE00_BlacklightPoster.ts4script")
DEFAULT_MODS_DIR = os.path.join(
    os.path.expanduser("~"),
    "Documents",
    "Electronic Arts",
    "The Sims 4",
    "Mods",
)


def build_and_deploy(deploy=False, mods_dir=DEFAULT_MODS_DIR):
    python_files = sorted(
        os.path.join(root, filename)
        for root, _, files in os.walk(SOURCE_DIR)
        for filename in files
        if filename.endswith(".py")
    )
    if not python_files:
        raise RuntimeError("No Python source files found in {}".format(SOURCE_DIR))

    os.makedirs(os.path.dirname(OUT_ARCHIVE), exist_ok=True)
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_archive = os.path.join(temp_dir, os.path.basename(OUT_ARCHIVE))
        with zipfile.ZipFile(
            temp_archive, "w", compression=zipfile.ZIP_DEFLATED
        ) as archive:
            for source in python_files:
                relative_path = os.path.relpath(source, SOURCE_DIR)
                archive.write(source, arcname=relative_path)
                if sys.version_info[:2] == (3, 7):
                    compiled_path = os.path.join(temp_dir, relative_path + "c")
                    os.makedirs(os.path.dirname(compiled_path), exist_ok=True)
                    py_compile.compile(
                        source,
                        cfile=compiled_path,
                        doraise=True,
                        optimize=0,
                    )
                    archive.write(
                        compiled_path,
                        arcname=relative_path + "c",
                    )

        with zipfile.ZipFile(temp_archive, "r") as archive:
            bad_file = archive.testzip()
            if bad_file:
                raise RuntimeError("Corrupt archive entry: {}".format(bad_file))
            print("Verified archive contents:")
            for entry in archive.namelist():
                print("  - {}".format(entry))

        shutil.move(temp_archive, OUT_ARCHIVE)

    print("Built: {}".format(OUT_ARCHIVE))
    if not deploy:
        print("Not installed. Pass --deploy to copy into the Sims 4 Mods folder.")
        return OUT_ARCHIVE

    if not os.path.isdir(mods_dir):
        raise FileNotFoundError(
            "Mods folder not found: {}. Create it or pass --mods-dir.".format(
                mods_dir
            )
        )
    destination = os.path.join(mods_dir, os.path.basename(OUT_ARCHIVE))
    shutil.copy2(OUT_ARCHIVE, destination)
    print("Deployed to: {}".format(destination))
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--deploy",
        action="store_true",
        help="Copy the verified archive into the configured Mods folder.",
    )
    parser.add_argument(
        "--mods-dir",
        default=DEFAULT_MODS_DIR,
        help="Override the Mods directory when using --deploy.",
    )
    args = parser.parse_args()
    build_and_deploy(deploy=args.deploy, mods_dir=args.mods_dir)
