"""Start a Rust app with an independent library and a replaceable CLI."""
import argparse
import re
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parents[1] / "templates" / "rust-app"
REV = "98a42a44e8260daa522c950fb3f2a79a62761b12"
URL = "https://github.com/getnodalia/foundation"
RESERVED = {"aux", "con", "nul", "prn", "build", "deps", "examples", "incremental", "target", "test"}


def project(name: str, documents: bool) -> dict[str, str]:
    if (len(name) > 48 or not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", name)
            or name in RESERVED or re.fullmatch(r"(?:com|lpt)[0-9]", name)):
        raise ValueError("use a short lowercase Cargo name such as mapa or mapa-local")
    # The binary can keep the product name even when it contains hyphens.
    # Consumers use the stable app_core alias regardless of the package name.
    modules = ("codepage", "docpath") if documents else ()
    dependencies = "".join(
        f'nodalia-{module} = {{ git = "{URL}", rev = "{REV}", version = "=1.0.0" }}\n'
        for module in modules
    )
    core_dependencies = "".join(f"nodalia-{module}.workspace = true\n" for module in modules)
    settings = """version.workspace = true
edition.workspace = true
rust-version.workspace = true
publish = false

[lints]
workspace = true
"""
    example = "documents" if documents else "text"
    return {
        ".gitignore": "/target/\n",
        "Cargo.toml": f"""[workspace]
resolver = "3"
members = ["crates/core", "apps/cli"]

[workspace.package]
version = "0.1.0"
edition = "2024"
rust-version = "1.95"

[workspace.lints.rust]
unsafe_code = "forbid"

[workspace.dependencies]
app-core = {{ package = "{name}-core", path = "crates/core" }}
{dependencies}""",
        "apps/cli/Cargo.toml": f'[package]\nname = "{name}"\n{settings}\n[dependencies]\napp-core.workspace = true\n',
        "crates/core/Cargo.toml": f'[package]\nname = "{name}-core"\n{settings}' + (
            f"\n[dependencies]\n{core_dependencies}" if core_dependencies else ""
        ),
        "apps/cli/tests/cli.rs": (TEMPLATES / "cli.rs").read_text(encoding="utf-8").replace("@binary@", name),
        "apps/cli/src/main.rs": (TEMPLATES / "main.rs").read_text(encoding="utf-8"),
        "crates/core/src/lib.rs": (TEMPLATES / f"{example}.rs").read_text(encoding="utf-8"),
    }


def create(name: str, documents: bool = False) -> None:
    # Validate the entire unmodified argument before using it as a single child name.
    files = project(name, documents)
    destination = Path.cwd() / name
    destination.mkdir(mode=0o700)
    for path, content in files.items():
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("x", encoding="utf-8", newline="\n") as out:
            out.write(content)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="new folder in the current directory, e.g. mapa")
    parser.add_argument("--documents", action="store_true", help="inspect Windows-1252 link lists")
    args = parser.parse_args()
    try:
        create(args.name, args.documents)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Created {args.name}. Run cargo test --workspace in the new directory.")


if __name__ == "__main__":
    main()
