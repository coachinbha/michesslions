import re
import shutil
from pathlib import Path


IMAGE_FILENAME = re.compile(r"site\d+\.jpe?g")
IMAGE_REFERENCE = re.compile(
    r"(?<![\w])(?<!images/)(site\d+\.jpe?g)\b",
    re.IGNORECASE,
)


def main():
    root = Path(__file__).resolve().parent
    images_dir = root / "images"
    image_files = sorted(
        (
            path
            for path in root.iterdir()
            if path.is_file() and IMAGE_FILENAME.fullmatch(path.name)
        ),
        key=lambda path: path.name,
    )

    conflicts = [images_dir / path.name for path in image_files if (images_dir / path.name).exists()]
    if conflicts:
        conflict_names = ", ".join(str(path) for path in conflicts)
        raise FileExistsError(f"Refusing to overwrite existing image files: {conflict_names}")

    images_dir.mkdir(exist_ok=True)
    for image_path in image_files:
        shutil.move(str(image_path), str(images_dir / image_path.name))

    updated_files = 0
    for html_path in root.glob("*.html"):
        with html_path.open("r", encoding="utf-8", newline="") as html_file:
            content = html_file.read()

        updated_content = IMAGE_REFERENCE.sub(r"images/\1", content)
        if updated_content != content:
            with html_path.open("w", encoding="utf-8", newline="") as html_file:
                html_file.write(updated_content)
            updated_files += 1

    print(f"Moved {len(image_files)} image(s) and updated {updated_files} HTML file(s).")


if __name__ == "__main__":
    main()
