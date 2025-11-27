# Digital Image Processing — Lab 7

This project provides a simple GUI to capture webcam frames, convert them to a binary (monochrome) image, detect objects, compare them to digit etalons, and optionally save screenshots and video.

Files
- `app.py`: Main GUI application (Tkinter). Opens webcam, shows RGB and processed monochrome image, and writes video/screens if enabled.
- `utils.py`: Image processing functions used by `app.py` (conversion, edge removal, object detection, comparison against etalons, and annotation).
- `etalons/`: Folder expected to contain `0.bmp`–`9.bmp` image templates used for matching.
- `screens/`: Output folder where cropped object screenshots are saved (when enabled).
- `videos/`: Output folder where recorded video is saved (when enabled).

Requirements
- Python 3.8+ (project was run with Python 3.10 in this workspace)
- Packages:
  - `opencv-python` (cv2)
  - `Pillow` (PIL)
  - `numpy`
  - `scikit-image` (for SSIM)

Quick install (Windows PowerShell):

```powershell
python -m pip install --upgrade pip
pip install opencv-python Pillow numpy scikit-image
```

Run the app
- From project `code` folder run:

```powershell
python app.py
```

GUI notes
- Key fields of GUI:
  - `Поріг яскравості(0...255)`: luminosity threshold used for binarization (default `70`).
  - `Поріг корисних пікселів(>=0)`: minimum area (in pixels) for detected components to be considered objects (default `500`).
  - `Довжина запису(c)`: maximum video length in seconds (default `60`).
  - `Почати відео` / `Зупинити відео`: Start/stop capture.
- By default, saving flags are disabled. To enable saving:
  - Open `app.py` and change the variables near the top:

```python
is_saving_screens = True   # save detected object images into `screens/`
is_saving_video = True     # record video into `videos/`
```

- The code saves object screenshots using timestamped filenames in `screens/` and saves video as MP4 in `videos/` when enabled.

Etalon images
- The program expects 10 etalon images: `etalons/0.bmp` ... `etalons/9.bmp`.
- Etalons should be single-channel images (or any standard BMP) that match the resized cropped objects (the code resizes cropped components to 30x40 for comparison).