"""Jalur B: pindahkan garmen statis (Rainy, Fallout Ranger, Seori, Tachy) ke tubuh base.
Keluaran: work/outfits.npz"""
import numpy as np, json, os
from scipy.spatial import cKDTree

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
W = np.load('work/wild.npz')
Z = np.load('work/build.npz')
wi = json.load(open('work/wild.json'))['bones']
LM = json.load(open('work/landmarks.json'))['landmarks']

base = Z['geo|wild:CC_Base_Body'].astype(float)
tri = W['CC_Base_Body|tri']

def normals(co, t):
    f = np.cross(co[t[:, 1]] - co[t[:, 0]], co[t[:, 2]] - co[t[:, 0]])
    n = np.zeros_like(co)
    for i in range(3):
        np.add.at(n, t[:, i], f)
    return n / np.maximum(1e-12, np.linalg.norm(n, axis=1))[:, None]

bn = normals(base, tri)
bt = cKDTree(base)

def seg(a0, a1, b0, b1):
    u = a1 - a0; v = b1 - b0
    lu, lv = np.linalg.norm(u), np.linalg.norm(v)
    if lu < 1e-6 or lv < 1e-6:
        return np.eye(3), b0, a0
    u /= lu; v /= lv
    c = np.cross(u, v); d = np.clip(u @ v, -1, 1)
    if d < -0.999:
        Rm = -np.eye(3)
    else:
        K = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]])
        Rm = np.eye(3) + K + K @ K / (1 + d)
    return Rm @ (np.eye(3) + (lv / lu - 1) * np.outer(u, u)), b0, a0

def fit(a, b, w):
    w = w / w.sum(); ca, cb = w @ a, w @ b
    H = ((a - ca) * w[:, None]).T @ (b - cb)
    U, S, V = np.linalg.svd(H)
    D = np.diag([1, 1, np.sign(np.linalg.det(V.T @ U.T))])
    R = V.T @ D @ U.T
    s = (S * np.diag(D)).sum() / np.maximum(1e-9, w @ ((a - ca) ** 2).sum(1))
    return s, R, cb - s * R @ ca

def rewrap(p, a, b, k=20):
    dd, ii = cKDTree(a).query(p, k=k)
    out = np.empty_like(p)
    for i in range(len(p)):
        w = 1 / (dd[i] + .012) ** 2
        s1, R1, _ = fit(a[ii[i]], b[ii[i]], w)
        s1 = np.clip(s1, .85, 1.2)
        w /= w.sum()
        out[i] = s1 * R1 @ (p[i] - w @ a[ii[i]]) + w @ b[ii[i]]
    return out

def push_out(p, tri_g, min_out=0.0065, min_in=0.0035, max_d=0.035):
    for _ in range(4):
        gn = normals(p, tri_g)
        q, qi = bt.query(p, k=4)
        ww = 1 / (q + .002); ww /= ww.sum(1)[:, None]
        nn = (bn[qi] * ww[:, :, None]).sum(1)
        nn /= np.maximum(1e-12, np.linalg.norm(nn, axis=1))[:, None]
        h = ((p - (base[qi] * ww[:, :, None]).sum(1)) * nn).sum(1)
        # Kulit luar (searah normal tubuh) didorong lebih jauh agar tidak z-fighting dengan lapisan dalam
        mh = np.where((gn * nn).sum(1) >= 0, min_out, min_in)
        push = np.where((h < mh) & (q[:, 0] < max_d), mh - h, 0)
        p = p + nn * push[:, None]
    return p

def follow(p, k=8, sig=.004):
    dd, ii = bt.query(p, k=k)
    w = 1 / (dd + sig) ** 2
    return ii, w / w.sum(1)[:, None]

B_arm = {S: (np.array(wi[f'CC_Base_{S}_Upperarm'][0]),
             np.array(wi[f'CC_Base_{S}_Forearm'][0]),
             np.array(wi[f'CC_Base_{S}_Hand'][0])) for S in ('L', 'R')}
B_leg = {S: (np.array(wi[f'CC_Base_{S}_Thigh'][0]),
             np.array(wi[f'CC_Base_{S}_Calf'][0]),
             np.array(wi[f'CC_Base_{S}_Foot'][0])) for S in ('L', 'R')}

ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

