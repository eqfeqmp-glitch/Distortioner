# Distortioner Desktop

A local Windows desktop tool for content-aware image distortion, inspired by the processing approach in [graynk/Distortioner](https://github.com/graynk/Distortioner). This is an independent desktop adaptation, not an official release of the original Telegram bot.

## Features

- Drag-and-drop image opening (TkinterDnD2) and a file picker
- PNG, JPG/JPEG, WebP, BMP and TIFF input
- Distortion intensity slider (0–90%, default 50%)
- Side-by-side original and result previews
- Reset and export to PNG, JPEG, WebP or BMP
- Local processing; images are not uploaded

## Build the Windows executable

1. Open this repository's **Actions** tab.
2. Select **Build Windows executable** and choose **Run workflow**.
3. Wait for the workflow to finish successfully.
4. Open the run and download the `Distortioner-Windows-x64` artifact.
5. Extract the artifact ZIP and double-click `Distortioner.exe`.

Alternatively, on a Windows PC with Python 3.12 (64-bit) installed, extract this project and double-click `build_windows.bat`. It installs dependencies, runs the included tests, and creates `dist\Distortioner.exe`.

## Algorithm note

The original bot uses ImageMagick liquid-rescale. This desktop adaptation implements seam carving (content-aware seam removal), then restores the original canvas dimensions. It is not a freehand liquify brush and does not claim pixel-identical results to ImageMagick/liblqr. Zero intensity leaves the source pixels unchanged.

## Security and compatibility

The app processes images locally. The Windows executable is unsigned, so Windows SmartScreen may display an unknown-publisher warning. Only run software built from source you trust. The included workflow builds on a GitHub-hosted Windows runner.
