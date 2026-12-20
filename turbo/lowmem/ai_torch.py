# AI frame tools on CUDA (PyTorch) - replaces the ncnn/Vulkan builds that crash (VK_ERROR_DEVICE_LOST) on the PC.
# Runs inside its own venv (tools\aienv, Python 3.12 + torch cu124), started by fast_post.py.
#   python ai_torch.py check                    -> prints device, downloads weights; exit 0 if CUDA works
#   python ai_torch.py rife <job.json>          -> {"pairs": [[key0, key1, out], ...]}  writes the t=0.5 in-between
#   python ai_torch.py up   <job.json>          -> {"W": w, "H": h, "items": [[in, out], ...]}  Real-ESRGAN x4 -> exact WxH
# Every output is validated; exit 3 = output looked wrong (garbage/black) -> fast_post falls back, nothing is trusted.
#
# Third-party code embedded below:
#   RIFE IFNet v4.6 + warp: from vs-rife (https://github.com/HolyWu/vs-rife), MIT License, Copyright (c) 2021 HolyWu;
#     model by hzwer/Practical-RIFE (MIT). Weights: vs-rife release "flownet_v4.6.pkl".
#   SRVGGNetCompact: from Real-ESRGAN (https://github.com/xinntao/Real-ESRGAN), BSD-3-Clause, Copyright (c) 2021 Xintao Wang.
#     Weights: Real-ESRGAN release v0.2.5.0 "realesr-animevideov3.pth".
import os, sys, json, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
import torch
import torch.nn as nn
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.environ.get('TURBO_TOOLS') or os.path.join(os.path.dirname(os.path.dirname(HERE)), 'tools')
WDIR = os.path.join(TOOLS, 'torch')
W_URL = {'rife': 'https://github.com/HolyWu/vs-rife/releases/download/model/flownet_v4.6.pkl',
         'anime': 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-animevideov3.pth',
         'general': 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth'}
UP_MODEL = os.environ.get('AI_UP_MODEL', 'general')            # general = keeps real textures; anime = flatter/cleaner
UP_CONV = {'anime': 16, 'general': 32}
DEV = torch.device('cuda' if torch.cuda.is_available() and os.environ.get('AI_CPU') != '1' else 'cpu')
HALF = DEV.type == 'cuda' and os.environ.get('AI_FP32') != '1'
DT = torch.float16 if HALF else torch.float32
# validation thresholds (on 1/8-size grey thumbnails, 0..1 values)
MIN_MID_SIM = float(os.environ.get('AI_MIN_MID_SIM', '0.55'))   # in-between vs average of its two keys
MIN_UP_PSNR = float(os.environ.get('AI_MIN_UP_PSNR', '27'))     # upscaled-then-shrunk vs source


def log(*a): print(time.strftime('%H:%M:%S'), '[ai]', *a, flush=True)


def weights(k):
    os.makedirs(WDIR, exist_ok=True); p = os.path.join(WDIR, os.path.basename(W_URL[k]))
    if not os.path.exists(p) or os.path.getsize(p) < 100000:
        log('downloading', W_URL[k]); urllib.request.urlretrieve(W_URL[k], p + '.part'); os.replace(p + '.part', p)
    return p


# ---------------------------------------------------------------- RIFE v4.6 (vs-rife, MIT)
def warp(tenInput, tenFlow, tenFlow_div, backwarp_tenGrid):
    dtype = tenInput.dtype
    tenInput = tenInput.to(torch.float); tenFlow = tenFlow.to(torch.float)
    tenFlow = torch.cat([tenFlow[:, 0:1] / tenFlow_div[0], tenFlow[:, 1:2] / tenFlow_div[1]], 1)
    g = (backwarp_tenGrid + tenFlow).permute(0, 2, 3, 1)
    return F.grid_sample(input=tenInput, grid=g, mode='bilinear', padding_mode='border', align_corners=True).to(dtype)


def conv(i, o, k=3, s=1, p=1, d=1):
    return nn.Sequential(nn.Conv2d(i, o, kernel_size=k, stride=s, padding=p, dilation=d, bias=True), nn.LeakyReLU(0.2, True))


class ResConv(nn.Module):
    def __init__(self, c, dilation=1):
        super().__init__()
        self.conv = nn.Conv2d(c, c, 3, 1, dilation, dilation=dilation, groups=1)
        self.beta = nn.Parameter(torch.ones((1, c, 1, 1)), requires_grad=True)
        self.relu = nn.LeakyReLU(0.2, True)

    def forward(self, x): return self.relu(self.conv(x) * self.beta + x)


class IFBlock(nn.Module):
    def __init__(self, in_planes, c=64):
        super().__init__()
        self.conv0 = nn.Sequential(conv(in_planes, c // 2, 3, 2, 1), conv(c // 2, c, 3, 2, 1))
        self.convblock = nn.Sequential(*[ResConv(c) for _ in range(8)])
        self.lastconv = nn.Sequential(nn.ConvTranspose2d(c, 4 * 6, 4, 2, 1), nn.PixelShuffle(2))

    def forward(self, x, flow=None, scale=1):
        x = F.interpolate(x, scale_factor=1.0 / scale, mode='bilinear')
        if flow is not None:
            flow = F.interpolate(flow, scale_factor=1.0 / scale, mode='bilinear') / scale
            x = torch.cat((x, flow), 1)
        tmp = self.lastconv(self.convblock(self.conv0(x)))
        tmp = F.interpolate(tmp, scale_factor=scale, mode='bilinear')
        return tmp[:, :4] * scale, tmp[:, 4:5]


class IFNet(nn.Module):
    def __init__(self, scale=1):
        super().__init__()
        self.block0 = IFBlock(7, c=192); self.block1 = IFBlock(12, c=128)
        self.block2 = IFBlock(12, c=96); self.block3 = IFBlock(12, c=64)
        self.scale_list = [8 / scale, 4 / scale, 2 / scale, 1 / scale]

    def forward(self, img0, img1, timestep, tenFlow_div, backwarp_tenGrid):
        img0 = img0.clamp(0.0, 1.0); img1 = img1.clamp(0.0, 1.0)
        wi0, wi1, flow, mask = img0, img1, None, None
        for i, blk in enumerate([self.block0, self.block1, self.block2, self.block3]):
            if flow is None:
                flow, mask = blk(torch.cat((img0, img1, timestep), 1), None, scale=self.scale_list[i])
            else:
                f0, m0 = blk(torch.cat((wi0, wi1, timestep, mask), 1), flow, scale=self.scale_list[i])
                flow = flow + f0; mask = mask + m0
            wi0 = warp(img0, flow[:, :2], tenFlow_div, backwarp_tenGrid)
            wi1 = warp(img1, flow[:, 2:4], tenFlow_div, backwarp_tenGrid)
        m = torch.sigmoid(mask)
        return wi0 * m + wi1 * (1 - m)


# ---------------------------------------------------------------- Real-ESRGAN SRVGGNetCompact (BSD-3)
class SRVGGNetCompact(nn.Module):
    def __init__(self, num_in_ch=3, num_out_ch=3, num_feat=64, num_conv=16, upscale=4):
        super().__init__()
        self.upscale = upscale
        self.body = nn.ModuleList([nn.Conv2d(num_in_ch, num_feat, 3, 1, 1), nn.PReLU(num_parameters=num_feat)])
        for _ in range(num_conv):
            self.body.append(nn.Conv2d(num_feat, num_feat, 3, 1, 1)); self.body.append(nn.PReLU(num_parameters=num_feat))
        self.body.append(nn.Conv2d(num_feat, num_out_ch * upscale * upscale, 3, 1, 1))
        self.upsampler = nn.PixelShuffle(upscale)

    def forward(self, x):
        out = x
        for m in self.body: out = m(out)
        out = self.upsampler(out)
        return out + F.interpolate(x, scale_factor=self.upscale, mode='nearest')


# ---------------------------------------------------------------- io + checks
def load(p):
    im = Image.open(p)
    if im.mode in ('RGBA', 'LA', 'P'): im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, (0, 0, 0, 255)); im = Image.alpha_composite(bg, im)
    a = np.asarray(im.convert('RGB') if im.mode != 'RGB' else im)
    if a.dtype == np.uint16: a = (a / 257).astype(np.uint8)
    return torch.from_numpy(np.array(a, copy=True)).permute(2, 0, 1).unsqueeze(0)          # 1x3xHxW uint8 (cpu)


def save(t, p):
    a = (t.clamp(0, 1) * 255.0 + 0.5).to(torch.uint8)[0].permute(1, 2, 0).cpu().numpy()
    tmp = p + '.tmp.png'; Image.fromarray(a).save(tmp, compress_level=1); os.replace(tmp, p)


def gpu(t): return (t.to(DEV, non_blocking=True).to(DT) / 255.0)


def thumb(x, h=None):
    """grey 1/8 thumbnail (or to height h) for cheap structural checks"""
    g = (x.float() * torch.tensor([.299, .587, .114], device=x.device).view(1, 3, 1, 1)).sum(1, keepdim=True)
    size = (h, int(round(x.shape[3] * h / x.shape[2]))) if h else (max(8, x.shape[2] // 8), max(8, x.shape[3] // 8))
    return F.interpolate(g, size=size, mode='area')


def ssim(a, b):
    """global-window SSIM on 7x7 local stats (thumbnails); 1 = identical, garbage streaks drop to ~0-0.3"""
    c1, c2 = 0.01 ** 2, 0.03 ** 2
    mu_a = F.avg_pool2d(a, 7, 1, 3, count_include_pad=False); mu_b = F.avg_pool2d(b, 7, 1, 3, count_include_pad=False)
    va = F.avg_pool2d(a * a, 7, 1, 3, count_include_pad=False) - mu_a ** 2
    vb = F.avg_pool2d(b * b, 7, 1, 3, count_include_pad=False) - mu_b ** 2
    cov = F.avg_pool2d(a * b, 7, 1, 3, count_include_pad=False) - mu_a * mu_b
    s = ((2 * mu_a * mu_b + c1) * (2 * cov + c2)) / ((mu_a ** 2 + mu_b ** 2 + c1) * (va + vb + c2))
    return float(s.mean())


def psnr(a, b):
    m = float(((a - b) ** 2).mean()); return 99.0 if m < 1e-10 else 10 * np.log10(1.0 / m)


# ---------------------------------------------------------------- jobs
@torch.inference_mode()
def do_rife(job):
    pairs = job['pairs']
    if not pairs: return 0
    net = IFNet()
    sd = torch.load(weights('rife'), map_location='cpu', weights_only=True)
    sd = {k.replace('module.', ''): v for k, v in sd.items() if 'module.' in k} or sd
    miss = net.load_state_dict(sd, strict=False)
    if miss.missing_keys: raise SystemExit('RIFE weights do not match the model: %s' % miss.missing_keys[:5])
    net = net.to(DEV).to(DT).eval()
    h, w = load(pairs[0][0]).shape[2:]
    ph, pw = ((h - 1) // 128 + 1) * 128, ((w - 1) // 128 + 1) * 128
    pad = (0, pw - w, 0, ph - h)
    div = torch.tensor([(pw - 1.0) / 2.0, (ph - 1.0) / 2.0], dtype=torch.float, device=DEV)
    gh = torch.linspace(-1.0, 1.0, pw, dtype=torch.float, device=DEV).view(1, 1, 1, pw).expand(-1, -1, ph, -1)
    gv = torch.linspace(-1.0, 1.0, ph, dtype=torch.float, device=DEV).view(1, 1, ph, 1).expand(-1, -1, -1, pw)
    grid = torch.cat([gh, gv], 1)
    tcache = {}
    worst = 1.0; t0 = time.time()
    io = ThreadPoolExecutor(4); writes = []
    nxt = io.submit(lambda q: (load(q[0]), load(q[1])), pairs[0])
    for i, pr in enumerate(pairs):
        k0, k1, out = pr[:3]; t = float(pr[3]) if len(pr) > 3 else 0.5
        ts = tcache.get(t)
        if ts is None: ts = tcache[t] = torch.full([1, 1, ph, pw], t, dtype=DT, device=DEV)
        a, b = nxt.result()
        if i + 1 < len(pairs):                              # consecutive pairs share a key frame: load it once
            q = pairs[i + 1]                                 # same key pair (step 3/4) or shared key: no reload
            nxt = io.submit(lambda q=q, a=a, b=b, k0=k0, k1=k1: (a if q[0] == k0 else (b if q[0] == k1 else load(q[0])), b if q[1] == k1 else load(q[1])))
        A, B = gpu(a), gpu(b)
        mid = net(F.pad(A, pad), F.pad(B, pad), ts, div, grid)[:, :, :h, :w]
        if os.environ.get('AI_TEST_GARBAGE') == '1':         # self-test of the validator: diagonal streaks like the broken ncnn
            yy, xx = torch.meshgrid(torch.arange(h, device=DEV), torch.arange(w, device=DEV), indexing='ij')
            mid = (((xx + yy) % 23).to(DT) / 23.0).expand(1, 3, h, w) * 0.6 + 0.2
        # garbage check: an in-between must look like the scene (structurally close to the 50/50 blend of its keys)
        ta, tb, tm = thumb(A), thumb(B), thumb(mid)
        s_mid = ssim(tm, ta * (1 - t) + tb * t); s_keys = ssim(ta, tb)
        lim = min(MIN_MID_SIM, s_keys * 0.85)               # hard cuts / very fast motion lower the bar, garbage never passes
        if s_mid < lim or float(tm.mean()) < 0.35 * float((ta * (1 - t) + tb * t).mean()) - 0.01:
            log('BAD in-between %s (sim %.3f < %.3f) -> reject' % (os.path.basename(out), s_mid, lim))
            for f in writes: f.result()
            return 3
        worst = min(worst, s_mid)
        writes.append(io.submit(save, mid.float().cpu(), out))
        if len(writes) > 8: writes.pop(0).result()
        if (i + 1) % 50 == 0: log('rife %d/%d  %.2f fps' % (i + 1, len(pairs), (i + 1) / (time.time() - t0)))
    for f in writes: f.result()
    log('rife done: %d frames in %.1f s, worst sim %.3f' % (len(pairs), time.time() - t0, worst))
    return 0


@torch.inference_mode()
def do_up(job):
    W, H, items = job['W'], job['H'], job['items']
    if not items: return 0
    net = SRVGGNetCompact(num_conv=UP_CONV[UP_MODEL])
    sd = torch.load(weights(UP_MODEL), map_location='cpu', weights_only=True)
    sd = sd.get('params_ema') or sd.get('params') or sd
    net.load_state_dict(sd, strict=True)
    net = net.to(DEV).to(DT).eval()
    tile = int(os.environ.get('AI_TILE', '0'))               # 0 = whole frame (540x960 -> fine on 8 GB in fp16)
    io = ThreadPoolExecutor(4); writes = []; t0 = time.time(); worst = 99.0
    nxt = io.submit(load, items[0][0])
    for i, (src, out) in enumerate(items):
        a = nxt.result()
        if i + 1 < len(items): nxt = io.submit(load, items[i + 1][0])
        x = gpu(a); h, w = x.shape[2:]
        if tile and max(h, w) > tile:
            y = torch.zeros((1, 3, h * 4, w * 4), dtype=DT, device=DEV); o = 16
            for y0 in range(0, h, tile):
                for x0 in range(0, w, tile):
                    ys, xs = max(0, y0 - o), max(0, x0 - o); ye, xe = min(h, y0 + tile + o), min(w, x0 + tile + o)
                    r = net(x[:, :, ys:ye, xs:xe])
                    y[:, :, y0 * 4:min(h, y0 + tile) * 4, x0 * 4:min(w, x0 + tile) * 4] = \
                        r[:, :, (y0 - ys) * 4:(y0 - ys + min(tile, h - y0)) * 4, (x0 - xs) * 4:(x0 - xs + min(tile, w - x0)) * 4]
        else:
            y = net(x)
        y = F.interpolate(y.float(), size=(H, W), mode='bicubic', antialias=True, align_corners=False).clamp(0, 1)
        # garbage check: shrinking the result back must give the source again
        p = psnr(thumb(y, h // 4 * 2 or 8), thumb(x.float(), h // 4 * 2 or 8))
        if p < MIN_UP_PSNR:
            log('BAD upscale %s (psnr %.1f dB < %.1f) -> reject' % (os.path.basename(out), p, MIN_UP_PSNR))
            for f in writes: f.result()
            return 3
        worst = min(worst, p)
        writes.append(io.submit(save, y.cpu(), out))
        if len(writes) > 8: writes.pop(0).result()
        if (i + 1) % 100 == 0: log('upscale %d/%d  %.2f fps' % (i + 1, len(items), (i + 1) / (time.time() - t0)))
    for f in writes: f.result()
    log('upscale done: %d frames -> %dx%d in %.1f s, worst psnr %.1f dB' % (len(items), W, H, time.time() - t0, worst))
    return 0


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'check'
    log('device %s%s, torch %s' % (torch.cuda.get_device_name(0) if DEV.type == 'cuda' else 'CPU', ' fp16' if HALF else '', torch.__version__))
    if cmd == 'check':
        weights('rife'); weights(UP_MODEL)
        if DEV.type != 'cuda': log('CUDA NOT available'); sys.exit(1)
        x = torch.rand(1, 3, 64, 64, device=DEV); log('CUDA ok', float(x.sum()) > 0); sys.exit(0)
    job = json.load(open(sys.argv[2]))
    sys.exit({'rife': do_rife, 'up': do_up}[cmd](job))


if __name__ == '__main__': main()
