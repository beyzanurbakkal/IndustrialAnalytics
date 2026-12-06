
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Sayfa ayarları
st.set_page_config(
    page_title="Industrial Analytics",
    page_icon="⚙️",
    layout="wide"
)

# Arayüz tasarımı
st.markdown("""
<style>
    .stApp {
        background-color: #f4f7fb;
    }
    [data-testid="stSidebar"] {
        background-color: #14243a;
    }
    [data-testid="stSidebar"] * {
        color: #ffffff;
    }
    [data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #e0e6ed;
        border-radius: 12px;
        padding: 20px;
    }
    h1, h2, h3 {
        color: #14243a;
    }
</style>
""", unsafe_allow_html=True)

# Varsayılan veri setini yükleme
@st.cache_data
def load_data():
    path = Path(__file__).parent / "ai4i2020.csv"
    return pd.read_csv(path)

# Sütun isimlerini Türkçeleştirme
column_names = {
    "UDI": "Kayıt ID",
    "Product ID": "Ürün ID",
    "Type": "Ürün Tipi",
    "Air temperature [K]": "Hava Sıcaklığı (K)",
    "Process temperature [K]": "İşlem Sıcaklığı (K)",
    "Rotational speed [rpm]": "Dönüş Hızı (rpm)",
    "Torque [Nm]": "Tork (Nm)",
    "Tool wear [min]": "Takım Aşınması (dk)",
    "Machine failure": "Makine Arızası",
    "TWF": "Takım Aşınma Arızası",
    "HDF": "Isı Dağılımı Arızası",
    "PWF": "Güç Arızası",
    "OSF": "Aşırı Zorlanma Arızası",
    "RNF": "Rastgele Arıza"
}

# Yan menü
st.sidebar.title("⚙️ Industrial Analytics")
st.sidebar.caption("Cloud-Based Data Analysis")

st.sidebar.divider()

uploaded_file = st.sidebar.file_uploader(
    "Veri seti yükle",
    type=["csv", "xlsx"]
)

try:
    if uploaded_file is not None:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
    else:
        df = load_data()
except Exception as e:
    st.error(f"Dosya okunamadı: {e}")
    st.stop()

df = df.rename(columns=column_names)

if df.empty:
    st.warning("Veri seti boş.")
    st.stop()

menu = st.sidebar.radio(
    "Analiz Menüsü",
    [
        "Genel Bakış",
        "Veri Seti İnceleme",
        "Sensör Analizi",
        "Makine Arıza Analizi",
        "Korelasyon Analizi",
        "Veri Temizleme ve İndirme"
    ]
)

# Dinamik filtreleme
st.sidebar.divider()
st.sidebar.subheader("Filtreler")

filtered_df = df.copy()

if "Ürün Tipi" in df.columns:
    types = df["Ürün Tipi"].dropna().unique().tolist()

    selected_types = st.sidebar.multiselect(
        "Ürün Tipi",
        types,
        default=types
    )

    filtered_df = filtered_df[
        filtered_df["Ürün Tipi"].isin(selected_types)
    ]

if "Makine Arızası" in df.columns:
    status = st.sidebar.selectbox(
        "Makine Durumu",
        ["Tümü", "Arızalı", "Arızasız"]
    )

    if status == "Arızalı":
        filtered_df = filtered_df[
            filtered_df["Makine Arızası"] == 1
        ]
    elif status == "Arızasız":
        filtered_df = filtered_df[
            filtered_df["Makine Arızası"] == 0
        ]

st.sidebar.caption("Python | Streamlit | Plotly")

# Ana başlık
st.title("⚙️ Industrial Analytics")
st.caption("Bulut Tabanlı Endüstriyel Veri Analizi Platformu")
st.divider()

if filtered_df.empty:
    st.warning("Seçilen filtrelere uygun veri bulunamadı.")
    st.stop()

numeric_columns = filtered_df.select_dtypes(
    include="number"
).columns.tolist()

