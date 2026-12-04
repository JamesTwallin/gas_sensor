"""Methane calibration of the two gas channels against a LI-COR analyser, and its use on other surveys.

Three commands:

  fit      Build the curves for one unit from a drive, a walk and gas-bag files logged beside a
           LI-COR. Writes the curve file, the curve and check figures, and binned maps.
  apply    Turn any survey from the same unit into estimated methane with a curve file: a time
           plot and a binned map.
  onboard  Compare the firmware's prediction model with the LI-COR-fitted clean-air level.

Example (23 November 2026, unit cc69):

  python tools/licor_cal.py fit tools/holloway_data \
      --drive 2026-11-23_15-52-48@15:58:00 --walk 2026-11-23_15-23-09@15:24:10 \
      --walk-clean 15:33:30 --bag 2026-11-23_14-42-28=9.8 --bag 2026-11-23_15-10-28=100.9 \
      --bag-clean 2026-11-23_15-10-28 --unit cc69
  python tools/licor_cal.py apply 2026-11-11_12-52-18.csv --curve tools/licor_curve_cc69.json \
      --clean 12:58:30 13:00:30 --start 12:58:30 --name horspath_visit2
  python tools/licor_cal.py onboard tools/holloway_data --curve tools/licor_curve_cc69.json \
      --drive 2026-11-23_15-52-48@15:58:00

How the fit works:

  Rs = Rs_clean(T, humidity) * ((C + C0) / (C_bg + C0)) ** -alpha

  1. The drive gives the clean-air term: ln(Rs_clean) is a straight-line function of temperature,
     temperature smoothed over about a minute, temperature smoothed over 15 minutes, and
     ln(water vapour pressure). The 15 minute term is the slow warming and cooling of the unit's
     body: of the terms tried (warm-up time, airflow, speed, lagged humidity) it is the only one
     that held up when fitted on nine other surveys and tested on the LI-COR drive.
  2. The walk is a test: the drive's temperature and humidity slopes are applied unchanged and only
     the level is set, from the walk's own clean-air stretch (--walk-clean onwards).
  3. alpha and C0 are fitted to the drive and walk sorted into bands of LI-COR methane, plus the bags.
  4. The CH4 channel's slope above 100 ppm is not fixed by such data, so alpha is held at the
     maker's 0.47 (Rs proportional to ppm^-0.47, TGS2611 datasheet; docs/sensors.md) and only C0 is fitted.

Only a unit with an air blade logs airflow, which is how the units are told apart in the files.
Figures and maps go to tools/maps/, which git ignores. Maps bin readings into ground cells.
"""
import argparse
import glob
import json
import os

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

C_BG = 2.2                       # ppm methane in clean outdoor air on the day (LI-COR)
CH4_MAKER_ALPHA = 0.47           # TGS2611 datasheet slope
CH4_MAKER_TOL = (0.38, 0.56)     # from beta = 0.60 +/- 0.06
T_LONG_S = 900.0                 # slow thermal lag of the unit's body, seconds
CH4_FLOOR_PPM = 10.0             # below this the CH4 channel's clean-air error swamps the reading
CHANNELS = [("lpg", "lpg_rs_ohm", "LPG channel (TGS2610)"), ("ch4", "ch4_rs_ohm", "CH4 channel (TGS2611)")]
COLOUR = {"lpg": "#d95f02", "ch4": "#1f78b4"}
EDGES = np.array([2.0, 2.6, 3.5, 5, 7, 10, 14, 20, 28, 40, 60, 100])
HERE = os.path.dirname(os.path.abspath(__file__))
MAPS = os.path.join(HERE, "maps")


# ---------------------------------------------------------------- loading

def load_licor(folder):
    path = glob.glob(os.path.join(folder, "TG10-*.csv"))[0]
    li = pd.read_csv(path, skiprows=[1], encoding="latin1")
    li["t"] = pd.to_datetime(li.DATE + " " + li.TIME, format="%d/%m/%Y %H:%M:%S")
    return (li.set_index("t").CH4 / 1000).resample("1s").mean().interpolate()