def align_char(cid, parts):
    d = np.load(f'work/outfit_{cid}.npz')
    info = json.load(open(f'work/outfit_{cid}.json'))
    bk = 'head' if 'head|co' in d.files else 'body'
    Pb_raw = d[bk + '|co'].astype(float)

    # Mata untuk pusat X/Y dan tinggi mata
    ek = [k[:-3] for k in d.files if k.endswith('|co') and 'eye' in k]
    E = np.vstack([d[k + '|co'] for k in ek]).astype(float)
    # Skala dari IPD mata (konsisten untuk semua karakter, termasuk yang tidak punya kaki di body)
    c = E[[0, ((E - E[0]) ** 2).sum(1).argmax()]]
    for _ in range(20):
        a = ((E[:, None] - c) ** 2).sum(2).argmin(1)
        c = np.array([(E[a == q].min(0) + E[a == q].max(0)) / 2 for q in (0, 1)])
    eye_mid_raw = c.mean(0)
    top_raw = Pb_raw[:, 2].max()
    s = (2 * LM['eye'][0]) / np.linalg.norm(c[1] - c[0])
    if cid == 'rainy':
        s *= 0.94  # kepala Rainy sedikit lebih besar dari proporsi tubuhnya

    T0 = lambda p: np.column_stack([
        (p[:, 0] - eye_mid_raw[0]) * s,
        (p[:, 1] - eye_mid_raw[1]) * s + LM['eye'][1],
        1.753 - (top_raw - p[:, 2]) * s
    ])

    Pb = T0(Pb_raw)
    # Samakan tinggi bahu & pusat Y torso
    sh_v = Pb[(np.abs(Pb[:, 0]) > 0.13) & (np.abs(Pb[:, 0]) < 0.19) & (Pb[:, 2] > 1.25)]
    sh_z = np.percentile(sh_v[:, 2], 75) if len(sh_v) else 1.45
    dz_sh = 1.458 - sh_z
    # Geser Z halus di bawah leher agar bahu pas di 1.458
    def T_torso(p):
        q = T0(p).copy()
        w_sh = ss(1.58 - q[:, 2], 0.0, 0.15)
        q[:, 2] += dz_sh * w_sh
        # Pusatkan Y torso terhadap base pada irisan Z
        for z in np.linspace(1.0, 1.50, 8):
            pass
        b_tor = base[(np.abs(base[:, 0]) < 0.10) & (base[:, 2] > 1.05) & (base[:, 2] < 1.45), 1].mean()
        p_tor = Pb[(np.abs(Pb[:, 0]) < 0.10) & (Pb[:, 2] > 1.05) & (Pb[:, 2] < 1.45), 1].mean()
        q[:, 1] += (b_tor - p_tor) * ss(1.56 - q[:, 2], 0.0, 0.15)
        return q

    Pb_t = T_torso(Pb_raw)

    # Estimasi segmen lengan sumber (L: x>0, R: x<0); Seori punya lengan kimono lebar jadi jangan diputar ke atas
    arm_T = {}
    if cid != 'seori':
        for S, sgn in (('L', 1), ('R', -1)):
            av = Pb_t[(Pb_t[:, 0] * sgn > 0.14) & (Pb_t[:, 2] > 0.75)]
            if len(av) < 20:
                continue
            # Titik bahu di |x| ~ 0.15, ambil median Y dan Z atas
            s_mask = av[av[:, 0] * sgn < 0.18]
            S_src = np.array([0.145 * sgn, np.median(s_mask[:, 1]), np.percentile(s_mask[:, 2], 70)])
            # Ujung lengan terjauh dari bahu
            d_arm = np.linalg.norm(av - S_src, axis=1)
            tip_i = np.argmax(d_arm)
            H_src = av[d_arm > d_arm[tip_i] - 0.04].mean(0)
            # Siku di tengah antara bahu dan ujung lengan
            mid_arm = 0.5 * (S_src + H_src)
            e_mask = av[np.linalg.norm(av - mid_arm, axis=1) < 0.06]
            E_src = e_mask.mean(0) if len(e_mask) else mid_arm
            S_b, E_b, H_b = B_arm[S]
            M_ua, bo_ua, ao_ua = seg(S_src, E_src, S_b, E_b)
            M_fa, bo_fa, ao_fa = seg(E_src, H_src, E_b, H_b)
            arm_T[S] = (S_src, E_src, H_src, M_ua, bo_ua, ao_ua, M_fa, bo_fa, ao_fa)

    # Estimasi segmen kaki sumber jika tubuh/celana punya 2 kaki
    leg_T = {}
    leg_src = Pb_t if Pb_t[:, 2].min() < 0.45 else None
    if leg_src is None:
        for pk in ('pant', 'jean', 'dress'):
            if pk in parts and d[pk + '|co'].shape[0] > 100:
                leg_src = T_torso(d[pk + '|co'].astype(float))
                break
    if leg_src is not None:
        for S, sgn in (('L', 1), ('R', -1)):
            lv = leg_src[(leg_src[:, 0] * sgn > 0.02) & (leg_src[:, 0] * sgn < 0.28) & (leg_src[:, 2] < 1.02)]
            if len(lv) > 50:
                T_b, C_b, F_b = B_leg[S]
                th_v = lv[np.abs(lv[:, 2] - 1.00) < 0.07]
                ca_v = lv[np.abs(lv[:, 2] - 0.58) < 0.07]
                fo_v = lv[np.abs(lv[:, 2] - 0.20) < 0.09]
                if len(th_v) > 5 and len(ca_v) > 5 and len(fo_v) > 5:
                    th, ca, fo = th_v.mean(0), ca_v.mean(0), fo_v.mean(0)
                    M_th, bo_th, ao_th = seg(th, ca, T_b, C_b)
                    M_sh, bo_sh, ao_sh = seg(ca, fo, C_b, F_b)
                    leg_T[S] = (th, ca, M_th, bo_th, ao_th, M_sh, bo_sh, ao_sh)

    def warp_pts(p_raw):
        q = T_torso(p_raw)
        out_p = q.copy()
        # Terapkan transform lengan untuk |x| > 0.145 & z > 0.70
        for S, sgn in (('L', 1), ('R', -1)):
            if S not in arm_T:
                continue
            S_src, E_src, H_src, M_ua, bo_ua, ao_ua, M_fa, bo_fa, ao_fa = arm_T[S]
            # Jarak sepanjang sumbu lengan dari bahu
            u = H_src - S_src; lu = np.linalg.norm(u); u /= np.maximum(1e-6, lu)
            proj = (q - S_src) @ u
            w_arm = ss(q[:, 0] * sgn, 0.13, 0.19) * ss(q[:, 2], 0.85, 1.02)
            # Jarak ke garis lengan agar rok/mantel di bawah tidak ikut tertarik lengan
            perp = np.linalg.norm((q - S_src) - np.outer(np.clip(proj, 0, lu), u), axis=1)
            w_arm *= ss(0.24 - perp, 0.0, 0.08)
            p_ua = (q - ao_ua) @ M_ua.T + bo_ua
            p_fa = (q - ao_fa) @ M_fa.T + bo_fa
            e_proj = (E_src - S_src) @ u
            w_fa = ss(proj, e_proj - 0.04, e_proj + 0.04)[:, None]
            p_arm = (1 - w_fa) * p_ua + w_fa * p_fa
            out_p = out_p + w_arm[:, None] * (p_arm - out_p)
        # Terapkan transform kaki jika ada (fallout)
        for S, sgn in (('L', 1), ('R', -1)):
            if S not in leg_T:
                continue
            th, ca, M_th, bo_th, ao_th, M_sh, bo_sh, ao_sh = leg_T[S]
            w_leg = ss(1.02 - q[:, 2], 0.0, 0.10) * ss(q[:, 0] * sgn, 0.0, 0.04)
            p_th = (q - ao_th) @ M_th.T + bo_th
            p_sh = (q - ao_sh) @ M_sh.T + bo_sh
            w_sh = ss(ca[2] - q[:, 2], -0.05, 0.05)[:, None]
            p_lg = (1 - w_sh) * p_th + w_sh * p_sh
            out_p = out_p + w_leg[:, None] * (p_lg - out_p)
        return out_p

    # Tubuh sumber yang sudah di-warp ke pose base
    Pb_w = warp_pts(Pb_raw)
    # Cari pasangan titik di base untuk setiap vertex tubuh sumber yang valid (rewrap)
    pn = normals(Pb_w, d[bk + '|tri'])
    dd_b, ii_b = bt.query(Pb_w)
    # Filter arah normal & jarak wajar (< 7cm)
    ok = (dd_b < 0.07) & ((pn * bn[ii_b]).sum(1) > 0.25)
    src_pts = Pb_w[ok]
    dst_pts = base[ii_b[ok]]

    res = {}
    for pname in parts:
        gp = warp_pts(d[pname + '|co'].astype(float))
        gt = d[pname + '|tri'].astype('i4')
        # Rewrap lokal hanya pada bagian yang dekat tubuh sumber (< 3.5cm) agar detail/frill tidak melar
        if len(src_pts) > 100:
            ds, _ = cKDTree(src_pts).query(gp)
            near = ds < 0.035
            if near.any():
                gp_rw = rewrap(gp[near], src_pts, dst_pts, k=16)
                w_rw = ss(0.035 - ds[near], 0.0, 0.02)[:, None]
                gp[near] = (1 - w_rw) * gp[near] + w_rw * gp_rw
        # Dorong keluar dari kulit base (luar >= 9.5 mm, dalam >= 3.5 mm)
        gp = push_out(gp, gt, min_out=0.0095, min_in=0.0035, max_d=0.035)
        res[pname] = dict(
            co=gp.astype('f4'),
            tri=gt,
            uv=d[pname + '|uv'].astype('f4'),
            mi=d[pname + '|mi'].astype('i2'),
            mats=info['objects'][pname]['mats'],
        )
        print(f'  {cid}:{pname:10s} verts={len(gp):5d} tris={len(res[pname]["tri"]):5d} z=[{gp[:,2].min():.2f},{gp[:,2].max():.2f}]')
    return res

