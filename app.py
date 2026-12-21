"""Prototype Streamlit: deteksi dini risiko dropout mahasiswa Jaya Jaya Institut.

Form isian memakai fitur yang sama persis dengan MODEL_FEATURES pada notebook (dibaca dari model/metadata.json).
"""
import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

BASE = Path(__file__).parent

COURSES = {
    33: "Biofuel Production Technologies", 171: "Animation and Multimedia Design", 8014: "Social Service (evening)",
    9003: "Agronomy", 9070: "Communication Design", 9085: "Veterinary Nursing", 9119: "Informatics Engineering",
    9130: "Equinculture", 9147: "Management", 9238: "Social Service", 9254: "Tourism", 9500: "Nursing",
    9556: "Oral Hygiene", 9670: "Advertising and Marketing Management", 9773: "Journalism and Communication",
    9853: "Basic Education", 9991: "Management (evening)",
}
APP_MODES = {
    1: "1st phase - general contingent", 2: "Ordinance 612/93", 5: "1st phase - special contingent (Azores)",
    7: "Holders of other higher courses", 10: "Ordinance 854-B/99", 15: "International student (bachelor)",
    16: "1st phase - special contingent (Madeira)", 17: "2nd phase - general contingent",
    18: "3rd phase - general contingent", 26: "Ordinance 533-A/99 b2 (different plan)",
    27: "Ordinance 533-A/99 b3 (other institution)", 39: "Over 23 years old", 42: "Transfer", 43: "Change of course",
    44: "Technological specialization diploma holders", 51: "Change of institution/course",
    53: "Short cycle diploma holders", 57: "Change of institution/course (international)",
}
MARITAL = {1: "Lajang", 2: "Menikah", 3: "Duda/Janda", 4: "Bercerai", 5: "Hidup bersama (de facto)", 6: "Berpisah secara hukum"}

st.set_page_config(page_title="Deteksi Dini Dropout", page_icon="🎓", layout="wide")


@st.cache_resource
def load_artifacts():
    model = joblib.load(BASE / "model" / "dropout_pipeline.joblib")
    meta = json.loads((BASE / "model" / "metadata.json").read_text())
    return model, meta


model, meta = load_artifacts()
FEATURES = meta["model_features"]
THRESHOLD = meta["threshold"]
HIGH_CUTOFF = meta["high_risk_cutoff"]


def risk_level(p: float) -> str:
    """Selaras dengan notebook dan dashboard: Rendah < threshold <= Sedang < batas tinggi <= Tinggi."""
    if p < THRESHOLD:
        return "Rendah"
    return "Sedang" if p < HIGH_CUTOFF else "Tinggi"


COLORS = {"Rendah": "#3F9B6A", "Sedang": "#E8A33D", "Tinggi": "#D64545"}
ADVICE = {
    "Rendah": "Skor di bawah ambang. Tetap pantau secara berkala.",
    "Sedang": "Diprediksi berisiko. Jadwalkan pendampingan akademik atau konseling.",
    "Tinggi": "Diprediksi berisiko tinggi. Prioritaskan bimbingan segera (dosen wali/konselor).",
}


def show_result(p: float):
    level = risk_level(p)
    color = COLORS[level]
    st.markdown(
        f"<div style='padding:18px;border-radius:12px;background:{color}1A;border-left:8px solid {color}'>"
        f"<div style='font-size:14px;color:#555'>Skor risiko dropout</div>"
        f"<div style='font-size:42px;font-weight:700;color:{color}'>{p:.0%}</div>"
        f"<div style='font-size:18px'>Tingkat risiko: <b style='color:{color}'>{level}</b></div></div>",
        unsafe_allow_html=True,
    )
    st.progress(min(float(p), 1.0))
    (st.success if level == "Rendah" else st.warning)(ADVICE[level])


st.title("🎓 Deteksi Dini Risiko Dropout")
st.caption(f"Jaya Jaya Institut · Model: {meta['model_name']} · dipakai pada {meta['usage_time']}")

tab1, tab2, tab3 = st.tabs(["👤 Prediksi Individu", "📂 Prediksi Massal (CSV)", "ℹ️ Tentang Model"])