# GENEL BAKIŞ
if menu == "Genel Bakış":

    st.header("Genel Bakış")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Toplam Kayıt", len(filtered_df))
    c2.metric("Sütun Sayısı", len(filtered_df.columns))
    c3.metric(
        "Eksik Veri",
        int(filtered_df.isnull().sum().sum())
    )

    if "Makine Arızası" in filtered_df.columns:
        failure_rate = filtered_df["Makine Arızası"].mean() * 100
        c4.metric("Arıza Oranı", f"%{failure_rate:.2f}")
    else:
        c4.metric("Sayısal Sütun", len(numeric_columns))

    st.subheader("Veri Seti Önizleme")
    st.dataframe(
        filtered_df.head(10),
        use_container_width=True
    )

    col1, col2 = st.columns(2)

    with col1:
        if "Ürün Tipi" in filtered_df.columns:
            fig = px.pie(
                filtered_df,
                names="Ürün Tipi",
                title="Ürün Tipi Dağılımı",
                hole=0.45
            )
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        if "Makine Arızası" in filtered_df.columns:
            counts = filtered_df[
                "Makine Arızası"
            ].map({
                0: "Arızasız",
                1: "Arızalı"
            }).value_counts().reset_index()

            counts.columns = ["Durum", "Adet"]

            fig = px.bar(
                counts,
                x="Durum",
                y="Adet",
                color="Durum",
                title="Makine Durumu",
                color_discrete_map={
                    "Arızasız": "#16a34a",
                    "Arızalı": "#dc2626"
                }
            )

            st.plotly_chart(fig, use_container_width=True)

# VERİ SETİ İNCELEME
elif menu == "Veri Seti İnceleme":

    st.header("Veri Seti İnceleme")

    st.dataframe(
        filtered_df,
        use_container_width=True,
        height=400
    )

    st.subheader("İstatistiksel Analiz")

    st.dataframe(
        filtered_df.describe(include="all").T,
        use_container_width=True
    )

    st.subheader("Sütun Bilgileri")

    info = pd.DataFrame({
        "Sütun": filtered_df.columns,
        "Veri Tipi": filtered_df.dtypes.astype(str).values,
        "Eksik Veri": filtered_df.isnull().sum().values,
        "Benzersiz Değer": filtered_df.nunique().values
    })

    st.dataframe(info, use_container_width=True)