def load_survey(path, start=None):
    """One row a second. start is HH:MM:SS on the file's own day."""
    d = pd.read_csv(path)
    d["t"] = pd.to_datetime(d.utc_iso8601)
    d = d.set_index("t")
    sat = 6.112 * np.exp(17.62 * d.temp_c / (243.12 + d.temp_c))
    d["e_hpa"] = sat * d.humidity_pct / 100
    d["airflow_raw"] = d.airflow_raw.ffill() if "airflow_raw" in d else np.nan
    cols = ["ch4_rs_ohm", "lpg_rs_ohm", "ch4_vout_mv", "lpg_vout_mv", "temp_c", "humidity_pct", "e_hpa", "lat",
            "lon", "airflow_raw"]
    d = d[cols].resample("1s").mean().interpolate()
    d["temp_long"] = ema(d.temp_c.values, T_LONG_S)      # on the whole file, before any trim
    return d[day(d) + start:] if start else d


def day(d):
    return d.index[0].strftime("%Y-%m-%d ")


def spec(folder, text):
    """'name@HH:MM:SS' -> (name, survey)."""
    name, _, start = text.partition("@")
    return name, load_survey(os.path.join(folder, name + ".csv"), start or None)


def has_air_blade(path):
    head = pd.read_csv(path, nrows=0)
    if "airflow_raw" not in head:                # logs from before the air blade have no such column
        return False
    return bool(pd.read_csv(path, usecols=["airflow_raw"]).airflow_raw.notna().any())


# ---------------------------------------------------------------- model

def ema(x, tau):
    """First-order lag with time constant tau seconds (1 s samples)."""
    x = np.asarray(x, float)
    if tau <= 0.5:
        return x.copy()
    a = 1 - np.exp(-1 / tau)
    y = np.empty(len(x))
    y[0] = x[0]
    for i in range(1, len(x)):
        y[i] = y[i - 1] + a * (x[i] - y[i - 1])
    return y


def ratio(c, alpha, c0):
    """Rs in c ppm methane divided by Rs in clean air."""
    return ((np.asarray(c, float) + c0) / (C_BG + c0)) ** -alpha


def ppm(r, alpha, c0):
    return (C_BG + c0) * np.asarray(r, float) ** (-1 / alpha) - c0


def licor_at(conc, d, offset):
    """LI-COR methane (ppm) on the survey's clock."""
    c = conc.shift(-offset, freq="s").reindex(d.index).interpolate()
    return c.bfill().ffill().values


def design(d, t_lag):
    T = d.temp_c.values
    return np.column_stack([np.ones(len(d)), T, ema(T, t_lag), np.log(d.e_hpa.values), d.temp_long.values])


def clean_air_model(drive, cl, col, alpha, c0):
    """Clean-air term from the drive, with the gas response removed. cl is LI-COR ppm on the
    drive's clock. Returns response time, temperature lag, coefficients and scatter."""
    y = np.log(drive[col].values)

    def parts(q):
        X = design(drive, q[1])
        g = np.log((ema(cl, q[0]) + c0) / (C_BG + c0))
        beta = np.linalg.lstsq(X, y + alpha * g, rcond=None)[0]
        return y + alpha * g - X @ beta, beta

    s = least_squares(lambda q: parts(q)[0], [12, 40], bounds=([0, 5], [120, 300]))
    res, beta = parts(s.x)
    return dict(tau=float(s.x[0]), t_lag=float(s.x[1]), beta=[float(b) for b in beta], scatter=float(res.std()))


def measured_ratio(d, col, base, level_mask):
    """Rs / predicted clean-air Rs. Slopes come from base; the level from this file's clean samples."""
    X = design(d, base["t_lag"])
    y = np.log(d[col].values)
    slopes = X[:, 1:] @ np.array(base["beta"][1:])
    return np.exp(y - slopes - np.median((y - slopes)[level_mask]))


def offset_search(drive, conc):
    """Seconds the LI-COR clock is ahead (includes inlet delay): best match of the LPG channel."""
    y = -np.log(drive.lpg_rs_ohm.values)
    y = y - pd.Series(y).rolling(121, center=True, min_periods=1).median().values
    best = (-2, 0)
    for off in range(0, 400, 2):
        c = np.log(licor_at(conc, drive, off))
        c = c - pd.Series(c).rolling(121, center=True, min_periods=1).median().values
        r = np.corrcoef(ema(c, 10), y)[0, 1]
        if r > best[0]:
            best = (r, off)
    return best[1]


