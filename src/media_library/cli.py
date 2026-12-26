"""Command-line interface for the media library manager."""

import argparse
import sys
from pathlib import Path

from media_library.catalog import Catalog
from media_library.exceptions import MediaLibraryError
from media_library.models.tag import Tag
from media_library.scanner import MediaScanner
from media_library.storage.json_storage import JsonStorage

DEFAULT_DB = Path.home() / ".media_library.json"


def _get_storage(path: str | None) -> JsonStorage:
    return JsonStorage(path or str(DEFAULT_DB))


def _print_media(media) -> None:
    tags = ", ".join(sorted(t.name for t in media.tags)) or "-"
    size_kb = media.size / 1024
    print(
        f"  [{media.get_media_type()}] {media.name}  ({size_kb:.1f} KB)  tags: {tags}"
    )


def cmd_scan(args: argparse.Namespace) -> None:
    scanner = MediaScanner()
    storage = _get_storage(args.db)
    catalog = storage.load()

    found = scanner.scan(args.folder)
    added = 0
    for media in found:
        try:
            catalog.add(media)
            added += 1
        except MediaLibraryError:
            pass  # already exists

    storage.save(catalog)
    print(f"Scanned {len(found)} files, added {added} new.")


def cmd_list(args: argparse.Namespace) -> None:
    storage = _get_storage(args.db)
    catalog = storage.load()

    items = catalog.all()
    if args.type:
        items = catalog.filter_by_type(args.type)
    if args.tag:
        items = catalog.filter_by_tag(Tag(args.tag))
    if args.query:
        items = catalog.search(args.query)

    if not items:
        print("No media found.")
        return

    for media in items:
        _print_media(media)


def cmd_tag(args: argparse.Namespace) -> None:
    storage = _get_storage(args.db)
    catalog = storage.load()
    try:
        catalog.add_tag(args.file_path, Tag(args.tag))
    except MediaLibraryError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    storage.save(catalog)
    print(f"Tagged {args.file_path} with '{args.tag}'.")


def cmd_remove(args: argparse.Namespace) -> None:
    storage = _get_storage(args.db)
    catalog = storage.load()
    try:
        catalog.remove(args.file_path)
    except MediaLibraryError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    storage.save(catalog)
    print(f"Removed {args.file_path}.")


def cmd_stats(args: argparse.Namespace) -> None:
    storage = _get_storage(args.db)
    catalog = storage.load()
    s = catalog.stats()
    print(f"Total files: {s['total']}")
    print(f"  Audio:     {s['audio']}")
    print(f"  Video:     {s['video']}")
    print(f"Total size:  {s['total_size_bytes'] / (1024 * 1024):.2f} MB")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="media-library",
        description="Manage a catalog of audio and video files.",
    )
    parser.add_argument("--db", help="Path to the catalog JSON file")

    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="Scan a folder for media files")
    p_scan.add_argument("folder")
    p_scan.set_defaults(func=cmd_scan)

    p_list = sub.add_parser("list", help="List media files")
    p_list.add_argument("--type", choices=["audio", "video"])
    p_list.add_argument("--tag")
    p_list.add_argument("--query")
    p_list.set_defaults(func=cmd_list)

    p_tag = sub.add_parser("tag", help="Add a tag to a file")
    p_tag.add_argument("file_path")
    p_tag.add_argument("tag")
    p_tag.set_defaults(func=cmd_tag)

    p_remove = sub.add_parser("remove", help="Remove a file from the catalog")
    p_remove.add_argument("file_path")
    p_remove.set_defaults(func=cmd_remove)

    p_stats = sub.add_parser("stats", help="Show catalog statistics")
    p_stats.set_defaults(func=cmd_stats)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
    except MediaLibraryError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
