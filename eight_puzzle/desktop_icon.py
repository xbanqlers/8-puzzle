"""Put a double-clickable shortcut (with its own icon) on the Windows desktop.

Press "Create desktop icon" inside the game, or run `python eight_puzzle/desktop_icon.py`
once. The shortcut starts the game with pythonw.exe, so no console window opens.
Only the standard library is used: the .ico file is drawn and written here.
"""
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ICON_NAME = "puzzle.ico"
SHORTCUT_NAME = "8-Puzzle"
SIZES = (16, 32, 48, 64, 128, 256)
BACKGROUND = (30, 36, 48)
TILE_COLOR = (59, 130, 246)
BLANK_COLOR = (42, 49, 64)


def _round_rect(x, y, x0, y0, x1, y1, radius):
    """True when the point lies inside the rounded rectangle."""
    if not (x0 <= x < x1 and y0 <= y < y1):
        return False
    cx = min(max(x, x0 + radius), x1 - radius)
    cy = min(max(y, y0 + radius), y1 - radius)
    dx, dy = x - cx, y - cy
    return dx * dx + dy * dy <= radius * radius


def _draw(size, scale):
    """Paint the icon at `size * scale` pixels and average it back down (smooth edges)."""
    big = size * scale
    pixels = bytearray(big * big * 4)
    radius = big * 0.18
    margin = big * 0.115
    gap = big * 0.038
    cell = (big - 2 * margin - 2 * gap) / 3

    def paint(x, y, rgb):
        offset = (y * big + x) * 4
        pixels[offset:offset + 3] = bytes(rgb)
        pixels[offset + 3] = 255

    for y in range(big):
        for x in range(big):
            if not _round_rect(x + 0.5, y + 0.5, 0, 0, big, big, radius):
                continue
            colour = BACKGROUND
            for row in range(3):
                for col in range(3):
                    x0 = margin + col * (cell + gap)
                    y0 = margin + row * (cell + gap)
                    if _round_rect(x + 0.5, y + 0.5, x0, y0, x0 + cell, y0 + cell, cell * 0.16):
                        colour = BLANK_COLOR if (row, col) == (2, 2) else TILE_COLOR
            paint(x, y, colour)
    return pixels, big


def _shrink(pixels, big, size, scale):
    """Box-filter the supersampled image down to `size` pixels (alpha-weighted)."""
    out = bytearray(size * size * 4)
    area = scale * scale
    for y in range(size):
        for x in range(size):
            red = green = blue = alpha = 0
            for sy in range(scale):
                base = (y * scale + sy) * big + x * scale
                for sx in range(scale):
                    offset = (base + sx) * 4
                    a = pixels[offset + 3]
                    red += pixels[offset] * a
                    green += pixels[offset + 1] * a
                    blue += pixels[offset + 2] * a
                    alpha += a
            offset = (y * size + x) * 4
            if alpha:
                out[offset] = red // alpha
                out[offset + 1] = green // alpha
                out[offset + 2] = blue // alpha
            out[offset + 3] = alpha // area
    return out


def _bitmap(data, size):
    """One .ico image entry: a 32-bit bottom-up DIB plus its (unused) AND mask."""
    header = struct.pack("<IiiHHIIiiII", 40, size, size * 2, 1, 32, 0, size * size * 4, 0, 0, 0, 0)
    rows = []
    for y in range(size - 1, -1, -1):  # DIB rows run bottom to top
        row = bytearray(size * 4)
        for x in range(size):
            offset = (y * size + x) * 4
            row[x * 4:x * 4 + 4] = bytes((data[offset + 2], data[offset + 1],
                                          data[offset], data[offset + 3]))  # BGRA
        rows.append(bytes(row))
    mask = bytes(((size + 31) // 32) * 4) * size
    return header + b"".join(rows) + mask


def write_icon(path):
    """Draw the icon in every size Windows asks for and save it as an .ico file."""
    images = []
    for size in SIZES:
        scale = 4 if size <= 64 else 2
        pixels, big = _draw(size, scale)
        images.append((size, _bitmap(_shrink(pixels, big, size, scale), size)))
    header = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    body = b""
    for size, blob in images:
        header += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(blob), offset)
        offset += len(blob)
        body += blob
    Path(path).write_bytes(header + body)
    return Path(path)


def _quote(path):
    """Single-quote a path for PowerShell."""
    return "'" + str(path).replace("'", "''") + "'"


def _pythonw():
    """pythonw.exe runs the game without opening a console window."""
    for name in ("pythonw.exe", "pyw.exe"):
        beside = Path(sys.executable).with_name(name)
        if beside.exists():
            return beside
        found = shutil.which(name)
        if found:
            return Path(found)
    return Path(sys.executable)  # last resort: a console window may flash


def create_shortcut():
    """Write the icon and create (or refresh) the desktop shortcut. Returns its path."""
    if sys.platform != "win32":
        raise RuntimeError("Desktop shortcuts can only be created on Windows.")
    root = Path(__file__).resolve().parent.parent
    entry = root / "main.pyw"
    if not entry.exists():
        entry = root / "main.py"
    icon = write_icon(root / ICON_NAME)

    script = "; ".join([
        "$ErrorActionPreference = 'Stop'",
        "$desktop = [Environment]::GetFolderPath('Desktop')",
        f"$path = Join-Path $desktop '{SHORTCUT_NAME}.lnk'",
        "$shell = New-Object -ComObject WScript.Shell",
        "$link = $shell.CreateShortcut($path)",
        f"$link.TargetPath = {_quote(_pythonw())}",
        f"$link.Arguments = '\"{entry}\"'",
        f"$link.WorkingDirectory = {_quote(root)}",
        f"$link.IconLocation = {_quote(icon)}",
        "$link.Description = '8-Puzzle: BFS vs A*'",
        "$link.Save()",
        "Write-Output $path",
    ])
    result = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "PowerShell could not create the shortcut.")
    return result.stdout.strip() or str(root / SHORTCUT_NAME)


if __name__ == "__main__":
    print(create_shortcut())