def bands(cs, r):
    out = []
    for a, b in zip(EDGES[:-1], EDGES[1:]):
        m = (cs >= a) & (cs < b)
        if m.sum() >= 20:
            q = np.percentile(r[m], [25, 50, 75])
            out.append((float(np.exp(np.log(cs[m]).mean())), float(q[1]), float(q[0]), float(q[2])))
    return out


def fit_shape(points, alpha=None):
    """alpha, C0 through (ppm, ratio) points; alpha held if given."""
    x = np.array([p[0] for p in points])
    y = np.log([p[1] for p in points])
    best = None
    for a0, c0 in ((0.3, 5), (0.5, 40), (1, 100)):
        if alpha is None:
            s = least_squares(lambda q: np.log(ratio(x, q[0], q[1])) - y, [a0, c0], bounds=([0.05, 0], [6, 5000]))
        else:
            s = least_squares(lambda q: np.log(ratio(x, alpha, q[0])) - y, [c0], bounds=([0], [5000]))
        if best is None or s.cost < best.cost:
            best = s
    a, c0 = (best.x if alpha is None else (alpha, best.x[0]))
    return float(a), float(c0), float((np.log(ratio(x, a, c0)) - y).std())


# ---------------------------------------------------------------- fit

def cmd_fit(a):
    conc = load_licor(a.folder)
    dname, drive = spec(a.folder, a.drive)
    wname, walk = spec(a.folder, a.walk)
    offset = a.offset if a.offset is not None else offset_search(drive, conc)
    print(f"LI-COR clock ahead by {offset} s (includes inlet delay)")
    cl_d, cl_w = licor_at(conc, drive, offset), licor_at(conc, walk, offset)
    walk_clean = walk.index >= pd.Timestamp(day(walk) + a.walk_clean)

    clean = load_survey(os.path.join(a.folder, a.bag_clean + ".csv")).iloc[:2]
    bag_pts = {}
    print("\nBag files (mean of the last 20 s)")
    for b in a.bag:
        name, _, level = b.partition("=")
        path = os.path.join(a.folder, name + ".csv")
        d = load_survey(path).iloc[-20:]
        print(f"  {name}  air blade {'yes' if has_air_blade(path) else 'no'}  {float(level):6.1f} ppm  "
              f"CH4 Rs {d.ch4_rs_ohm.mean():.0f}  LPG Rs {d.lpg_rs_ohm.mean():.0f}  {d.temp_c.mean():.1f} degC")
        for key, col, _ in CHANNELS:
            bag_pts.setdefault(key, []).append((float(level), float(d[col].mean() / clean[col].mean())))

    curve = dict(unit=a.unit, c_bg=C_BG, licor_offset_s=offset, t_long_s=T_LONG_S, channels={})
    series = {"walk": pd.DataFrame({"lat": walk.lat, "lon": walk.lon, "licor": cl_w}),
              "drive": pd.DataFrame({"lat": drive.lat, "lon": drive.lon, "licor": cl_d})}
    for key, col, label in CHANNELS:
        maker = CH4_MAKER_ALPHA if key == "ch4" else None
        alpha, c0 = (maker or 0.47), 20.0
        for _ in range(3):                       # shape and clean-air term depend on each other
            base = clean_air_model(drive, cl_d, col, alpha, c0)
            ref_d, ref_w = ema(cl_d, base["tau"]), ema(cl_w, base["tau"])
            r_d = measured_ratio(drive, col, base, ref_d < 2.6)
            r_w = measured_ratio(walk, col, base, walk_clean)
            b_d, b_w = bands(ref_d, r_d), [b for b in bands(ref_w, r_w) if b[0] > 5]
            pts = [(x, m) for x, m, *_ in b_d + b_w] + bag_pts[key]
            alpha, c0, rms = fit_shape(pts, maker)
        plume = ref_w > 5
        test = np.exp(np.median(np.log(r_w[plume] / ratio(ref_w[plume], alpha, c0))))
        ch = dict(alpha=alpha, c0=c0, **base, drive_bands=b_d, walk_bands=b_w, bags=bag_pts[key])
        if key == "ch4":
            ch["tolerance"] = [dict(alpha=t, c0=fit_shape(pts, t)[1]) for t in CH4_MAKER_TOL]
            ch["shallow"] = dict(alpha=0.30, c0=fit_shape(pts, 0.30)[1])
        curve["channels"][key] = ch
        print(f"\n{label}")
        print(f"  alpha {alpha:.3f}  C0 {c0:.1f} ppm  response time {base['tau']:.0f} s  "
              f"scatter of points about the curve {rms:.3f} (ln)")
        print("  Rs / Rs_clean at " + "  ".join(f"{c} ppm: {ratio(c, alpha, c0):.2f}" for c in (5, 10, 20, 50, 100)))
        print("  bags: " + "  ".join(f"{c:.1f} ppm: {v:.2f}" for c, v in bag_pts[key]))
        print(f"  walk plume, measured / curve (walk not used for the clean-air term): {test:.2f}")
        for name, r, ref in (("walk", r_w, ref_w), ("drive", r_d, ref_d)):
            est = ppm(r, alpha, c0)                      # kept as computed: may be zero or negative
            series[name][key + "_ppm"] = est
            err = np.log(np.clip(est, 0.3, None) / ref)  # floored at 0.3 ppm for this ratio only
            lo, hi = np.percentile(est[ref < 3], [5, 95])
            print(f"  {name}: typical factor from the LI-COR {np.exp(np.sqrt((err ** 2).mean())):.2f}, "
                  f"clean air reads {lo:.1f} to {hi:.1f} ppm")

    out = a.curve or os.path.join(HERE, f"licor_curve_{a.unit}.json")
    with open(out, "w") as f:
        json.dump(curve, f, indent=1)
    print("\nwrote", out)
    stem = os.path.join(MAPS, dname[:10])
    plot_curves(curve, stem + "_cal_curves.png")
    plot_check(series, stem + "_cal_check.png")
    for name, cell, zoom, pad in (("walk", 8, 18, 30), ("drive", 60, 15, 250)):
        cols = [("licor", "LI-COR")] + [(k + "_ppm", f"Unit {a.unit}, {lab.split(' (')[0]}") for k, _, lab in CHANNELS]
        plot_map(series[name], cols, cell, zoom, pad, (2, 100), f"{stem}_map_{name}.png",
                 f"{name.capitalize()}, {series[name].index[0]:%d %B %Y, %H:%M} to {series[name].index[-1]:%H:%M}")
    return curve, series


