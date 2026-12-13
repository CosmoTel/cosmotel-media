"""CosmoTel Reel-Vorlage. Aufruf: python3 reel.py render reel.json  (oder: stills reel.json)
reel.json: {"datei":"reel.mp4","farbe":"blau|rot","zeile1":"WLAN","zeile2":"lahm?","kasten":"3 Tipps","unterzeile":"für die Feiertage",
 "tipps":[["Router frei","& hoch stellen"],["Router","neu starten"],["Gäste-WLAN","einrichten"]],
 "schluss":{"zeile1":"Hilft","zeile2":"nichts?","kasten":"Wir checken","unterzeile":"deinen Tarif. Kostenlos."},
 "musik":"musik_1_aufbruch.mp3"}  (musik optional: Pfad zu einer MP3)
Braucht logo_reel.png (Logo 760 px breit) im selben Ordner."""
import cairocffi as cairo, math, subprocess, sys, os
W, H, FPS = 1080, 1920, 30
RED, DARKRED, BLUE, NAVY, WHITE = '#E3001B', '#9E1420', '#025DA6', '#012E57', '#FFFFFF'
LOGO = cairo.ImageSurface.create_from_png('logo_reel.png')

def hx(h, a=1):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4)) + (a,)
def font(c, fam, size, bold=False):
    c.select_font_face(fam, 0, 1 if bold else 0); c.set_font_size(size)
def adv(c, s): return c.text_extents(s)[4]
def text(c, s, x, y, col, a=1, anchor='left'):
    e = c.text_extents(s)
    if anchor == 'center': x -= e[2] / 2 + e[0]
    c.set_source_rgba(*hx(col)[:3], a); c.move_to(x, y); c.show_text(s)
def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()
def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def back(t):
    t = max(0, min(1, t)); s = 1.70158; t -= 1; return t*t*((s+1)*t+s)+1

def bg(c, g1, g2, t):
    g = cairo.LinearGradient(0, 0, W, H); g.add_color_stop_rgb(0, *hx(g1)[:3]); g.add_color_stop_rgb(1, *hx(g2)[:3]); c.set_source(g); c.paint()
    for cx, cy, r, a, sp in [(980, 420, 320, .10, 18), (80, 1500, 420, .08, -14), (960, 1700, 160, .12, 22)]:
        c.set_source_rgba(1, 1, 1, a); c.arc(cx + sp * math.sin(t * 1.3), cy + sp * math.cos(t), r, 0, 2*math.pi); c.fill()

def header(c):
    c.set_source_rgba(1, 1, 1, 1); rrect(c, 60, 110, 840, 130, 28); c.fill()
    c.set_source_surface(LOGO, 100, 175 - LOGO.get_height() / 2); c.paint()

def cta(c, col, a=1):
    c.set_source_rgba(1, 1, 1, a); rrect(c, 70, H - 300, W - 140, 140, 70); c.fill()
    font(c, 'DM Sans', 54, True); text(c, 'WhatsApp  0711 5104838', W / 2, H - 210, col, a, 'center')

def word_in(c, s, x, y, t0, t, col, size, fam='Anton'):
    p = ease((t - t0) / 0.45)
    if p <= 0: return
    font(c, fam, size); text(c, s, x - 120 * (1 - p), y, col, p)

def box_word(c, s, x, y, t0, t, boxcol, fg, size):
    p = back((t - t0) / 0.5)
    if (t - t0) <= 0: return
    font(c, 'Anton', size); w = adv(c, s)
    c.save(); c.translate(x + w / 2, y - size * 0.4); c.scale(max(p, 0.01), max(p, 0.01)); c.translate(-(x + w / 2), -(y - size * 0.4))
    c.set_source_rgba(*hx(boxcol)); rrect(c, x - 22, y - size * 0.9, w + 44, size * 1.02, 22); c.fill()
    text(c, s, x, y, fg); c.restore()

# ---------- Szenen (aus JSON) ----------
import json
CFG = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else {}
TH = {'blau': (BLUE, NAVY, RED), 'rot': (RED, DARKRED, BLUE)}[CFG.get('farbe', 'blau')]

def fit(c, s, maxw, size):
    while size > 60:
        font(c, 'Anton', size)
        if adv(c, s) <= maxw: return size
        size -= 8
    return size

