"""Stage the native app's bundled assets.

The iOS app ships the same topo diagrams and the same icon artwork as the
website, copied rather than redrawn, so the two can't drift. Run via
`make app-data`; never hand-edit anything under app/AkaiwaGuide/Resources/.
"""
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOPO_SRC = os.path.join(ROOT, "docs", "topo")
TOPO_DST = os.path.join(ROOT, "app", "AkaiwaGuide", "Resources", "topo")
ICONSET = os.path.join(ROOT, "app", "AkaiwaGuide", "Assets.xcassets",
                       "AppIcon.appiconset")


def copy_topos():
    """Mirror docs/topo into the app bundle."""
    if not os.path.isdir(TOPO_SRC):
        sys.exit(f"missing {TOPO_SRC} — run `make topos` first")
    if os.path.isdir(TOPO_DST):
        shutil.rmtree(TOPO_DST)
    shutil.copytree(TOPO_SRC, TOPO_DST)
    files = os.listdir(TOPO_DST)
    kb = sum(os.path.getsize(os.path.join(TOPO_DST, f)) for f in files) // 1024
    print(f"app topos: {TOPO_DST} ({len(files)} files, {kb} KB)")


def make_app_icon():
    """Render the PWA icon artwork at 1024px, which is what the App Store wants.

    Drawn at full size rather than upscaled from docs/icons/icon-512.png, so
    the route line stays crisp. iOS 18+ takes a single 1024 image and derives
    every other size itself.
    """
    import pwa
    os.makedirs(ICONSET, exist_ok=True)
    pwa.make_icons(ICONSET, sizes=(1024,))
    src = os.path.join(ICONSET, "icon-1024.png")
    dst = os.path.join(ICONSET, "AppIcon.png")
    os.replace(src, dst)
    print(f"app icon: {dst} (1024x1024)")


if __name__ == "__main__":
    sys.path.insert(0, os.path.join(ROOT, "src"))
    copy_topos()
    make_app_icon()