# ---------------------------------------------------------------- apply

def estimate(d, curve, clean_mask):
    """Estimated methane (ppm) for every second of survey d, both channels."""
    out = pd.DataFrame({"lat": d.lat, "lon": d.lon}, index=d.index)
    for key, col, _ in CHANNELS:
        ch = curve["channels"][key]
        r = measured_ratio(d, col, ch, clean_mask)
        out[key + "_ratio"] = r
        out[key + "_ppm"] = ppm(r, ch["alpha"], ch["c0"])
        if key == "ch4":
            alts = [ppm(r, t["alpha"], t["c0"]) for t in ch["tolerance"]]
            out["ch4_lo"], out["ch4_hi"] = np.minimum(*alts), np.maximum(*alts)
            out["ch4_shallow"] = ppm(r, ch["shallow"]["alpha"], ch["shallow"]["c0"])
    return out


def cmd_apply(a):
    curve = json.load(open(a.curve))
    if not has_air_blade(a.survey):
        print("warning: no airflow readings in this file, so it is not from a unit with an air blade")
    d = load_survey(a.survey)
    mask = (d.index >= pd.Timestamp(day(d) + a.clean[0])) & (d.index <= pd.Timestamp(day(d) + a.clean[1]))
    est = estimate(d, curve, mask)
    if a.start:
        est = est[day(d) + a.start:]
    if a.end:
        est = est[:day(d) + a.end]
    name =a.name or os.path.splitext(os.path.basename(a.survey))[0]
    print(f"lowest Rs / Rs_clean: CH4 channel {est.ch4_ratio.min():.2f}, LPG channel {est.lpg_ratio.min():.2f}")
    hot = est.ch4_ppm > a.pulse
    print(f"seconds above {a.pulse:g} ppm (CH4 channel): {int(hot.sum())}")
    for _, g in est[hot].groupby((hot != hot.shift()).cumsum()[hot]):
        if len(g) >= 5:
            print(f"  pulse {g.index[0]:%H:%M:%S}  {len(g):3d} s  peak {g.ch4_ppm.max():6.0f} ppm "
                  f"(maker's tolerance {g.ch4_lo.max():.0f} to {g.ch4_hi.max():.0f}, shallow slope "
                  f"{g.ch4_shallow.max():.0f}; LPG channel {g.lpg_ppm.max():.0f})")
    stem = os.path.join(MAPS, f"{d.index[0]:%Y-%m-%d}_{name}")
    plot_estimate(est, stem + "_ppm_time.png", name)
    hotspot = est[est.ch4_ppm > 20] if (est.ch4_ppm > 20).any() else est
    v = est.assign(ch4_ppm=np.clip(est.ch4_ppm, 2, None))
    plot_map(v, [("ch4_ppm", f"{name}, CH4 channel")], a.cell, a.zoom, 25, (2, 1000), stem + "_ppm_map.png",
             f"Estimated methane at the sensor, {d.index[0]:%d %B %Y}", frame=hotspot)


