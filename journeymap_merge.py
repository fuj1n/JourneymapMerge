import contextlib
import os
import shutil
import tempfile
import zipfile

def merge(original, overlay, do_waypoints=True):
    if not os.path.isdir(original):
        raise FileNotFoundError(original)

    if not os.path.isdir(overlay) and (not os.path.isfile(overlay) or not overlay.endswith(".zip")):
        raise FileNotFoundError(overlay)

    with contextlib.ExitStack() as stack:
        if not os.path.isdir(overlay):
            zip_ref = zipfile.ZipFile(original, "r")
            stack.enter_context(zip_ref)
            temp_dir = tempfile.TemporaryDirectory()
            stack.enter_context(temp_dir)
            zip_ref.extractall(temp_dir.name)
            original = temp_dir.name
            contents = os.listdir(original)
            if len(contents) == 1:
                original = os.path.join(original, contents[0])

        for root, dirs, files in os.walk(overlay):
            for file in files:
                overlay_file = os.path.join(root, file)
                rel_path = os.path.relpath(overlay_file, overlay)
                original_file = os.path.join(original, rel_path)
                os.makedirs(os.path.dirname(original_file), exist_ok=True)
                if file.endswith(".png"):
                    if not os.path.isfile(original_file):
                        shutil.copyfile(overlay_file, original_file)
                    else:
                        _merge_image(original_file, overlay_file)
                elif do_waypoints and file.endswith(".json"):
                    if not os.path.isfile(original_file):
                        shutil.copyfile(overlay_file, original_file)

def _merge_image(image, overlay):
    from PIL import Image

    with Image.open(image) as img, Image.open(overlay) as overlay_img:
        img = img.convert("RGBA")
        overlay_img = overlay_img.convert("RGBA")
        merged = Image.alpha_composite(img, overlay_img)
        merged.save(image)
