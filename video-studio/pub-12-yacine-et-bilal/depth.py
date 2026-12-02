import sys, numpy as np, onnxruntime as ort
from PIL import Image, ImageFilter
sess = ort.InferenceSession(sys.argv[1], providers=["CPUExecutionProvider"]); inp = sess.get_inputs()[0].name
src, out = sys.argv[2], sys.argv[3]
for i in range(1, 12):
    im = Image.open(f"{src}/s{i}.jpg").convert("RGB"); W, H = im.size
    w, h = 518, int(round(518 * H / W / 14)) * 14
    x = (np.asarray(im.resize((w, h), Image.BICUBIC), dtype=np.float32) / 255 - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    d = sess.run(None, {inp: x.transpose(2, 0, 1)[None].astype(np.float32)})[0].squeeze()
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    dm = Image.fromarray((d * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
    dm.save(f"{out}/d{i}.png"); print(i, im.size)
