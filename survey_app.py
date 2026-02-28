import streamlit as st
import math

def dms_to_decimal(d, m, s):
    return d + (m / 60) + (s / 3600)

def decimal_to_dms(decimal_deg):
    degrees = int(decimal_deg)
    remainder = abs(decimal_deg - degrees)
    minutes_full = remainder * 60
    minutes = int(minutes_full)
    seconds = (minutes_full - minutes) * 60
    return degrees, minutes, seconds

st.set_page_config(page_title="Full Survey Adjuster", layout="wide")
st.title("?? Geodetic Triangle Adjustment")

# --- SIDEBAR: INPUTS ---
with st.sidebar:
    st.header("1. Angles (DMS)")
    a_d = st.number_input("A Deg", value=60.0); a_m = st.number_input("A Min", value=0.0); a_s = st.number_input("A Sec", value=0.0)
    st.divider()
    b_d = st.number_input("B Deg", value=60.0); b_m = st.number_input("B Min", value=0.0); b_s = st.number_input("B Sec", value=0.0)
    st.divider()
    c_d = st.number_input("C Deg", value=60.0); c_m = st.number_input("C Min", value=0.0); c_s = st.number_input("C Sec", value=0.0)
    
    st.header("2. Constants")
    A_const = st.number_input("Earth Radius (A)", value=6371000.0)
    C_const = st.number_input("Side BC (C)", value=1000.0)
    
    st.header("3. Weights")
    wa = st.number_input("Weight Wa", value=1.0)
    wb = st.number_input("Weight Wb", value=1.0)
    wc = st.number_input("Weight Wc", value=1.0)

# --- CALCULATIONS ---
a = dms_to_decimal(a_d, a_m, a_s)
b = dms_to_decimal(b_d, b_m, b_s)
c = dms_to_decimal(c_d, c_m, c_s)

# Area (f) and Calculated Excess (E)
alpha = math.radians(b)
beta = math.radians(c)
f_area = 0.5 * (C_const**2) * (math.sin(alpha) * math.sin(beta)) / math.sin(alpha + beta)
E_calc_rad = f_area / (A_const**2 * math.sin(math.radians(a)))
E_calc_sec = E_calc_rad * 3600

# Misclosure
sum_angles = a + b + c
theoretical = 180 + (E_calc_sec / 3600)
misclosure_deg = sum_angles - theoretical
misclosure_sec = misclosure_deg * 3600

# Weighted Corrections
inv_wt_sum = (1/wa) + (1/wb) + (1/wc)
corr_deg = -misclosure_deg # Correction is usually negative misclosure

def get_adj(val, w):
    adj_deg = val + ((1/w) / inv_wt_sum) * corr_deg
    d, m, s = decimal_to_dms(adj_deg)
    return f"{d} deg {m}' {s:.3f}\""

# --- MAIN DISPLAY ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("Triangle Geometry")
    st.write(f"**Calculated Area (f):** {f_area:.3f}")
    st.write(f"**Spherical Excess (E):** {E_calc_sec:.6f} seconds")
    st.metric("Misclosure", f"{misclosure_sec:.3f} sec", delta_color="inverse")

with col2:
    st.subheader("Corrected Angles (DMS)")
    st.info("Adjusted based on your weights:")
    st.write(f"**A' :** {get_adj(a, wa)}")
    st.write(f"**B' :** {get_adj(b, wb)}")
    st.write(f"**C' :** {get_adj(c, wc)}")
