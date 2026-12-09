"""Distortioner Desktop - local content-aware image distortion."""
from __future__ import annotations
import os, threading, tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageOps
import numpy as np

APP_NAME = 'Distortioner Desktop'
SUPPORTED = ('.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tif', '.tiff')

def _energy(rgb: np.ndarray) -> np.ndarray:
    a = rgb.astype(np.float32)
    gray = 0.299*a[:,:,0] + 0.587*a[:,:,1] + 0.114*a[:,:,2]
    gy, gx = np.gradient(gray)
    return np.abs(gx) + np.abs(gy) + 1e-3

def _remove_vertical_seams(rgb: np.ndarray, count: int) -> np.ndarray:
    out = rgb
    for _ in range(min(count, max(0, out.shape[1]-2))):
        e = _energy(out)
        h, w = e.shape
        cost = e.copy()
        back = np.zeros((h, w), dtype=np.int8)
        for y in range(1, h):
            prev = cost[y-1]
            left = np.r_[np.inf, prev[:-1]]
            right = np.r_[prev[1:], np.inf]
            choices = np.vstack((left, prev, right))
            idx = np.argmin(choices, axis=0)
            cost[y] += choices[idx, np.arange(w)]
            back[y] = idx.astype(np.int8) - 1
        seam = np.empty(h, dtype=np.int32)
        seam[-1] = int(np.argmin(cost[-1]))
        for y in range(h-1, 0, -1):
            seam[y-1] = np.clip(seam[y] + back[y, seam[y]], 0, w-1)
        mask = np.ones((h, w), dtype=bool)
        mask[np.arange(h), seam] = False
        out = out[mask].reshape(h, w-1, 3)
    return out

def content_aware_distort(image: Image.Image, intensity: int = 50, max_side: int = 512) -> Image.Image:
    """Shrink content-aware by intensity%, then restore original canvas size.

    This recreates the source bot's key operation (liquid-rescale down, then
    enlarge) using a local seam-carving implementation where ImageMagick's
    optional liblqr dependency is unavailable.
    """
    intensity = max(0, min(90, int(intensity)))
    image = ImageOps.exif_transpose(image).convert('RGB')
    original_size = image.size
    # A zero setting is a true no-op: do not downsample large originals.
    if intensity == 0:
        return image.copy()
    image.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    arr = np.asarray(image, dtype=np.uint8).copy()
    if intensity:
        # Match the source's 50% liquid-rescale at the default intensity.
        ratio = 1.0 - intensity / 100.0
        target_w = max(2, int(arr.shape[1] * ratio))
        target_h = max(2, int(arr.shape[0] * ratio))
        # Alternate vertical and horizontal seam removal to preserve aspect ratio.
        while arr.shape[1] > target_w or arr.shape[0] > target_h:
            if arr.shape[1] > target_w:
                n = min(2, arr.shape[1] - target_w)
                arr = _remove_vertical_seams(arr, n)
            if arr.shape[0] > target_h:
                n = min(2, arr.shape[0] - target_h)
                arr = np.transpose(_remove_vertical_seams(np.transpose(arr, (1,0,2)), n), (1,0,2))
    result = Image.fromarray(arr, 'RGB').resize(image.size, Image.Resampling.LANCZOS)
    if original_size != image.size:
        result = result.resize(original_size, Image.Resampling.LANCZOS)
    return result

