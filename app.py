import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

# ======================================
# Koneksi Database
# ======================================
conn = sqlite3.connect("keuangan.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS transaksi(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tanggal TEXT,
    jenis TEXT,
    keterangan TEXT,
    nominal INTEGER
)
""")
conn.commit()

# ======================================
# Fungsi Rupiah
# ======================================
def rupiah(angka):
    return "Rp {:,.0f}".format(angka).replace(",", ".")

# ======================================
# Judul
# ======================================
st.title("💰 Aplikasi Pengatur Keuangan")

menu = st.sidebar.radio(
    "Menu",
    [
        "Dashboard",
        "Tambah Transaksi",
        "Data Transaksi",
        "Hapus Data"
    ]
)

# ======================================
# Dashboard
# ======================================
if menu == "Dashboard":

    df = pd.read_sql_query("SELECT * FROM transaksi", conn)

    pemasukan = df[df["jenis"]=="Pemasukan"]["nominal"].sum()
    pengeluaran = df[df["jenis"]=="Pengeluaran"]["nominal"].sum()

    saldo = pemasukan-pengeluaran

    st.subheader("Ringkasan Keuangan")

    c1,c2,c3 = st.columns(3)

    c1.metric("Total Pemasukan", rupiah(pemasukan))
    c2.metric("Total Pengeluaran", rupiah(pengeluaran))
    c3.metric("Saldo", rupiah(saldo))

# ======================================
# Tambah Data
# ======================================
elif menu == "Tambah Transaksi":

    st.subheader("Input Transaksi")

    tanggal = st.date_input("Tanggal",date.today())

    jenis = st.selectbox(
        "Jenis",
        ["Pemasukan","Pengeluaran"]
    )

    keterangan = st.text_input("Keterangan")

    nominal = st.number_input(
        "Nominal (Rp)",
        min_value=0,
        step=1000
    )

    if st.button("Simpan"):

        cursor.execute("""
        INSERT INTO transaksi
        (tanggal,jenis,keterangan,nominal)
        VALUES (?,?,?,?)
        """,(str(tanggal),jenis,keterangan,nominal))

        conn.commit()

        st.success("Data berhasil disimpan.")

# ======================================
# Tampilkan Data
# ======================================
elif menu=="Data Transaksi":

    st.subheader("Daftar Transaksi")

    df = pd.read_sql_query(
        "SELECT * FROM transaksi ORDER BY id DESC",
        conn
    )

    if len(df)>0:

        tampil = df.copy()

        tampil["nominal"] = tampil["nominal"].apply(rupiah)

        tampil.columns = [
            "ID",
            "Tanggal",
            "Jenis",
            "Keterangan",
            "Nominal"
        ]

        st.dataframe(
            tampil,
            use_container_width=True
        )

    else:
        st.info("Belum ada transaksi.")

# ======================================
# Hapus Data
# ======================================
elif menu=="Hapus Data":

    st.subheader("Hapus Transaksi")

    df = pd.read_sql_query(
        "SELECT * FROM transaksi",
        conn
    )

    if len(df)>0:

        tampil = df.copy()

        tampil["nominal"] = tampil["nominal"].apply(rupiah)

        tampil.columns=[
            "ID",
            "Tanggal",
            "Jenis",
            "Keterangan",
            "Nominal"
        ]

        st.dataframe(tampil,use_container_width=True)

        id_hapus = st.number_input(
            "Masukkan ID yang akan dihapus",
            min_value=1,
            step=1
        )

        if st.button("Hapus"):

            cursor.execute(
                "DELETE FROM transaksi WHERE id=?",
                (id_hapus,)
            )

            conn.commit()

            st.success("Data berhasil dihapus.")
            st.rerun()

    else:
        st.info("Database masih kosong.")