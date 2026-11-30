from datetime import date, datetime, timedelta

import pandas as pd
import streamlit as st

try:
    from . import db
except ImportError:
    import db

st.set_page_config(page_title="Fitness Takip Sistemi", page_icon="🏋️", layout="wide")

GENDER_TR = {"Male": "Erkek", "Female": "Kadın", "Other": "Diğer"}
MEAL_TR = {"Breakfast": "Kahvaltı", "Lunch": "Öğle", "Dinner": "Akşam",
           "Snack": "Ara öğün", "Other": "Diğer"}
COLS = {
    "user_id": "Kullanıcı No", "first_name": "Ad", "last_name": "Soyad", "address": "Adres",
    "age": "Yaş", "gender": "Cinsiyet", "activity_id": "Aktivite No",
    "activity_name": "Aktivite", "program_id": "Program No", "program_name": "Program",
    "start_date": "Başlangıç", "end_date": "Bitiş", "order_no": "Sıra",
    "activity_detail_id": "Kayıt No", "activity_date": "Tarih",
    "duration_minutes": "Süre (dk)", "intensity_rpe": "RPE", "heart_rate": "Nabız",
    "meal_id": "Öğün No", "meal_type": "Öğün", "calories": "Kalori", "meal_date": "Tarih",
    "seans_sayisi": "Seans Sayısı", "toplam_sure": "Toplam Süre (dk)",
    "ort_rpe": "Ort. RPE", "max_nabiz": "Maks. Nabız", "gun": "Gün",
    "toplam_kcal": "Toplam kcal",
}


def load(fn, *args):
    try:
        return fn(*args)
    except db.DBError as e:
        st.error(str(e))
        return pd.DataFrame()


def show(df):
    if df.empty:
        st.info("Kayıt bulunamadı.")
        return
    df = df.copy()
    for c in df.columns:
        if "date" in c or c == "gun":
            df[c] = pd.to_datetime(df[c]).dt.strftime("%d.%m.%Y")
    if "gender" in df:
        df["gender"] = df["gender"].map(GENDER_TR).fillna(df["gender"])
    if "meal_type" in df:
        df["meal_type"] = df["meal_type"].map(MEAL_TR).fillna(df["meal_type"])
    if "ort_rpe" in df:
        df["ort_rpe"] = df["ort_rpe"].astype(float).round(1)
    st.dataframe(df.rename(columns=COLS), use_container_width=True, hide_index=True)


def act(fn, *args, ok="İşlem başarılı."):
    try:
        fn(*args)
        st.success(ok)
        return True
    except db.DBError as e:
        st.error(str(e))
        return False


def pick(label, df, id_col, text, key):
    if df.empty:
        st.info(f"{label}: seçilebilecek kayıt yok.")
        return None
    labels = {r[id_col]: text(r) for _, r in df.iterrows()}
    return st.selectbox(label, df[id_col].tolist(), format_func=lambda i: labels[i], key=key)


def user_text(r):
    return f"{r['first_name']} {r['last_name']} ({r['user_id']})"


def program_text(r):
    return f"#{r['program_id']} {r['program_name']} ({r['start_date']:%d.%m.%Y} - {r['end_date']:%d.%m.%Y})"


st.title("🏋️ Fitness Takip Sistemi")
tab_dash, tab_users, tab_prog, tab_log, tab_meal = st.tabs(
    ["📊 Raporlar & Dashboard", "👤 Kullanıcılar", "📋 Programlar & Adımlar",
     "💪 Egzersiz Kayıtları", "🍽️ Beslenme"])

# ============================================================ 1. DASHBOARD
with tab_dash:
    try:
        n = db.summary_counts()
        c = st.columns(5)
        c[0].metric("Kullanıcı", n["users"])
        c[1].metric("Program", n["programs"])
        c[2].metric("Egzersiz Seansı", n["sessions"])
        c[3].metric("Öğün", n["meals"])
        c[4].metric("Toplam kcal", f"{n['kcal']:,}")
    except db.DBError as e:
        st.error(str(e))

    st.subheader("Program ve Sıralı Aktivite Takvimi")
    show(load(db.report_schedule))

    st.subheader("Kullanıcı Egzersiz Özeti")
    d1, d2 = st.columns(2)
    start = d1.date_input("Başlangıç", date.today() - timedelta(days=365), key="rep_s")
    end = d2.date_input("Bitiş", date.today(), key="rep_e")
    if start > end:
        st.error("Başlangıç tarihi bitişten sonra olamaz.")
    else:
        show(load(db.report_user_summary, start, end))

    st.subheader("Günlük Beslenme Raporu")
    min_kcal = st.number_input("Minimum günlük kcal", 1, 20000, 1000, 100, key="rep_kcal")
    show(load(db.report_daily_calories, int(min_kcal)))

    st.subheader("Henüz Gerçekleştirilmemiş Program Adımları")
    show(load(db.report_pending_steps))