class App:
    def __init__(self, root):
        self.root = root
        root.title(APP_NAME); root.geometry('1100x720'); root.minsize(850, 560)
        self.original = None; self.result = None; self.path = None; self.preview_refs = []
        self.intensity = tk.IntVar(value=50)
        self._build()
        try:
            from tkinterdnd2 import DND_FILES, TkinterDnD
            # Drag/drop is enabled when optional tkinterdnd2 is installed.
            self.drop_label.drop_target_register(DND_FILES)
            self.drop_label.dnd_bind('<<Drop>>', self._drop)
            self.drop_enabled = True
        except Exception:
            self.drop_enabled = False
            self.drop_label.configure(text='OPEN AN IMAGE\n\nUse “Open image” below\n\nDrag & drop is enabled in builds with TkinterDnD installed.')

    def _build(self):
        self.root.configure(bg='#17191f')
        style = ttk.Style(); style.theme_use('clam')
        style.configure('TFrame', background='#17191f'); style.configure('TLabel', background='#17191f', foreground='#e8eaf0')
        style.configure('Title.TLabel', font=('Segoe UI', 19, 'bold'), foreground='#ffffff')
        style.configure('TButton', padding=8)
        top = ttk.Frame(self.root, padding=(18,14)); top.pack(fill='x')
        ttk.Label(top, text='DISTORTIONER', style='Title.TLabel').pack(side='left')
        ttk.Label(top, text='CONTENT-AWARE IMAGE DISTORTION', foreground='#9ba3b4').pack(side='left', padx=14, pady=(8,0))
        body = ttk.Frame(self.root, padding=(18,4,18,14)); body.pack(fill='both', expand=True)
        body.columnconfigure(0, weight=1); body.columnconfigure(1, weight=1); body.rowconfigure(0, weight=1)
        self.left = tk.Label(body, text='ORIGINAL', bg='#222630', fg='#aeb6c6', font=('Segoe UI',10,'bold'))
        self.right = tk.Label(body, text='DISTORTED PREVIEW', bg='#222630', fg='#aeb6c6', font=('Segoe UI',10,'bold'))
        self.left.grid(row=0,column=0,sticky='nsew',padx=(0,6)); self.right.grid(row=0,column=1,sticky='nsew',padx=(6,0))
        controls = ttk.Frame(self.root, padding=(18,8,18,16)); controls.pack(fill='x')
        self.drop_label = tk.Label(controls, text='DROP AN IMAGE HERE', bg='#252a35', fg='#dfe4ef', height=2, font=('Segoe UI',10,'bold'))
        self.drop_label.pack(fill='x', pady=(0,10))
        row = ttk.Frame(controls); row.pack(fill='x')
        ttk.Button(row,text='Open image',command=self.open_image).pack(side='left')
        ttk.Label(row,text='Distortion intensity').pack(side='left',padx=(22,8))
        self.slider = ttk.Scale(row,from_=0,to=90,variable=self.intensity,command=self._slider_changed,length=220)
        self.slider.pack(side='left')
        self.value_label = ttk.Label(row,text='50%'); self.value_label.pack(side='left',padx=8)
        self.apply_btn = ttk.Button(row,text='Apply distortion',command=self.apply); self.apply_btn.pack(side='left',padx=(18,6))
        ttk.Button(row,text='Reset',command=self.reset).pack(side='left',padx=4)
        self.save_btn = ttk.Button(row,text='Save result',command=self.save,state='disabled'); self.save_btn.pack(side='right')
        self.status = ttk.Label(controls,text='Ready. Open an image to begin.',foreground='#9ba3b4'); self.status.pack(anchor='w',pady=(9,0))

    def _slider_changed(self, *_): self.value_label.configure(text=f'{int(self.intensity.get())}%')
    def _drop(self, event):
        files = self.root.tk.splitlist(event.data)
        if files: self.load(files[0])
    def open_image(self):
        p = filedialog.askopenfilename(filetypes=[('Images','*.png *.jpg *.jpeg *.webp *.bmp *.tif *.tiff'),('All files','*.*')])
        if p: self.load(p)
    def load(self, path):
        try:
            im = Image.open(path); im.load(); self.original = ImageOps.exif_transpose(im).copy(); self.path = path; self.result = None
            self._show(self.left,self.original); self.right.configure(image='',text='DISTORTED PREVIEW'); self.save_btn.configure(state='disabled')
            self.status.configure(text=f'Loaded: {os.path.basename(path)}  •  {self.original.width} × {self.original.height}')
        except Exception as e: messagebox.showerror('Could not open image',str(e))
    def _show(self, label, image):
        preview = image.copy()
        preview.thumbnail((520, 450), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(preview)
        # Keep one reference per preview pane; avoid retaining every old preview.
        label.image = photo
        label.configure(image=photo, text='')
    def apply(self):
        if self.original is None: messagebox.showinfo('No image','Open an image first.'); return
        self.apply_btn.configure(state='disabled'); self.status.configure(text='Processing image…'); value = int(self.intensity.get()); source = self.original.copy()
        def work():
            try: result = content_aware_distort(source,value)
            except Exception as e: result = e
            self.root.after(0,lambda:self._finish(result))
        threading.Thread(target=work,daemon=True).start()
    def _finish(self,result):
        self.apply_btn.configure(state='normal')
        if isinstance(result,Exception): messagebox.showerror('Processing failed',str(result)); self.status.configure(text='Processing failed.'); return
        self.result=result; self._show(self.right,result); self.save_btn.configure(state='normal'); self.status.configure(text=f'Done • {result.width} × {result.height} • {int(self.intensity.get())}% content-aware reduction')
    def reset(self):
        if self.original is None: return
        self.result=None; self._show(self.right,self.original); self.save_btn.configure(state='disabled'); self.status.configure(text='Preview reset to original.')
    def save(self):
        if self.result is None: return
        base=os.path.splitext(os.path.basename(self.path or 'distorted'))[0]+'_distorted.png'
        p=filedialog.asksaveasfilename(defaultextension='.png',initialfile=base,filetypes=[('PNG','*.png'),('JPEG','*.jpg'),('WebP','*.webp'),('BMP','*.bmp')])
        if not p: return
        try:
            im=self.result
            if p.lower().endswith(('.jpg','.jpeg')): im=im.convert('RGB')
            im.save(p); self.status.configure(text=f'Saved: {p}')
        except Exception as e: messagebox.showerror('Could not save image',str(e))

def main():
    # TkinterDnD.Tk() installs the Tcl/Tk drag-and-drop extension. A plain
    # tk.Tk() root cannot reliably accept drop_target_register() calls.
    try:
        from tkinterdnd2 import TkinterDnD
        root = TkinterDnD.Tk()
    except Exception:
        root = tk.Tk()
    App(root)
    root.mainloop()

if __name__ == '__main__':
    main()