OUT = {}
def save_item(name, parts_list, skirt=False):
    co = []; tri_l = []; uv = []; mi = []; mats = []; off = 0; moff = 0
    for p in parts_list:
        co.append(p['co'])
        tri_l.append(p['tri'] + off)
        uv.append(p['uv'])
        mi.append(p['mi'] + moff)
        mats.extend(p['mats'])
        off += len(p['co'])
        moff += len(p['mats'])
    co = np.vstack(co); tri_l = np.vstack(tri_l); uv = np.vstack(uv); mi = np.concatenate(mi)
    OUT[f'geo|{name}'] = co
    OUT[f'tri|{name}'] = tri_l
    OUT[f'uv|{name}'] = uv
    OUT[f'mi|{name}'] = mi
    OUT[f'mats|{name}'] = np.array(mats)
    # Untuk rok panjang, pakai sigma lebih lebar di bawah pinggul supaya tidak robek di celah kaki
    ii, ww = follow(co, k=16 if skirt else 8, sig=0.035 if skirt else 0.005)
    OUT[f'fi|{name}'] = ii.astype('i4')
    OUT[f'fw|{name}'] = ww.astype('f4')

print('Wrapping Rainy...')
r = align_char('rainy', ['shirt', 'pant'])
save_item('rainy_top', [r['shirt']])
save_item('rainy_pants', [r['pant']])

print('Wrapping Fallout Ranger...')
f = align_char('fallout', ['overcoat', 'jean'])
save_item('fallout_coat', [f['overcoat']], skirt=True)
save_item('fallout_jeans', [f['jean']])

print('Wrapping Seori...')
s = align_char('seori', ['coatout', 'coat'])
save_item('seori_robe', [s['coatout'], s['coat']], skirt=True)

print('Wrapping Tachy...')
t = align_char('tachy', ['shirt', 'dress'])
save_item('tachy_top', [t['shirt']])
save_item('tachy_skirt', [t['dress']], skirt=True)

np.savez('work/outfits.npz', **OUT)
print('SAVED work/outfits.npz')