# ------------------------------------------------------------------ individu
with tab1:
    st.write(f"Isi {len(FEATURES)} data berikut. Data semester 1 diambil dari hasil akhir semester 1 mahasiswa tersebut.")
    with st.form("form_single"):
        c1, c2, c3 = st.columns(3)
        with c1:
            st.subheader("Pendaftaran")
            course = st.selectbox("Program studi (Course)", list(COURSES), format_func=lambda k: COURSES[k], index=list(COURSES).index(9238))
            app_mode = st.selectbox("Jalur pendaftaran (Application_mode)", list(APP_MODES), format_func=lambda k: APP_MODES[k])
            marital = st.selectbox("Status pernikahan (Marital_status)", list(MARITAL), format_func=lambda k: MARITAL[k])
            attendance = st.radio("Waktu kuliah", ["Siang", "Malam"], horizontal=True)
            gender = st.radio("Jenis kelamin", ["Perempuan", "Laki-laki"], horizontal=True)
            displaced = st.radio("Displaced", ["Tidak", "Ya"], horizontal=True)
            age = st.number_input("Usia saat mendaftar", 16, 70, 20)
            admission = st.number_input("Nilai masuk (0-200)", 0.0, 200.0, 127.0)
        with c2:
            st.subheader("Finansial")
            tuition = st.radio("Status SPP", ["Lunas", "Menunggak"], horizontal=True)
            debtor = st.radio("Status debitur", ["Bukan debitur", "Debitur"], horizontal=True)
            scholarship = st.radio("Penerima beasiswa", ["Tidak", "Ya"], horizontal=True)
        with c3:
            st.subheader("Semester 1")
            s1e = st.number_input("MK diambil", 0, 30, 6)
            s1v = st.number_input("MK dievaluasi", 0, 50, 8)
            s1a = st.number_input("MK lulus", 0, 30, 5)
            s1g = st.number_input("Nilai rata-rata (0-20)", 0.0, 20.0, 12.0)
        submitted = st.form_submit_button("🔍 Prediksi risiko dropout", type="primary", use_container_width=True)

    if submitted:
        if s1a > s1e:
            st.error("Jumlah MK lulus tidak boleh melebihi MK yang diambil.")
        else:
            row = {
                "Course": course, "Application_mode": app_mode, "Marital_status": marital,
                "Tuition_fees_up_to_date": int(tuition == "Lunas"), "Scholarship_holder": int(scholarship == "Ya"),
                "Debtor": int(debtor == "Debitur"), "Gender": int(gender == "Laki-laki"), "Displaced": int(displaced == "Ya"),
                "Daytime_evening_attendance": int(attendance == "Siang"),
                "Age_at_enrollment": age, "Admission_grade": admission,
                "Curricular_units_1st_sem_enrolled": s1e, "Curricular_units_1st_sem_evaluations": s1v,
                "Curricular_units_1st_sem_approved": s1a, "Curricular_units_1st_sem_grade": s1g,
            }
            p = float(model.predict_proba(pd.DataFrame([row])[FEATURES])[0, 1])
            show_result(p)
            notes = []
            if tuition == "Menunggak":
                notes.append("SPP menunggak: tawarkan cicilan, keringanan, atau beasiswa.")
            if s1e > 0 and s1a / s1e < 0.5:
                notes.append("Kurang dari separuh MK semester 1 lulus: tawarkan mentoring dan remedial.")
            if scholarship == "Tidak" and debtor == "Debitur":
                notes.append("Debitur tanpa beasiswa: tinjau kelayakan bantuan keuangan.")
            if notes:
                st.markdown("**Hal yang perlu diperhatikan:**")
                for n in notes:
                    st.markdown(f"- {n}")
            st.caption("Skor adalah probabilitas statistik untuk membantu prioritas pendampingan, bukan keputusan final.")

# ------------------------------------------------------------------ massal
with tab2:
    st.write("Unggah CSV yang memuat kolom berikut (kolom lain diabaikan; pemisah `;` atau `,` didukung):")
    st.code(", ".join(FEATURES), language="text")
    up = st.file_uploader("Pilih file CSV", type="csv")
    if up is not None:
        raw = pd.read_csv(up, sep=None, engine="python")
        raw.columns = raw.columns.str.replace("\ufeff", "", regex=False).str.strip()
        missing = [c for c in FEATURES if c not in raw.columns]
        if missing:
            st.error(f"Kolom berikut tidak ditemukan: {', '.join(missing)}")
        else:
            proba = model.predict_proba(raw[FEATURES])[:, 1]
            out = raw.copy()
            out["Risk_score"] = proba.round(3)
            out["Risk_level"] = [risk_level(p) for p in proba]
            m1, m2, m3 = st.columns(3)
            m1.metric("Jumlah mahasiswa", len(out))
            m2.metric("Diprediksi berisiko (Sedang + Tinggi)", int((out["Risk_level"] != "Rendah").sum()))
            m3.metric("Risiko Tinggi", int((out["Risk_level"] == "Tinggi").sum()))
            st.bar_chart(out["Risk_level"].value_counts().reindex(["Rendah", "Sedang", "Tinggi"]).fillna(0))
            show = ["Risk_score", "Risk_level"] + [c for c in ["Course", "Application_mode", "Age_at_enrollment"] if c in out]
            st.dataframe(out.sort_values("Risk_score", ascending=False)[show], use_container_width=True, height=350)
            st.download_button("⬇️ Unduh hasil lengkap (CSV)", out.to_csv(index=False).encode("utf-8"),
                               "hasil_prediksi_dropout.csv", "text/csv")

# ------------------------------------------------------------------ tentang
with tab3:
    t = meta["test"]
    st.subheader("Performa pada data uji")
    st.caption(f"{meta['n_test']} mahasiswa ({meta['n_test_dropout']} Dropout), proporsi kelas asli, threshold {THRESHOLD:.2f}")
    cols = st.columns(5)
    for col, (label, key) in zip(cols, [("Recall Dropout", "recall"), ("Precision Dropout", "precision"), ("F1 Dropout", "f1"),
                                        ("ROC-AUC", "roc_auc"), ("PR-AUC", "pr_auc")]):
        col.metric(label, f"{t[key]:.3f}")
    st.write(
        f"Model dilatih hanya pada mahasiswa berstatus **Dropout** dan **Graduate**. Mahasiswa **Enrolled** tidak dilatih karena "
        f"hasil akhirnya belum diketahui. Model memakai data pendaftaran, finansial, dan **{meta['usage_time']}**."
    )
    st.write(f"Tingkat risiko: **Rendah** (skor < {THRESHOLD:.2f}), **Sedang** ({THRESHOLD:.2f} sampai < {HIGH_CUTOFF:.2f}), **Tinggi** (>= {HIGH_CUTOFF:.2f}).")
    st.subheader("Fitur yang paling berkontribusi pada prediksi")
    st.bar_chart(pd.Series(meta["importance_top"]).sort_values(), horizontal=True)
    st.info("Fitur penting menunjukkan kontribusi pada prediksi, bukan penyebab dropout. Skor dipakai sebagai alat bantu prioritas bimbingan.")