# SENSÖR ANALİZİ
elif menu == "Sensör Analizi":

    st.header("Sensör ve Sayısal Veri Analizi")

    if not numeric_columns:
        st.warning("Sayısal sütun bulunamadı.")
        st.stop()

    selected = st.selectbox(
        "Analiz Edilecek Değişken",
        numeric_columns
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Ortalama",
        f"{filtered_df[selected].mean():.2f}"
    )
    c2.metric(
        "Minimum",
        f"{filtered_df[selected].min():.2f}"
    )
    c3.metric(
        "Maksimum",
        f"{filtered_df[selected].max():.2f}"
    )

    col1, col2 = st.columns(2)

    with col1:
        fig = px.histogram(
            filtered_df,
            x=selected,
            nbins=40,
            title="Değer Dağılımı",
            color_discrete_sequence=["#2563eb"]
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.box(
            filtered_df,
            y=selected,
            title="Kutu Grafiği",
            color_discrete_sequence=["#0891b2"]
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Değişkenler Arası İlişki")

    x_axis = st.selectbox(
        "X Ekseni",
        numeric_columns
    )

    y_axis = st.selectbox(
        "Y Ekseni",
        numeric_columns,
        index=min(1, len(numeric_columns) - 1)
    )

    color_column = (
        "Ürün Tipi"
        if "Ürün Tipi" in filtered_df.columns
        else None
    )

    fig = px.scatter(
        filtered_df,
        x=x_axis,
        y=y_axis,
        color=color_column,
        title="Dağılım Grafiği",
        opacity=0.6
    )

    st.plotly_chart(fig, use_container_width=True)

# MAKİNE ARIZA ANALİZİ
elif menu == "Makine Arıza Analizi":

    st.header("Makine Arıza Analizi")

    if "Makine Arızası" not in filtered_df.columns:
        st.warning("Bu veri setinde makine arızası sütunu bulunmuyor.")
        st.stop()

    failed = int(
        (filtered_df["Makine Arızası"] == 1).sum()
    )

    healthy = int(
        (filtered_df["Makine Arızası"] == 0).sum()
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Arızalı Kayıt", failed)
    c2.metric("Arızasız Kayıt", healthy)
    c3.metric(
        "Arıza Oranı",
        f"%{failed / len(filtered_df) * 100:.2f}"
    )

    failure_columns = [
        "Takım Aşınma Arızası",
        "Isı Dağılımı Arızası",
        "Güç Arızası",
        "Aşırı Zorlanma Arızası",
        "Rastgele Arıza"
    ]

    available = [
        col for col in failure_columns
        if col in filtered_df.columns
    ]

    if available:
        failure_data = filtered_df[available].sum().reset_index()
        failure_data.columns = ["Arıza Türü", "Adet"]

        fig = px.bar(
            failure_data,
            x="Adet",
            y="Arıza Türü",
            orientation="h",
            color="Adet",
            color_continuous_scale="Blues",
            title="Arıza Türlerinin Dağılımı"
        )

        st.plotly_chart(fig, use_container_width=True)

    if "Ürün Tipi" in filtered_df.columns:
        type_failure = filtered_df.groupby(
            "Ürün Tipi"
        )["Makine Arızası"].mean().reset_index()

        type_failure["Arıza Oranı (%)"] = (
            type_failure["Makine Arızası"] * 100
        )

        fig = px.bar(
            type_failure,
            x="Ürün Tipi",
            y="Arıza Oranı (%)",
            color="Ürün Tipi",
            title="Ürün Tiplerine Göre Arıza Oranı"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Arızalı Makine Kayıtları")

    st.dataframe(
        filtered_df[filtered_df["Makine Arızası"] == 1],
        use_container_width=True
    )

# KORELASYON ANALİZİ
elif menu == "Korelasyon Analizi":

    st.header("Korelasyon Analizi")

    if len(numeric_columns) < 2:
        st.warning("En az iki sayısal sütun gereklidir.")
        st.stop()

    selected_columns = st.multiselect(
        "Analiz Edilecek Sütunlar",
        numeric_columns,
        default=[
            col for col in numeric_columns
            if col != "Kayıt ID"
        ]
    )

    if len(selected_columns) >= 2:

        correlation = filtered_df[
            selected_columns
        ].corr()

        fig = px.imshow(
            correlation,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            title="Korelasyon Matrisi",
            aspect="auto"
        )

        fig.update_layout(height=650)

        st.plotly_chart(fig, use_container_width=True)

        st.info(
            "1'e yakın değerler pozitif, -1'e yakın değerler "
            "negatif doğrusal ilişkiyi gösterir. "
            "Korelasyon nedensellik anlamına gelmez."
        )
    else:
        st.warning("En az iki sütun seçiniz.")

# VERİ TEMİZLEME
elif menu == "Veri Temizleme ve İndirme":

    st.header("Veri Temizleme ve İndirme")

    cleaned_df = filtered_df.copy()

    c1, c2 = st.columns(2)

    c1.metric(
        "Eksik Veri Sayısı",
        int(cleaned_df.isnull().sum().sum())
    )

    c2.metric(
        "Tekrarlanan Satır",
        int(cleaned_df.duplicated().sum())
    )

    remove_missing = st.checkbox(
        "Eksik veri içeren satırları kaldır"
    )

    remove_duplicates = st.checkbox(
        "Tekrarlanan satırları kaldır"
    )

    if remove_missing:
        cleaned_df = cleaned_df.dropna()

    if remove_duplicates:
        cleaned_df = cleaned_df.drop_duplicates()

    st.subheader("İşlem Sonrası Veri Seti")

    st.metric("Kalan Kayıt Sayısı", len(cleaned_df))

    st.dataframe(
        cleaned_df,
        use_container_width=True
    )

    csv = cleaned_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="Veri Setini CSV Olarak İndir",
        data=csv,
        file_name="analiz_edilmis_veri.csv",
        mime="text/csv"
    )

# Alt bilgi
st.divider()

st.caption(
    "Industrial Analytics | Streamlit Cloud Data Analysis"
)