# ---------------------------------------------------------------- on-board prediction model

def cmd_onboard(a):
    import anomaly_core
    import replay
    curve = json.load(open(a.curve))
    ch = curve["channels"]["lpg"]
    conc = load_licor(a.folder)
    name, d = spec(a.folder, a.drive)
    raw = pd.read_csv(os.path.join(a.folder, name + ".csv"))
    cfg = replay.config(ANOM_STEP_T_RATE=1e9, ANOM_STEP_AH_RATE=1e9)      # hold-off removed
    o, events = anomaly_core.replay(replay.to_inputs(raw), cfg)
    shipped, _ = anomaly_core.replay(replay.to_inputs(raw), replay.config())
    v = raw.lpg_vout_mv.values
    rs = lambda mv: 40000.0 * (5000.0 - mv) / mv                          # RL 40k, Vc 5 V (main.cpp)
    t = pd.DatetimeIndex(pd.to_datetime(raw.utc_iso8601))
    df = pd.DataFrame({"onboard": ppm(rs(v) / rs(v - o["model_res"][:, 1]), ch["alpha"], ch["c0"]),
                       "running": ppm(rs(v) / rs(v - o["target"][:, 1]), ch["alpha"], ch["c0"]),
                       "ready": o["ready"].astype(float), "held": shipped["suppressed"].astype(float)},
                      index=t).resample("1s").mean().reindex(d.index).interpolate()
    cl = licor_at(conc, d, curve["licor_offset_s"])
    ref = ema(cl, ch["tau"])
    df["fitted"] = ppm(measured_ratio(d, "lpg_rs_ohm", ch, ref < 2.6), ch["alpha"], ch["c0"])
    m = df.ready > 0.5
    print(f"alarm held off for {100 * df.held[m].mean():.0f}% of ready time; "
          f"events with the hold-off removed: {len(events)}")
    print(f"{'clean-air level from':<28}{'typical factor':>15}{'correlation':>13}{'clean air reads':>18}")
    for key, label in (("fitted", "fit with the LI-COR"), ("onboard", "on-board prediction model"),
                       ("running", "running level only")):
        est = np.clip(df[key][m], 0.3, None)
        err = np.log(est / ref[m])
        lo, hi = np.percentile(est[ref[m] < 3], [5, 95])
        print(f"{label:<28}{np.exp(np.sqrt((err ** 2).mean())):>15.2f}"
              f"{np.corrcoef(np.log(est), np.log(ref[m]))[0, 1]:>13.2f}{lo:>11.1f} to {hi:.1f}")


# ---------------------------------------------------------------- figures

def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(MAPS, exist_ok=True)
    return plt


