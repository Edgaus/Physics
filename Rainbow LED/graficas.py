import numpy as np
from matplotlib import pyplot as plt

AZUL, NARANJA, AQUA = '#257de0', '#f47230', '#00b894'
TINTA, GRIS = '#191919', '#666666'

def plot_resultados(x, V_total, values, funct, n3d, Nd_grid, thickness, nombres,
                    Fermi_E=0.0, n_estados=2, xmax=1500, archivo=None,
                    z0=None, z1=None, zoom_E=None, Eg_grid=None):
    """(a) Ec, Ev, E_F, niveles y |psi|^2. (zoom) pozo. (b) n(z) y N_D en escala log."""
    plt.rcParams.update({'font.size': 11, 'axes.spines.top': False,
                         'axes.spines.right': False})
    fig = plt.figure(figsize=(11, 7))
    gs = fig.add_gridspec(2, 2, width_ratios=[2.2, 1], height_ratios=[3, 2],
                          hspace=0.08, wspace=0.25)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[1, 0], sharex=ax1)
    ins = fig.add_subplot(gs[0, 1])
    plt.setp(ax1.get_xticklabels(), visible=False)
    bordes = np.cumsum(np.r_[0, thickness])
    dentro_x = x < xmax

    # capas: sombreado alterno + nombre arriba
    for j, nombre in enumerate(nombres):
        a, b = bordes[j], min(bordes[j+1], xmax)
        if a >= xmax: break
        for ax in (ax1, ax2):
            if j % 2 == 0: ax.axvspan(a, b, color='#f2f2f2', lw=0, zorder=0)
        angosta = (b - a) < 0.06*xmax
        ax1.text((a+b)/2, 1.02, nombre, transform=ax1.get_xaxis_transform(),
                 ha='left' if angosta else 'center', va='bottom', fontsize=9, color=GRIS,
                 rotation=45 if angosta else 0)

    # (a) bandas
    ymax = V_total[dentro_x].max() + 0.1
    ymin = min(V_total.min(), values[0]) - 0.05
    ax1.plot(x, V_total, color=TINTA, lw=2)
    ax1.text(xmax, V_total[dentro_x][-1], ' $E_c$', va='bottom', ha='left', color=TINTA)
    if Eg_grid is not None:
        Ev = V_total - Eg_grid
        ax1.plot(x, Ev, color=GRIS, lw=2)
        ax1.text(xmax, Ev[dentro_x][-1], ' $E_v$', va='center', ha='left', color=GRIS)
        ymin = Ev[dentro_x].min() - 0.1
    ax1.axhline(Fermi_E, color=GRIS, ls=':', lw=1.2)
    ax1.text(xmax, Fermi_E, ' $E_F$', va='top', ha='left', color=GRIS)
    escala = 0.05*(ymax - ymin)/np.max(funct[:, 0]**2)   # altura visual de |psi|^2
    for k, c in zip(range(n_estados), [AZUL, NARANJA, AQUA]):
        psi2 = funct[:, k]**2*escala
        dentro = psi2 > 1e-3*psi2.max()
        ax1.fill_between(x, values[k], values[k]+psi2, where=dentro, color=c, alpha=0.25, lw=0)
        ax1.plot(x[dentro], values[k]+psi2[dentro], color=c, lw=1.5)
    ax1.set_ylabel('Energía (eV)')
    ax1.set_ylim(ymin, ymax)
    ax1.text(0.01, 0.97, '(a)', transform=ax1.transAxes, va='top', fontweight='bold')

    # zoom del pozo (panel derecho), centrado en el estado base
    ipk0 = np.argmax(funct[:, 0]**2)
    if z0 is None: z0 = max(x[ipk0] - 150, 0)
    if z1 is None: z1 = x[ipk0] + 500
    if zoom_E is None:
        zoom_E = (min(V_total.min(), values[0]) - 0.02, values[n_estados-1] + 0.05)
    ins.plot(x, V_total, color=TINTA, lw=1.5)
    ins.axhline(Fermi_E, color=GRIS, ls=':', lw=1)
    for k, c in zip(range(n_estados), [AZUL, NARANJA, AQUA]):
        ins.axhline(values[k], color=c, lw=1.5)
        ins.text(z1, values[k], f'$E_{k}$ = {values[k]*1000:.1f} meV', color=c,
                 va='bottom', ha='right', fontsize=9)
    ins.set_xlim(z0, z1); ins.set_ylim(*zoom_E)
    ins.set_xlabel('z (Å)'); ins.set_title('zoom del pozo', fontsize=10, color=GRIS)
    ins.grid(axis='y', color='#e6e6e6', lw=0.6)

    # (b) densidades
    ax2.semilogy(x, np.maximum(n3d/1E6, 1E10), color=AZUL, lw=2)
    ax2.semilogy(x, np.maximum(Nd_grid, 1E10), color=GRIS, lw=1.2, ls='--')
    ipk = np.argmax(n3d)
    ns = np.sum(n3d*np.gradient(x)*1E-10)/1E4
    ax2.annotate(f'pico {n3d[ipk]/1E6:.2e} cm$^{{-3}}$\n$n_s$ = {ns:.2e} cm$^{{-2}}$',
                 (x[ipk], n3d[ipk]/1E6), xytext=(25, -10), textcoords='offset points',
                 fontsize=10, color=TINTA, arrowprops=dict(arrowstyle='-', color=GRIS))
    ax2.text(0.98, 0.9, 'electrones $n(z)$', color=AZUL, fontsize=10,
             transform=ax2.transAxes, ha='right')
    ax2.text(0.98, 0.78, '$N_D$ (línea punteada)', color=GRIS, fontsize=10,
             transform=ax2.transAxes, ha='right')
    ax2.set_ylim(1E14, 5E19)
    ax2.set_ylabel('Densidad (cm$^{-3}$)')
    ax2.set_xlabel('Posición z (Å)')
    ax2.set_xlim(0, xmax)
    ax2.text(0.01, 0.95, '(b)', transform=ax2.transAxes, va='top', fontweight='bold')

    for ax in (ax1, ax2):
        ax.grid(axis='y', color='#e6e6e6', lw=0.6)
    if archivo: fig.savefig(archivo, dpi=200, bbox_inches='tight')
    plt.close(fig)