"""Prototype Streamlit: Deteksi Dini Risiko Dropout - Jaya Jaya Institut."""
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

st.set_page_config(page_title="Deteksi Dini Dropout", page_icon="🎓", layout="wide")


@st.cache_resource
def load_artifacts():
    model = joblib.load(BASE / "model" / "model.joblib")
    meta = json.loads((BASE / "model" / "metadata.json").read_text())
    return model, meta


model, meta = load_artifacts()
FEATURES, DEFAULTS, THRESHOLD = meta["features"], meta["defaults"], meta["threshold"]


def risk_level(p: float) -> str:
    return "Tinggi" if p >= 0.6 else ("Sedang" if p >= 0.3 else "Rendah")


def show_result(p: float):
    level = risk_level(p)
    color = {"Tinggi": "#D64545", "Sedang": "#E8A33D", "Rendah": "#3F9B6A"}[level]
    st.markdown(
        f"<div style='padding:18px;border-radius:12px;background:{color}1A;border-left:8px solid {color}'>"
        f"<div style='font-size:14px;color:#555'>Probabilitas dropout</div>"
        f"<div style='font-size:42px;font-weight:700;color:{color}'>{p:.0%}</div>"
        f"<div style='font-size:18px'>Tingkat risiko: <b style='color:{color}'>{level}</b></div></div>",
        unsafe_allow_html=True,
    )
    st.progress(min(float(p), 1.0))
    if p >= THRESHOLD:
        st.warning("Mahasiswa ini **diprediksi berisiko dropout**. Disarankan bimbingan akademik/konseling segera.")
    else:
        st.success("Mahasiswa ini **diprediksi aman** saat ini. Tetap lakukan pemantauan berkala.")


st.title("🎓 Deteksi Dini Risiko Dropout")
st.caption("Jaya Jaya Institut · Prototype model machine learning (Random Forest)")

tab1, tab2, tab3 = st.tabs(["👤 Prediksi Individu", "📂 Prediksi Massal (CSV)", "ℹ️ Tentang Model"])

# ------------------------------------------------------------------ individu
with tab1:
    st.write("Isi data mahasiswa di bawah ini. Fitur lain yang tidak ditampilkan memakai nilai tipikal (median/modus) dataset.")
    with st.form("form_single"):
        c1, c2, c3 = st.columns(3)
        with c1:
            st.subheader("Profil")
            course = st.selectbox("Program studi", list(COURSES), format_func=lambda k: COURSES[k],
                                  index=list(COURSES).index(9238))
            attendance = st.radio("Waktu kuliah", ["Siang", "Malam"], horizontal=True)
            gender = st.radio("Jenis kelamin", ["Perempuan", "Laki-laki"], horizontal=True)
            age = st.number_input("Usia saat mendaftar", 16, 70, 20)
            admission = st.number_input("Nilai masuk (0-200)", 0.0, 200.0, float(DEFAULTS["Admission_grade"]))
        with c2:
            st.subheader("Finansial")
            tuition = st.radio("Status SPP", ["Lunas / up to date", "Menunggak"], horizontal=True)
            debtor = st.radio("Status debitur", ["Bukan debitur", "Debitur"], horizontal=True)
            scholarship = st.radio("Penerima beasiswa", ["Tidak", "Ya"], horizontal=True)
        with c3:
            st.subheader("Akademik")
            s1e = st.number_input("Semester 1 - MK diambil", 0, 30, 6)
            s1v = st.number_input("Semester 1 - MK dievaluasi", 0, 50, 8)
            s1a = st.number_input("Semester 1 - MK lulus", 0, 30, 5)
            s1g = st.number_input("Semester 1 - rata-rata nilai (0-20)", 0.0, 20.0, 12.3)
            s2e = st.number_input("Semester 2 - MK diambil", 0, 30, 6)
            s2v = st.number_input("Semester 2 - MK dievaluasi", 0, 50, 8)
            s2a = st.number_input("Semester 2 - MK lulus", 0, 30, 5)
            s2g = st.number_input("Semester 2 - rata-rata nilai (0-20)", 0.0, 20.0, 12.2)
        submitted = st.form_submit_button("🔍 Prediksi risiko dropout", type="primary", use_container_width=True)

    if submitted:
        row = dict(DEFAULTS)
        row.update({
            "Course": course, "Daytime_evening_attendance": 1 if attendance == "Siang" else 0,
            "Gender": 1 if gender == "Laki-laki" else 0, "Age_at_enrollment": age, "Admission_grade": admission,
            "Tuition_fees_up_to_date": 1 if tuition.startswith("Lunas") else 0,
            "Debtor": 1 if debtor == "Debitur" else 0, "Scholarship_holder": 1 if scholarship == "Ya" else 0,
            "Curricular_units_1st_sem_enrolled": s1e, "Curricular_units_1st_sem_evaluations": s1v,
            "Curricular_units_1st_sem_approved": s1a, "Curricular_units_1st_sem_grade": s1g,
            "Curricular_units_2nd_sem_enrolled": s2e, "Curricular_units_2nd_sem_evaluations": s2v,
            "Curricular_units_2nd_sem_approved": s2a, "Curricular_units_2nd_sem_grade": s2g,
        })
        if s1a > s1e or s2a > s2e:
            st.error("Jumlah MK lulus tidak boleh melebihi MK yang diambil.")
        else:
            p = float(model.predict_proba(pd.DataFrame([row])[FEATURES])[0, 1])
            show_result(p)
            tips = []
            if row["Tuition_fees_up_to_date"] == 0:
                tips.append("SPP menunggak: tawarkan keringanan/cicilan atau beasiswa.")
            if s2e > 0 and s2a / s2e < 0.5:
                tips.append("Tingkat kelulusan MK semester 2 rendah: jadwalkan mentoring akademik dan remedial.")
            if row["Scholarship_holder"] == 0 and row["Debtor"] == 1:
                tips.append("Debitur tanpa beasiswa: evaluasi kelayakan bantuan finansial.")
            if tips:
                st.markdown("**Faktor yang perlu diperhatikan:**")
                for t in tips:
                    st.markdown(f"- {t}")