def s_intro(c, t):
    bg(c, TH[0], TH[1], t); header(c)
    l1, l2, box = CFG['zeile1'].upper(), CFG['zeile2'].upper(), CFG['kasten'].upper()
    sz = min(fit(c, l1, 900, 300), fit(c, l2, 900, 300), fit(c, box, 880, 280))
    y1 = 450 + sz; y2 = y1 + sz * 1.12; bsz = sz * 0.93; y3 = y2 + bsz * 1.05 + 30
    word_in(c, l1, 80, y1, 0.15, t, WHITE, sz)
    word_in(c, l2, 80, y2, 0.45, t, WHITE, sz)
    box_word(c, box, 80, y3, 0.9, t, TH[2], WHITE, bsz)
    p = ease((t - 1.5) / 0.5)
    if p > 0 and CFG.get('unterzeile'):
        font(c, 'DM Sans', 56, True); text(c, CFG['unterzeile'], 80, y3 + 130, WHITE, p)

def s_tip(n, l1, l2, total):
    def f(c, t):
        bg(c, TH[0], TH[1], t + n); header(c)
        p = back(t / 0.5)
        c.save(); c.translate(260, 760); c.scale(max(p, .01), max(p, .01))
        c.set_source_rgba(*hx(TH[2])); c.arc(0, 0, 190, 0, 2*math.pi); c.fill()
        font(c, 'Anton', 260); text(c, str(n), 0, 95, WHITE, 1, 'center'); c.restore()
        sz = min(fit(c, l1.upper(), 920, 150), fit(c, l2.upper(), 920, 150))
        word_in(c, l1.upper(), 80, 1150, 0.35, t, WHITE, sz)
        word_in(c, l2.upper(), 80, 1150 + sz * 1.13, 0.55, t, WHITE, sz)
        for i in range(total):
            c.set_source_rgba(1, 1, 1, 1 if i < n else .3); rrect(c, 80 + i * 110, 1480, 90, 14, 7); c.fill()
    return f

def s_outro(c, t):
    bg(c, RED, DARKRED, t); header(c)
    o = CFG.get('schluss', {})
    l1, l2, box = o.get('zeile1', 'Fragen?').upper(), o.get('zeile2', 'Schreib uns!').upper(), o.get('kasten', 'Wir helfen').upper()
    sz = min(fit(c, l1, 900, 230), fit(c, l2, 900, 230))
    y1 = 420 + sz; y2 = y1 + sz * 1.12
    bs = fit(c, box, 880, 170); y3 = y2 + bs * 1.05 + 30
    word_in(c, l1, 80, y1, 0.1, t, WHITE, sz)
    word_in(c, l2, 80, y2, 0.3, t, WHITE, sz)
    box_word(c, box, 80, y3, 0.7, t, BLUE, WHITE, bs)
    p = ease((t - 1.2) / 0.5)
    if p > 0 and o.get('unterzeile'):
        font(c, 'DM Sans', 60, True); text(c, o['unterzeile'], 80, y3 + 130, WHITE, p)
    p = ease((t - 1.6) / 0.5)
    if p > 0:
        c.save(); c.translate(0, 60 * (1 - p)); cta(c, RED, p); c.restore()

tips = CFG.get('tipps', [])
SCENES = [('s1', s_intro, 3.0)] + [(f's{i+2}', s_tip(i + 1, a, b, len(tips)), 2.6) for i, (a, b) in enumerate(tips)] + [('s9', s_outro, 3.4)]

def frame(fn, t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); fn(c, t); return s

def render_scene(name, fn, dur):
    n = round(dur * FPS); tmp = f'{name}.part.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-f', 'mp4', tmp], stdin=subprocess.PIPE)
    for i in range(n):
        s = frame(fn, i / FPS); p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f'{name}.mp4')

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for name, fn, dur in SCENES:
            frame(fn, dur - 0.1).write_to_png(f'still_{name}.png')
    else:
        for name, fn, dur in SCENES: render_scene(name, fn, dur)
        open('list.txt', 'w').write(''.join(f"file '{n}.mp4'\n" for n, _, _ in SCENES))
        out = CFG.get('datei', 'reel.mp4')
        mus = CFG.get('musik')
        target = out if not mus else 'ohne_ton.mp4'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', target], check=True)
        if mus:
            dur = sum(d for _, _, d in SCENES)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', target, '-i', mus, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                            '-af', f'afade=t=in:d=0.3,afade=t=out:st={dur - 1.5:.2f}:d=1.5', '-c:a', 'aac', '-b:a', '160k', '-shortest', out], check=True)
