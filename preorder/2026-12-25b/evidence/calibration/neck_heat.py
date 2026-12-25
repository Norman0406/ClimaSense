"""Heating of the planted 0.15 mm +5V neck, steady state, cross-section model (2-D finite volumes, endless along the track).
Checks whether the key's consequence (IPC-2221, isolated track) holds between ground pours. Pessimistic: no heat leaves along the track."""
import numpy as np
def rise(I, w, gap, pour_same, pour_other, W=20.0, h=8.0, t_cu=0.035, kxy=0.6, kz=0.3):
    dx = 0.05; dz = 0.1; nx = int(round(W / dx)); nz = 16
    x = (np.arange(nx) + .5) * dx - W / 2; hw = w / 2
    top = np.abs(x) < hw + 1e-9; pt = (np.abs(x) > hw + gap) & pour_same; pb = np.ones(nx, bool) & pour_other
    kcu = 390.0; rho = 1.724e-8                                  # conductances in W/m/K, lengths cancel (mm/mm)
    gx = np.full((nx - 1, nz), kxy * dz / dx)
    gx[:, 0] += kcu * t_cu / dx * ((top[:-1] & top[1:]) | (pt[:-1] & pt[1:])); gx[:, -1] += kcu * t_cu / dx * (pb[:-1] & pb[1:])
    gz = kz * dx / dz; D = np.zeros((nx, nz, nz))
    for k in range(nz - 1):
        D[:, k, k] += gz; D[:, k+1, k+1] += gz; D[:, k, k+1] -= gz; D[:, k+1, k] -= gz
    D[:, 0, 0] += h * dx * 1e-3; D[:, -1, -1] += h * dx * 1e-3
    for k in range(nz): D[:-1, k, k] += gx[:, k]; D[1:, k, k] += gx[:, k]
    T = 20.0; idx = np.where(top)[0]
    for _ in range(30):
        q = I * I * rho * (1 + 0.0039 * T) / (w * 1e-3 * t_cu * 1e-3)       # W/m
        b = np.zeros((nx, nz)); b[idx, 0] = q / len(idx)
        M = [None] * nx; y = np.zeros((nx, nz)); M[0] = np.linalg.inv(D[0]); y[0] = b[0]
        for i in range(1, nx):
            G = np.diag(gx[i-1]); M[i] = np.linalg.inv(D[i] - G @ M[i-1] @ G); y[i] = b[i] + G @ (M[i-1] @ y[i-1])
        s = np.zeros((nx, nz)); s[-1] = M[-1] @ y[-1]
        for i in range(nx - 2, -1, -1): s[i] = M[i] @ (y[i] + gx[i] * s[i+1])
        T2 = s[idx, 0].max()
        if abs(T2 - T) < .02: break
        T = min(T2, 2000)
    j = idx[-1] + int(round((gap + 1.0) / dx))                 # board surface 1 mm beyond the gap
    return T, T - s[j, 0]
ipc = lambda I, w: (I / (0.048 * (w * 0.035 * 1550.0031) ** 0.725)) ** (1 / 0.44)
print("Rise of the track over the board 1 mm away (local), and over the air for an endless track on a 20 mm strip (upper bound: the real neck is 10.7 mm long on a 127 x 34 mm board)")
for I in (0.4, 1.0, 1.8, 2.2):
    row = [f"{I:3.1f} A", f"IPC-2221 alone {ipc(I, .15):4.0f} K"]
    for n, a in (("0.15 mm between pours", (.15, .2, True, True)), ("0.15 mm, 0.5 mm to the pour", (.15, .5, True, True)), ("0.40 mm between pours", (.4, .2, True, True))):
        T, d = rise(I, *a); row.append(f"{n}: local {d:4.1f} K, endless {T:5.1f} K")
    print(" | ".join(row))
r = 1.724e-8 * 1.12 * 10.7e-3 / (0.15e-3 * 35e-6)
print(f"neck 10.7 mm: {r*1e3:.0f} mohm warm, {r*1.8**2*1e3:.0f} mW at 1.8 A, {r*2.2**2*1e3:.0f} mW at 2.2 A; whole board 127 x 34 mm, both faces, 8 W/m2K: {r*2.2**2/(2*8*.127*.034):.1f} K mean")
