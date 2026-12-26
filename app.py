"""Streamlit entry point for local SEM profile review."""
import base64
import hashlib
from io import BytesIO
import math
from pathlib import Path

import numpy as np
from PIL import Image
import streamlit as st
from streamlit.components.v1 import declare_component
from matplotlib.figure import Figure

from sem_profile import load_field, sample, parse_peaks, review_png, csv_bytes
from t6a_pilot import DATA, tick_centres

st.set_page_config(page_title="LCF-FractoPy | SEM review", layout="wide")
picker = declare_component("sampling_line", path=str(Path(__file__).parent / "line_picker"))
st.markdown("""<style>
.block-container{padding-top:2.8rem;max-width:1550px}
[data-testid="stMetric"]{border-top:3px solid #15988b;padding:8px 0}
[data-testid="stMetricValue"]{font-size:1.55rem}
</style>""", unsafe_allow_html=True)
st.caption("LCF-FractoPy    /    QUANTITATIVE FRACTOGRAPHY")
st.title("SEM profile review")
st.write("Drag across the ridges, check the peaks, then export the projected gaps.")
with st.sidebar:
    st.header("Image source")
    demo = st.radio("Source", ["T6A examples", "Upload TIFF"], label_visibility="collapsed")
    if demo == "T6A examples":
        choices = {"e":"E · Candidate striations", "a":"A · Overview", "b":"B · Beach marks",
                   "c":"C · Planar region", "d":"D · Granular region"}
        letter = st.selectbox("Al 6063 · T6A", list(choices), format_func=choices.get)
        file = DATA / f"Figure8_{letter}.tif"
        raw = file.read_bytes()
        name = file.name
    else:
        letter = None
        file = st.file_uploader("Grayscale TIFF · 8 or 16 bit", type=["tif", "tiff"])
        if not file:
            st.info("Select a single-frame TIFF to start.")
            st.stop()
        raw, name = file.getvalue(), file.name
    digest = hashlib.sha256(raw).hexdigest()
    try:
        image, footer, meta = load_field(raw)
    except (ValueError, OSError, TypeError, Image.DecompressionBombError, SyntaxError) as exc:
        st.error(f"Cannot read this TIFF. {exc}")
        st.stop()
    h, w = image.shape
    st.caption(f"{w} × {h} field · {8*image.itemsize} bit · {name}")
    st.subheader("Calibration")
    modes = []
    if meta:
        modes.append("TESCAN metadata")
        st.caption(f"Metadata · {meta:.6g} µm/px")
    bar_scale = None
    if footer is not None:
        st.image(footer.astype(float) / 65535, caption="Instrument strip excluded from sampling")
        if letter:
            ticks = tick_centres(footer)
            um = dict(a=1000,b=100,c=100,d=200,e=20)[letter]
            bar_scale = um/(ticks[1]-ticks[0])
            modes.insert(0, "Demo scale bar")
            st.caption(f"{um} µm over {ticks[1]-ticks[0]:g} px · {bar_scale:.6g} µm/px")
    method = st.selectbox("Scale source", modes + ["Manual scale bar"])
    if method == "Manual scale bar":
        um = st.number_input("Known length (µm)", min_value=0., value=0., format="%.6f", key="um"+digest)
        px = st.number_input("Bar length (px)", min_value=0., value=0., key="px"+digest)
        if not um or not px or not math.isfinite(um/px) or um/px <= 0:
            st.info("Enter both lengths. Use square pixels only.")
            st.stop()
        scale = um/px
    else:
        scale = meta if method == "TESCAN metadata" else bar_scale
    st.subheader("Peak detection")
    half = st.slider("Strip half-width (px)", 0, 10, 2)
    prominence = st.slider("Minimum prominence", 1, 100, 20)
    distance = st.slider("Minimum gap (px)", 1, 40, 5)
    st.caption("The strip averages 2 × half-width + 1 profiles. A broader strip can merge details.")
    reset = st.button("Reset line and edits")