# ------------------------------------------------------------------ massal
with tab2:
    st.write("Unggah file CSV dengan kolom yang sama seperti dataset (36 fitur; kolom `Status` opsional). "
             "Pemisah `;` maupun `,` didukung.")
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
            out["Predicted_dropout"] = (proba >= THRESHOLD).astype(int)
            m1, m2, m3 = st.columns(3)
            m1.metric("Jumlah mahasiswa", len(out))
            m2.metric("Diprediksi berisiko", int(out["Predicted_dropout"].sum()))
            m3.metric("Risiko tinggi", int((out["Risk_level"] == "Tinggi").sum()))
            st.bar_chart(out["Risk_level"].value_counts().reindex(["Rendah", "Sedang", "Tinggi"]).fillna(0))
            show_cols = ["Risk_score", "Risk_level", "Predicted_dropout"] + [c for c in ["Course", "Age_at_enrollment"] if c in out]
            st.dataframe(out.sort_values("Risk_score", ascending=False)[show_cols], use_container_width=True, height=350)
            st.download_button("⬇️ Unduh hasil lengkap (CSV)", out.to_csv(index=False).encode("utf-8"),
                               "hasil_prediksi_dropout.csv", "text/csv")

# ------------------------------------------------------------------ tentang
with tab3:
    mt = meta["metrics_test"]
    st.subheader("Performa pada data test")
    a, b, c, d, e = st.columns(5)
    a.metric("ROC-AUC", f"{mt['roc_auc']:.2f}")
    b.metric("Recall Dropout", f"{mt['recall_dropout']:.2f}")
    c.metric("Precision Dropout", f"{mt['precision_dropout']:.2f}")
    d.metric("F1 Dropout", f"{mt['f1_dropout']:.2f}")
    e.metric("Akurasi", f"{mt['accuracy']:.2f}")
    st.write(f"Threshold prediksi: **{THRESHOLD:.2f}** (dipilih agar recall lebih diutamakan, karena melewatkan calon dropout lebih merugikan daripada memberi bimbingan ekstra).")
    st.subheader("Fitur paling berpengaruh")
    imp = pd.Series(meta["top_features"]).sort_values()
    st.bar_chart(imp, horizontal=True)
    st.info("Skor risiko adalah probabilitas statistik untuk membantu prioritas pendampingan, bukan keputusan final terhadap mahasiswa.")