# ============================================================ 2. KULLANICILAR
with tab_users:
    st.subheader("Kullanıcı Ekle")
    with st.form("user_add", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        uid = c1.text_input("Kullanıcı No (11 rakam)", max_chars=11)
        fn = c2.text_input("Ad", max_chars=50)
        ln = c3.text_input("Soyad", max_chars=50)
        addr = st.text_input("Adres", max_chars=255)
        c4, c5 = st.columns(2)
        age = c4.number_input("Yaş", 1, 120, 25)
        gender = c5.selectbox("Cinsiyet", db.GENDERS, format_func=GENDER_TR.get)
        if st.form_submit_button("Ekle"):
            act(db.add_user, uid.strip(), fn.strip(), ln.strip(), addr.strip(),
                int(age), gender, ok="Kullanıcı eklendi.")

    users = load(db.users_df)

    st.subheader("Kullanıcı Güncelle / Sil")
    sel = pick("Kullanıcı", users, "user_id", user_text, "u_sel")
    if sel is not None:
        r = users[users["user_id"] == sel].iloc[0]
        with st.form(f"user_upd_{sel}"):
            c1, c2 = st.columns(2)
            nf = c1.text_input("Ad", r["first_name"], max_chars=50)
            nl = c2.text_input("Soyad", r["last_name"], max_chars=50)
            na = st.text_input("Adres", r["address"] or "", max_chars=255)
            c3, c4 = st.columns(2)
            nage = c3.number_input("Yaş", 1, 120, int(r["age"]))
            ng = c4.selectbox("Cinsiyet", db.GENDERS, index=db.GENDERS.index(r["gender"]),
                              format_func=GENDER_TR.get)
            if st.form_submit_button("Güncelle"):
                act(db.update_user, sel, nf.strip(), nl.strip(), na.strip(), int(nage), ng,
                    ok="Kullanıcı güncellendi.")
        confirm = st.checkbox("Silmeyi onaylıyorum", key=f"u_del_ok_{sel}")
        if st.button("Kullanıcıyı Sil", disabled=not confirm):
            act(db.delete_user, sel, ok="Kullanıcı silindi.")

    st.subheader("Kullanıcı Listesi")
    show(load(db.users_df))

# ================================================== 3. PROGRAMLAR & ADIMLAR
with tab_prog:
    st.subheader("Aktivite Kataloğu")
    with st.form("act_add", clear_on_submit=True):
        an = st.text_input("Aktivite adı", max_chars=100)
        if st.form_submit_button("Aktivite Ekle"):
            act(db.add_activity, an.strip(), ok="Aktivite eklendi.")
    activities = load(db.activities_df)
    show(activities)

    st.subheader("Kullanıcıya Program Ekle")
    users_p = load(db.users_df)
    pu = pick("Kullanıcı", users_p, "user_id", user_text, "p_user")
    if pu is not None:
        with st.form("prog_add", clear_on_submit=True):
            pn = st.text_input("Program adı", max_chars=100)
            c1, c2 = st.columns(2)
            ps = c1.date_input("Başlangıç", date.today())
            pe = c2.date_input("Bitiş", date.today() + timedelta(days=30))
            if st.form_submit_button("Program Ekle"):
                act(db.add_program, pu, pn.strip(), ps, pe, ok="Program eklendi.")

    st.subheader("Program Bitiş Tarihini Uzat")
    all_prog = load(db.programs_df)
    ep = pick("Program", all_prog, "program_id",
              lambda r: f"#{r['program_id']} {r['program_name']} - {r['first_name']} {r['last_name']} "
                        f"(bitiş {r['end_date']:%d.%m.%Y})", "ext_prog")
    if ep is not None:
        cur_end = all_prog[all_prog["program_id"] == ep].iloc[0]["end_date"].date()
        new_end = st.date_input("Yeni bitiş tarihi", cur_end + timedelta(days=7), key=f"ext_{ep}")
        if st.button("Süreyi Uzat"):
            act(db.extend_program, ep, new_end, ok="Bitiş tarihi güncellendi.")

    st.subheader("Programa Sıralı Adım Ekle / Sil")
    all_prog = load(db.programs_df)
    sp = pick("Program", all_prog, "program_id",
              lambda r: f"#{r['program_id']} {r['program_name']} - {r['first_name']} {r['last_name']}",
              "step_prog")
    if sp is not None:
        c1, c2, c3 = st.columns([2, 1, 1])
        with c1:
            sa = pick("Aktivite", activities, "activity_id", lambda r: r["activity_name"],
                      f"step_act_{sp}")
        try:
            default_ord = db.next_order_no(sp)
        except db.DBError as e:
            st.error(str(e))
            default_ord = 1
        so = c2.number_input("Sıra no", 1, 1000, default_ord, key=f"step_ord_{sp}")
        c3.write("")
        c3.write("")
        if c3.button("Adım Ekle") and sa is not None:
            act(db.add_step, sp, int(so), sa, ok="Adım eklendi.")
        steps = load(db.steps_df, sp)
        show(steps)
        if not steps.empty:
            dn = st.selectbox("Silinecek adım (sıra no)", steps["order_no"].tolist(),
                              key=f"step_del_{sp}")
            if st.button("Adımı Sil"):
                act(db.delete_step, sp, int(dn), ok="Adım silindi.")

    st.subheader("Tüm Programlar")
    show(load(db.programs_df))

# ============================================================ 4. EGZERSİZ
with tab_log:
    st.subheader("Egzersiz Kaydı Ekle")
    lu = pick("Kullanıcı", load(db.users_df), "user_id", user_text, "log_user")
    lp = ls = None
    if lu is not None:
        progs = load(db.programs_df, lu)
        lp = pick("Program", progs, "program_id", program_text, f"log_prog_{lu}")
    if lp is not None:
        steps = load(db.steps_df, lp)
        ls = pick("Program Adımı", steps, "order_no",
                  lambda r: f"{r['order_no']}. {r['activity_name']}", f"log_step_{lp}")
        prow = progs[progs["program_id"] == lp].iloc[0]
        smin, smax = prow["start_date"].date(), prow["end_date"].date()
        if ls is not None:
            with st.form(f"log_add_{lp}"):
                ad = st.date_input("Tarih", smin, min_value=smin, max_value=smax)
                c1, c2, c3 = st.columns(3)
                dur = c1.number_input("Süre (dk)", 1, 1000, 30)
                rpe = c2.number_input("RPE (1-10)", 1, 10, 5)
                hr = c3.number_input("Nabız (1-250)", 1, 250, 120)
                if st.form_submit_button("Kaydet"):
                    act(db.add_log, lp, int(ls), ad, int(dur), int(rpe), int(hr),
                        ok="Egzersiz kaydı eklendi.")

    logs = load(db.logs_df)

    st.subheader("Kayıt Güncelle / Sil")
    lid = pick("Kayıt", logs, "activity_detail_id",
               lambda r: f"#{r['activity_detail_id']} {r['first_name']} {r['last_name']} - "
                         f"{r['program_name']} / {r['activity_name']} ({r['activity_date']:%d.%m.%Y})",
               "log_sel")
    if lid is not None:
        r = logs[logs["activity_detail_id"] == lid].iloc[0]
        with st.form(f"log_upd_{lid}"):
            c1, c2, c3 = st.columns(3)
            nd = c1.number_input("Süre (dk)", 1, 1000, int(r["duration_minutes"]))
            nr = c2.number_input("RPE", 1, 10, int(r["intensity_rpe"]))
            nh = c3.number_input("Nabız", 1, 250, int(r["heart_rate"]))
            if st.form_submit_button("Güncelle"):
                act(db.update_log, lid, int(nd), int(nr), int(nh), ok="Kayıt güncellendi.")
        if st.button("Kaydı Sil", key=f"log_del_{lid}"):
            act(db.delete_log, lid, ok="Kayıt silindi.")

    st.subheader("Egzersiz Kayıtları")
    show(load(db.logs_df))

# ============================================================ 5. BESLENME
with tab_meal:
    st.subheader("Öğün Ekle")
    mu = pick("Kullanıcı", load(db.users_df), "user_id", user_text, "meal_user")
    if mu is not None:
        with st.form("meal_add", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            mt = c1.selectbox("Öğün türü", db.MEAL_TYPES, format_func=MEAL_TR.get)
            mc = c2.number_input("Kalori (kcal)", 1, 10000, 500)
            md = c3.date_input("Tarih", date.today())
            if st.form_submit_button("Öğün Ekle"):
                act(db.add_meal, mu, mt, int(mc), md, ok="Öğün eklendi.")

    meals = load(db.meals_df)

    st.subheader("Öğün Sil")
    mid = pick("Öğün", meals, "meal_id",
               lambda r: f"#{r['meal_id']} {r['first_name']} {r['last_name']} - "
                         f"{MEAL_TR.get(r['meal_type'], r['meal_type'])} {r['calories']} kcal "
                         f"({r['meal_date']:%d.%m.%Y})", "meal_sel")
    if mid is not None and st.button("Öğünü Sil"):
        act(db.delete_meal, mid, ok="Öğün silindi.")

    st.subheader("Öğün Listesi")
    show(load(db.meals_df))