def plot_curves(curve, path):
    plt = _plt()
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.2))
    c = np.logspace(np.log10(C_BG), np.log10(200), 200)
    cx = np.logspace(np.log10(C_BG), 4.3, 300)
    for key, _, label in CHANNELS:
        ch = curve["channels"][key]
        col = COLOUR[key]
        axs[0].semilogx(c, ratio(c, ch["alpha"], ch["c0"]), color=col, lw=2, label=label + ", curve")
        for pts, mark, fill, name in ((ch["drive_bands"], "o", col, "drive, binned"),
                                      (ch["walk_bands"], "^", "white", "walk, binned")):
            x, m, lo, hi = map(np.array, zip(*pts))
            axs[0].errorbar(x, m, yerr=[m - lo, hi - m], fmt=mark, color=col, mfc=fill, ms=5, capsize=2, lw=1, label=name)
        bx, by = zip(*ch["bags"])
        for ax in axs:
            ax.plot(bx, by, "s", mfc="white", mec=col, ms=9, mew=2, label="gas bags" if ax is axs[0] else None)
        axs[1].loglog(cx, ratio(cx, ch["alpha"], ch["c0"]), color=col, lw=2, label=label)
        if key == "ch4":
            band = [ratio(cx, t["alpha"], t["c0"]) for t in ch["tolerance"]]
            axs[1].fill_between(cx, np.minimum(*band), np.maximum(*band), color=col, alpha=.2, lw=0,
                                label="maker's slope tolerance")
            axs[1].loglog(cx, ratio(cx, ch["shallow"]["alpha"], ch["shallow"]["c0"]), color=col, lw=1.2, ls="--",
                          label="CH4 channel, shallower slope (0.30)")
    axs[1].axvspan(200, 2e4, color="grey", alpha=.12, lw=0)
    axs[1].text(260, 1.02, "beyond the calibration", fontsize=8, color="#444", va="bottom")
    axs[0].set(xlim=(2, 200), ylim=(0, 1.12), xlabel="methane, ppm (LI-COR)",
               title=f"Unit {curve['unit']}: measured response, 2 to 200 ppm")
    axs[0].set_xticks([2, 5, 10, 20, 50, 100, 200], ["2", "5", "10", "20", "50", "100", "200"])
    axs[1].set(xlim=(2, 2e4), ylim=(0.07, 1.2), xlabel="methane, ppm", title="Carried beyond the calibration")
    axs[1].set_xticks([2, 10, 100, 1000, 10000], ["2", "10", "100", "1,000", "10,000"])
    axs[1].set_yticks([0.1, 0.2, 0.5, 1], ["0.1", "0.2", "0.5", "1"])
    for ax in axs:
        ax.set_ylabel("sensor resistance / resistance in clean air")
        ax.grid(alpha=.3, which="both")
        ax.legend(fontsize=8, loc="lower left", ncol=2 if ax is axs[0] else 1)
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)
    print("wrote", path)


PPM_FLOOR = -8.0                 # bottom of the ppm axis: clean-air error can read below zero


def ppm_axis(ax, top):
    """Even scale from PPM_FLOOR to 10 ppm, stretched (log) above. A plain log axis makes a
    wander of a few ppm about clean air look as large as a real plume, and cannot show zero."""
    ax.set_yscale("symlog", linthresh=10, linscale=1.2)
    ax.set_ylim(PPM_FLOOR, top)
    ticks = [t for t in (-5, 0, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000) if t <= top]
    ax.set_yticks(ticks, [f"{t:,}" for t in ticks])
    ax.set_yticks([], minor=True)
    ax.axhline(0, color="k", lw=.5, alpha=.4)
    ax.grid(alpha=.3)