state = st.session_state
source = (digest, letter)
if reset or state.get("source_id") != source:
    state.source_id = source
    state.line = (285,295,47.,130) if letter == "e" else (w//4,h//2,0.,w//2)
    state.version = state.get("version", 0)+1
    state.preset = letter == "e"
version = str(state.version)
left, right = st.columns([.85,1.4], gap="large")
with left:
    st.subheader("01   Sampling field")
    st.caption("Drag from the gold start point or anywhere in the field. Use a line normal to the local ridges.")
    with st.expander("Line coordinates and angle", expanded=False):
        x0,y0,a0,n0 = state.line
        x = st.number_input("Start x", 0, w-1, x0, key="x"+version)
        y = st.number_input("Start y", 0, h-1, y0, key="y"+version)
        angle = st.number_input("Angle clockwise from right (°)", -180., 180., a0, step=1., key="a"+version)
        count = st.number_input("Samples at 1 px steps", 8, int(math.hypot(w,h))+1, n0, key="n"+version)
    rad = math.radians(angle)
    buf = BytesIO()
    Image.fromarray((image >> 8).astype("uint8") if image.itemsize==2 else image).save(buf,format="PNG")
    event = picker(src="data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode(),
                   a=[x,y], b=[x+(count-1)*math.cos(rad), y+(count-1)*math.sin(rad)],
                   key="pick"+version, default=None)
    if event:
        u,v = event["a"]
        dx,dy = event["b"][0]-u,event["b"][1]-v
        state.line = (u,v,math.degrees(math.atan2(dy,dx)),int(math.hypot(dx,dy))+1)
        state.version += 1
        state.preset = False
        st.rerun()
    st.caption(f"Start ({x}, {y}) · {angle:.1f}° · {count-1} px long")
    st.info("Contrast peaks can come from several surface features. Check ridge identity and direction before interpreting spacing. No crack growth rate is inferred.")
with right:
    st.subheader("02   Review peaks")
    try:
        xy, signal, peaks = sample(image, (x,y), angle, count, half, prominence, distance)
    except ValueError as exc:
        st.warning(str(exc))
        st.stop()
    bounds = (38,120) if state.preset and count == 130 else (0,count-1)
    window = st.slider("Review window (px)", 0, count-1, bounds, key=f"range{version}-{count}")
    lo,hi = window
    candidates = peaks[(peaks>=lo)&(peaks<=hi)]
    settings = dict(sha256=digest,um_per_px=scale,scale_source=method,start_x=x,start_y=y,
                    angle_deg=angle,samples=count,half_width=half,prominence=prominence,
                    min_gap=distance,window_start=lo,window_end=hi)
    editkey = "peaks"+str((state.version,x,y,angle,count,half,prominence,distance,window))
    auto = ", ".join(map(str,candidates))
    if st.button("Restore detected peaks") or editkey not in state:
        state[editkey] = auto
    edits = st.text_input("Peak positions (px) · add or delete comma-separated indices", key=editkey)
    try:
        selected = parse_peaks(edits, lo, hi)
    except ValueError:
        st.warning("Enter distinct whole pixel indices inside the review window, separated by commas.")
        st.stop()
    if not np.array_equal(selected,candidates):
        st.caption("Manual edit active. Detected positions were " + (auto or "empty"))
    gaps = np.diff(selected)*scale
    metrics = st.columns(3)
    metrics[0].metric("Intervals", len(gaps))
    metrics[1].metric("Mean gap", f"{gaps.mean():.3f} µm" if gaps.size else "—")
    metrics[2].metric("Sample SD", f"{gaps.std(ddof=1):.3f} µm" if gaps.size>1 else "—")
    png = review_png(image,xy,signal,selected,window,scale,digest[:10])
    st.image(png, width="stretch")
    if not gaps.size:
        st.warning("At least two peaks are needed for a gap. Adjust detection or enter positions above.")
    else:
        with st.expander("Gap distribution and individual measurements"):
            st.write(f"Median {np.median(gaps):.4g} µm · Range {min(gaps):.4g}–{max(gaps):.4g} µm")
            fig = Figure(figsize=(6,2.3),layout="constrained")
            ax = fig.subplots()
            ax.hist(gaps,bins="auto",color="#147e77",edgecolor="white")
            ax.set(xlabel="Projected gap (µm)",ylabel="Count")
            st.pyplot(fig)
            st.dataframe({"Start (px)":selected[:-1],"End (px)":selected[1:],"Gap (µm)":gaps})
    st.caption("Changing the line, window or detection settings resets manual edits. Save your review first.")
    downloads = st.columns(2)
    downloads[0].download_button("Download profile CSV",csv_bytes(xy,signal,candidates,selected,settings),
                                 digest[:10]+".csv","text/csv")
    downloads[1].download_button("Download annotated PNG",png,digest[:10]+".png","image/png")
