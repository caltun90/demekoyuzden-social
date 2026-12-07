# Çizgi stili sahneleri için ortak küçük efektler (7 Aralık 2026 ön üretiminde toplandı).
# Kullanım: from yardimci import ef_etiket, ef_yol_akis, ef_donen_yay
import math
import numpy as np, cv2
from motor import etiket_img, over_paste, _fade, ease

KOYU = (30, 22, 44)


def ef_etiket(o, t, t0, t1, xy, yazi, cam, zemin=KOYU, size=60):
    """Dünya noktasında hafifçe büyüyerek beliren etiket."""
    a = _fade(t, t0, t1, .18)
    if a <= 0: return
    q = cam(np.array([xy], np.float32))[0]
    img = etiket_img(yazi, size, (255, 255, 255), zemin)
    k = 1 + .18 * (1 - ease((t - t0) / .2))
    if k > 1.005: img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    over_paste(o, img, q[0], q[1], a)


def yol_nokta(P, u):
    P = np.array(P, np.float32); seg = np.linalg.norm(P[1:] - P[:-1], axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    d = u * cum[-1]; j = int(np.clip(np.searchsorted(cum, d) - 1, 0, len(seg) - 1))
    return P[j] + (P[j + 1] - P[j]) * ((d - cum[j]) / max(seg[j], 1e-6))


def ef_yol_akis(o, t, t0, t1, yol, cam, n=7, hiz=.7, renk=(90, 190, 255), r=22, tek_tur=False):
    """Yol boyunca akan dolu daireler (su, toprak, gemi...). tek_tur=True ise yol bir kez baştan sona gidilir."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    A = int(255 * a)
    for i in range(n):
        u = min(1, (t - t0) / max(t1 - t0, .1) - i * .04) if tek_tur else ((t - t0) * hiz + i / n) % 1
        if u < 0: continue
        q = cam(np.array([yol_nokta(yol, u)], np.float32))[0]
        cv2.circle(o, (int(q[0]), int(q[1])), r + 6, (20, 14, 30, A), -1, cv2.LINE_AA)
        cv2.circle(o, (int(q[0]), int(q[1])), r, renk + (A,), -1, cv2.LINE_AA)
        if tek_tur: break


def ef_donen_yay(o, t, t0, t1, mer, rx, ry, cam, hiz=1.6, renk=(255, 214, 64), n=3, kalin=14):
    """Bir merkezin çevresinde dönen yay parçaları ve ok uçları (dönüş hissi); rx, ry dünya pikseli."""
    a = _fade(t, t0, t1, .2)
    if a <= 0: return
    q = cam(np.array([mer, (mer[0] + rx, mer[1]), (mer[0], mer[1] + ry)], np.float32))
    c = tuple(q[0].astype(int)); ax = (max(2, int(np.linalg.norm(q[1] - q[0]))), max(2, int(np.linalg.norm(q[2] - q[0]))))
    A = int(230 * a); b = math.degrees(t * hiz)
    for k in range(n):
        s = b + k * 360 / n
        cv2.ellipse(o, c, ax, 0, s, s + 50, (20, 14, 30, A), kalin + 12, cv2.LINE_AA)
        cv2.ellipse(o, c, ax, 0, s, s + 50, renk + (A,), kalin, cv2.LINE_AA)
        yon = 1 if hiz >= 0 else -1
        ang = math.radians(s + 50 if yon > 0 else s)
        p = (c[0] + ax[0] * math.cos(ang), c[1] + ax[1] * math.sin(ang))
        d = yon * np.array([-ax[0] * math.sin(ang), ax[1] * math.cos(ang)]); d = d / (np.linalg.norm(d) + 1e-6)
        cv2.arrowedLine(o, (int(p[0]), int(p[1])), (int(p[0] + d[0] * 38), int(p[1] + d[1] * 38)), renk + (A,), kalin, cv2.LINE_AA, tipLength=1.0)