def draw_ppm(ax, t, v, colour, label, floor=PPM_FLOOR, fade_below=None, **kw):
    """A ppm line with nothing clipped out of sight. Readings under fade_below are drawn
    faded, and readings at or under the axis floor are drawn as ticks along it; both are named
    in the legend."""
    v = np.asarray(v, float)
    solid = v >= (fade_below if fade_below else floor)
    ax.plot(t, np.where(solid, v, np.nan), color=colour, label=label, **kw)
    if fade_below:
        faint = (v > floor) & (v < fade_below)
        if faint.any():
            # one extra point each side so the faded line meets the solid one
            edge = faint | np.roll(faint, 1) | np.roll(faint, -1)
            ax.plot(t, np.where(edge & (v > floor), v, np.nan), color=colour, alpha=.3, lw=kw.get("lw", 1.2),
                        label=f"{label} below {fade_below:g} ppm: not reliable (faded)")
    under = v <= floor
    if under.any():
        ax.plot(np.asarray(t)[under], np.full(under.sum(), floor + 0.3), "|", color=colour, ms=5, alpha=.6,
                label=f"{label} at or below {floor:g} ppm, {int(under.sum())} s (ticks on the axis floor)")


def plot_check(series, path):
    plt = _plt()
    fig, axs = plt.subplots(2, 1, figsize=(11, 8))
    for ax, (name, df) in zip(axs, series.items()):
        ax.plot(df.index, df.licor, "k", lw=.8, label="LI-COR")
        for key, _, label in CHANNELS:
            draw_ppm(ax, df.index, df[key + "_ppm"].values, COLOUR[key], label.split(" (")[0],
                     fade_below=CH4_FLOOR_PPM if key == "ch4" else None, lw=1.2)
        ppm_axis(ax, max(200, float(df.licor.max()) * 1.3))
        ax.set_ylabel("methane, ppm (even scale to 10, stretched above)")
        ax.set_title(name.capitalize(), loc="left", fontsize=10)
        ax.legend(loc="upper right", fontsize=7, ncol=2)
    axs[1].set_xlabel("time, UTC (LI-COR clock moved onto the phone's)")
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)
    print("wrote", path)


def plot_estimate(est, path, title):
    plt = _plt()
    fig, ax = plt.subplots(figsize=(11, 4.2))
    band = est.ch4_ppm >= CH4_FLOOR_PPM
    ax.fill_between(est.index, est.ch4_lo.where(band), est.ch4_hi.where(band), color=COLOUR["ch4"], alpha=.25, lw=0)
    draw_ppm(ax, est.index, est.ch4_ppm.values, COLOUR["ch4"], "CH4 channel, maker's slope (band: its tolerance)",
             fade_below=CH4_FLOOR_PPM, lw=1.5)
    ax.plot(est.index, est.ch4_shallow.where(band), color=COLOUR["ch4"], lw=1, ls="--",
            label="CH4 channel, shallower slope (shown above 10 ppm)")
    draw_ppm(ax, est.index, est.lpg_ppm.values, COLOUR["lpg"], "LPG channel, straight extension", lw=1)
    top = max(100.0, float(np.nanmax([est.ch4_hi.max(), est.lpg_ppm.max()])) * 1.5)
    if top > 200:
        ax.axhspan(200, top, color="grey", alpha=.1, lw=0)
    ppm_axis(ax, top)
    ax.set(ylabel="estimated methane, ppm (even scale to 10, stretched above)", xlabel="time, UTC")
    ax.set_title(title, loc="left", fontsize=10); ax.legend(loc="upper left", fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)
    print("wrote", path)


def plot_map(df, cols, cell_m, zoom, pad_m, vrange, path, title, frame=None):
    """One panel per column: mean per hexagonal ground cell cell_m across, on satellite imagery."""
    plt = _plt()
    import contextily as cx
    from matplotlib.colors import LinearSegmentedColormap, LogNorm
    cmap = LinearSegmentedColormap.from_list("inferno_cut", plt.cm.inferno(np.linspace(0.22, 1.0, 256)))
    df = df.dropna(subset=["lat", "lon"])
    f = (frame if frame is not None else df).dropna(subset=["lat", "lon"])
    k = 1 / np.cos(np.radians(df.lat.mean()))            # Web Mercator units per ground metre
    merc = lambda lat, lon: (np.radians(lon) * 6378137.0,
                             np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)) * 6378137.0)
    x, y = merc(df.lat.values, df.lon.values)
    fx, fy = merc(f.lat.values, f.lon.values)
    x0, x1, y0, y1 = fx.min() - pad_m * k, fx.max() + pad_m * k, fy.min() - pad_m * k, fy.max() + pad_m * k
    aspect = 1.0 if len(cols) > 1 else 1.5
    if (x1 - x0) / (y1 - y0) < aspect:
        g = (aspect * (y1 - y0) - (x1 - x0)) / 2; x0 -= g; x1 += g
    else:
        g = ((x1 - x0) / aspect - (y1 - y0)) / 2; y0 -= g; y1 += g
    nx = max(int(round((x1 - x0) / (cell_m * k))), 2)
    ny = max(int(round((y1 - y0) / (cell_m * k * np.sqrt(3)))), 1)
    fig, axs = plt.subplots(1, len(cols), figsize=(5 * len(cols) if len(cols) > 1 else 9, 5.6), squeeze=False)
    for ax, (c, label) in zip(axs[0], cols):
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
        cx.add_basemap(ax, source=cx.providers.Esri.WorldImagery, zoom=zoom, attribution=False)
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
        hb = ax.hexbin(x, y, C=np.clip(df[c].values, vrange[0], None), reduce_C_function=np.mean, gridsize=(nx, ny),
                       extent=(x0, x1, y0, y1), cmap=cmap, norm=LogNorm(*vrange), linewidths=0, mincnt=1)
        ax.set_xticks([]); ax.set_yticks([]); ax.set_title(label, fontsize=10, loc="left")
        bar = 10 ** np.floor(np.log10((x1 - x0) / k / 3))
        bar = next((bar * m for m in (5, 2) if bar * m < (x1 - x0) / k / 2.5), bar)
        bx, by = x0 + 0.04 * (x1 - x0), y0 + 0.05 * (y1 - y0)
        ax.plot([bx, bx + bar * k], [by, by], color="white", lw=3, solid_capstyle="butt")
        ax.text(bx, by + 0.02 * (y1 - y0), f"{bar:g} m", color="white", fontsize=9, va="bottom")
    cb = fig.colorbar(hb, ax=axs, orientation="horizontal", fraction=0.045, pad=0.04, aspect=50)
    cb.set_label(f"methane, ppm (mean in each {cell_m:g} m cell)")
    ticks = [t for t in (2, 5, 10, 20, 50, 100, 200, 500, 1000) if vrange[0] <= t <= vrange[1]]
    cb.set_ticks(ticks); cb.set_ticklabels([str(t) for t in ticks])
    fig.suptitle(title, fontsize=12, x=0.02, ha="left")
    fig.savefig(path, dpi=120, bbox_inches="tight"); plt.close(fig)
    print("wrote", path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("fit")
    p.add_argument("folder")
    p.add_argument("--drive", required=True, help="name[@HH:MM:SS]")
    p.add_argument("--walk", required=True, help="name[@HH:MM:SS]")
    p.add_argument("--walk-clean", required=True, help="HH:MM:SS from which the walk is in clean air")
    p.add_argument("--bag", action="append", default=[], help="name=ppm, the unit's own bag files")
    p.add_argument("--bag-clean", required=True, help="file whose first seconds are the bags' clean-air reading")
    p.add_argument("--unit", required=True)
    p.add_argument("--offset", type=int, default=None, help="seconds the LI-COR clock is ahead; searched if not given")
    p.add_argument("--curve", default=None)
    p.set_defaults(fn=cmd_fit)
    p = sub.add_parser("apply")
    p.add_argument("survey")
    p.add_argument("--curve", required=True)
    p.add_argument("--clean", nargs=2, required=True, metavar="HH:MM:SS", help="a stretch in clean air")
    p.add_argument("--start", default=None, help="HH:MM:SS, drop everything before")
    p.add_argument("--end", default=None, help="HH:MM:SS, drop everything after")
    p.add_argument("--name", default=None)
    p.add_argument("--cell", type=float, default=4, help="map cell, metres")
    p.add_argument("--zoom", type=int, default=19)
    p.add_argument("--pulse", type=float, default=100, help="ppm above which a pulse is listed")
    p.set_defaults(fn=cmd_apply)
    p = sub.add_parser("onboard")
    p.add_argument("folder")
    p.add_argument("--curve", required=True)
    p.add_argument("--drive", required=True)
    p.set_defaults(fn=cmd_onboard)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
