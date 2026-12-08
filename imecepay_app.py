import streamlit as st
import time
import requests
import json
import re
from datetime import datetime, timedelta
from bs4 import BeautifulSoup

# Sayfa Yapılandırması
st.set_page_config(
    page_title="İmecePay - Sosyal Fintek Ağı",
    page_icon="🤝",
    layout="centered"
)

# --- MODERN VE PROFESYONEL FINTEK CSS TEMASI ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }
    
    /* Arka plan yumuşak geçiş */
    .stApp {
        background: #f8fafc;
    }
    
    /* Başlık ve Logo Alanı */
    .hero-container {
        text-align: center;
        padding: 24px 0 16px 0;
        margin-bottom: 24px;
    }
    .hero-brand {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        background: #ffffff;
        padding: 8px 18px;
        border-radius: 50px;
        box-shadow: 0 2px 12px rgba(15, 23, 42, 0.05);
        border: 1px solid #e2e8f0;
        margin-bottom: 14px;
    }
    .hero-title {
        font-size: 28px;
        font-weight: 800;
        color: #0f172a;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .hero-subtitle {
        font-size: 14px;
        color: #64748b;
        max-width: 550px;
        margin: 8px auto 0 auto;
        line-height: 1.5;
    }

    /* Şık İçerik Kartı */
    .fintech-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 24px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 4px 20px -2px rgba(15, 23, 42, 0.05);
        margin-bottom: 20px;
    }
    
    /* Rozet (Pill Badge) */
    .pill-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 12px;
        font-weight: 700;
        background: #eff6ff;
        color: #1d4ed8;
        border: 1px solid #dbeafe;
    }
    .timer-pill {
        background: #fffbeb;
        color: #b45309;
        border: 1px solid #fef3c7;
    }
    .discount-pill {
        background: #ecfdf5;
        color: #047857;
        border: 1px solid #a7f3d0;
    }

    /* Streamlit Metrik Kartlarını Özelleştirme */
    div[data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        padding: 14px 18px;
        border-radius: 14px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.02);
    }
    div[data-testid="stMetricLabel"] {
        font-weight: 600;
        color: #64748b;
        font-size: 12px;
    }
    div[data-testid="stMetricValue"] {
        font-weight: 800;
        color: #0f172a;
        font-size: 22px;
    }
    
    /* Buton Tasarımları */
    .stButton > button {
        border-radius: 12px !important;
        font-weight: 700 !important;
        padding: 10px 24px !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #1e40af 0%, #2563eb 100%) !important;
        border: none !important;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.25) !important;
    }
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 20px rgba(37, 99, 235, 0.35) !important;
    }
    
    /* Girdi Kutuları */
    div[data-baseweb="input"] {
        border-radius: 10px !important;
        border: 1px solid #cbd5e1 !important;
    }
    div[data-baseweb="input"]:focus-within {
        border-color: #2563eb !important;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15) !important;
    }
    
    /* İlerleme Çubuğu Rengi */
    div[data-testid="stProgressBar"] > div > div {
        background: linear-gradient(90deg, #f59e0b 0%, #10b981 100%) !important;
        border-radius: 8px !important;
    }
</style>
""", unsafe_allow_html=True)

# --- TURKCELL PASAJ GELİŞMİŞ VERİ & FİYAT ÇEKME MOTORU ---
@st.cache_data
def fetch_product_info(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        resp = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(resp.content, 'html.parser')
        html_text = resp.text
        
        # 1. Ad ve Resim
        title_meta = soup.find("meta", property="og:title")
        img_meta = soup.find("meta", property="og:image")
        
        p_name = title_meta["content"] if title_meta else "Turkcell Pasaj Ürünü"
        p_img = img_meta["content"] if img_meta else "https://via.placeholder.com/300x300.png?text=Gorsel+Bulunamadi"
        p_name = p_name.split(" Fiyatı")[0].split(" |")[0].replace(" - Turkcell Pasaj", "")
        
        p_price = 0.0
        
        # 2. Fiyat Çekme Yöntemleri
        price_meta = soup.find("meta", property="product:price:amount")
        if price_meta:
            p_price = float(price_meta["content"].replace(',', '.'))
            
        if p_price == 0.0:
            for script in soup.find_all("script", type="application/ld+json"):
                if script.string:
                    try:
                        data = json.loads(script.string)
                        if isinstance(data, dict) and "offers" in data and "price" in data["offers"]:
                            p_price = float(data["offers"]["price"])
                        elif isinstance(data, list):
                            for item in data:
                                if isinstance(item, dict) and "offers" in item and "price" in item["offers"]:
                                    p_price = float(item["offers"]["price"])
                    except:
                        pass
                        
        if p_price == 0.0:
            matches = re.findall(r'"(?:price|salePrice|discountPrice|offerPrice)"\s*:\s*([0-9]{3,6}(?:\.[0-9]{1,2})?)', html_text, re.IGNORECASE)
            if matches:
                p_price = float(matches[0])
                
        if p_price == 0.0:
            price_tags = soup.find_all(string=re.compile(r' TL'))
            for tag in price_tags:
                num_match = re.search(r'([0-9]{1,3}(?:\.[0-9]{3})*(?:,[0-9]{2})?)', tag)
                if num_match:
                    clean_num = num_match.group(1).replace('.', '').replace(',', '.')
                    p_price = float(clean_num)
                    break

        return p_name, p_img, p_price
    except Exception:
        return "Bağlantı Hatası", "https://via.placeholder.com/300x300.png?text=Hata", 0.0

# --- OTURUM (SESSION) BAŞLATMA ---
if 'participants' not in st.session_state:
    st.session_state.participants = []
if 'status' not in st.session_state:
    st.session_state.status = "Link_Bekleniyor"
if 'product_name' not in st.session_state:
    st.session_state.product_name = ""
if 'product_img' not in st.session_state:
    st.session_state.product_img = ""
if 'original_price' not in st.session_state:
    st.session_state.original_price = 0.0
if 'campaign_start_time' not in st.session_state:
    st.session_state.campaign_start_time = None
if 'target_users' not in st.session_state:
    st.session_state.target_users = 3

# --- BAŞLIK ALANI (HERO HEADER) ---
st.markdown("""
<div class="hero-container">
    <div class="hero-brand">
        <span style="font-size: 16px;">🤝</span>
        <span style="font-weight: 800; color: #0f172a; font-size: 14px;">İmecePay</span>
        <span class="pill-badge">Açık Bankacılık Destekli Sosyal Ödeme</span>
    </div>
    <h1 class="hero-title">Birlikte Al, %20 İndirim Kazan</h1>
    <p class="hero-subtitle">Turkcell Pasaj ürün linkini yapıştırın, arkadaşlarınızı davet edin. Hedef kişi dolduğunda eşzamanlı indirimli ödeyin.</p>
</div>
""", unsafe_allow_html=True)

# --- AŞAMA 1: LİNK GİRİŞİ ---
if st.session_state.status == "Link_Bekleniyor":
    st.markdown('<div class="fintech-card">', unsafe_allow_html=True)
    st.write("#### 🔗 Kampanya Başlat")
    url_input = st.text_input(
        "Turkcell Pasaj Ürün Linki",
        placeholder="https://www.turkcell.com.tr/pasaj/apple-airpods-4...",
        help="Turkcell Pasaj'dan herhangi bir ürünün linkini yapıştırın."
    )
    
    if url_input:
        with st.spinner("Ürün detayları ve canlı fiyat taranıyor..."):
            name, img, fetched_price = fetch_product_info(url_input)
            
        st.divider()
        col1, col2 = st.columns([1, 2], gap="medium")
        with col1:
            st.image(img, use_container_width=True)
        with col2:
            st.markdown(f"### {name}")
            
            if fetched_price > 0:
                st.success(f"✅ Canlı Fiyat Tespit Edildi: **{fetched_price:,.2f} TL**")
                final_price = fetched_price
            else:
                st.warning("⚠️ Güvenlik protokolü gereği fiyat manuel girilebilir.")
                final_price = st.number_input("Ürün Fiyatı (TL):", min_value=1.0, value=5000.0)
            
            target_input = st.selectbox("Hedef Katılımcı Sayısı:", [3, 4, 5], index=0)
            
            if st.button("🚀 Bu Ürün İçin İmece Kampanyası Başlat", type="primary", use_container_width=True):
                st.session_state.product_name = name
                st.session_state.product_img = img
                st.session_state.original_price = final_price
                st.session_state.target_users = target_input
                st.session_state.campaign_start_time = datetime.now()
                st.session_state.status = "Beklemede"
                st.rerun()
                
    st.markdown('</div>', unsafe_allow_html=True)

# --- AŞAMA 2: KAMPANYA VE SÜRE TAKİBİ ---
elif st.session_state.status in ["Beklemede", "Tamamlandı", "Zaman_Asimi"]:
    TARGET = st.session_state.target_users
    ORIGINAL = st.session_state.original_price
    DISCOUNTED = ORIGINAL * 0.8  # %20 İndirim
    SAVINGS = ORIGINAL - DISCOUNTED
    
    # 24 Saatlik Süre Hesabı
    now = datetime.now()
    end_time = st.session_state.campaign_start_time + timedelta(hours=24)
    remaining_delta = end_time - now
    
    if remaining_delta.total_seconds() > 0:
        rem_hours = int(remaining_delta.total_seconds() // 3600)
        rem_mins = int((remaining_delta.total_seconds() % 3600) // 60)
        time_text = f"{rem_hours:02d}s {rem_mins:02d}dk"
    else:
        time_text = "00s 00dk"
        if st.session_state.status == "Beklemede":
            st.session_state.status = "Zaman_Asimi"
    
    # Ürün ve Durum Kartı
    st.markdown('<div class="fintech-card">', unsafe_allow_html=True)
    c_img, c_info = st.columns([1, 2.5], gap="medium")
    
    with c_img:
        st.image(st.session_state.product_img, use_container_width=True)
        st.markdown(f"""
        <div style="text-align: center; margin-top: 8px;">
            <span class="pill-badge timer-pill">⏳ Kalan: {time_text}</span>
        </div>
        """, unsafe_allow_html=True)
        
    with c_info:
        st.markdown(f'<span class="pill-badge discount-pill">✨ %20 İMECE İNDİRİMİ (-{SAVINGS:,.2f} TL)</span>', unsafe_allow_html=True)
        st.markdown(f"<h3 style='margin-top: 8px; margin-bottom: 4px; color: #0f172a;'>{st.session_state.product_name}</h3>", unsafe_allow_html=True)
        st.caption("🔒 Turkcell Pasaj Orijinal Ürün & Yetkili Satıcı Garantisi")
        
        # 3'lü Metrik Gösterimi
        m1, m2, m3 = st.columns(3)
        m1.metric("Normal Fiyat", f"{ORIGINAL:,.2f} TL")
        m2.metric("İmece Fiyatı", f"{DISCOUNTED:,.2f} TL", f"-{SAVINGS:,.2f} TL")
        m3.metric("Hedef Doluluk", f"{len(st.session_state.participants)} / {TARGET}")
        
        st.progress(len(st.session_state.participants) / TARGET)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # --- JÜRİ DEMO PANELİ (SIDEBAR) ---
    with st.sidebar:
        st.markdown("### ⚙️ Jüri Demo Paneli")
        st.caption("Sunum sırasında senaryoları simüle edebilirsiniz:")
        if st.session_state.status == "Beklemede":
            if st.button("⏱️ 24 Saati Bitir (Zaman Aşımı Testi)"):
                st.session_state.status = "Zaman_Asimi"
                st.rerun()
        if st.button("🔄 Sıfırla ve Başa Dön"):
            st.session_state.clear()
            st.rerun()

    # DURUM 1: KATILIM BEKLENİYOR
    if st.session_state.status == "Beklemede":
        st.markdown('<div class="fintech-card">', unsafe_allow_html=True)
        st.write("#### 👥 Arkadaş Daveti (Katılım Formu)")
        st.caption("💡 *Kartınızdan para çekilmez. Sadece indirimli tutar kadar provizyon blokesi konur. Grup dolmazsa blokaj otomatik çözülür.*")
        
        with st.form("join_form"):
            c_u, c_w = st.columns(2)
            with c_u:
                user_name = st.text_input("Adınız Soyadınız:")
            with c_w:
                wallet_balance = st.number_input("Cüzdan/Kart Bakiyeniz (TL):", min_value=0.0, value=float(ORIGINAL))
                
            submit = st.form_submit_button("💳 İmecePay ile Katıl (Provizyon Ver)", type="primary", use_container_width=True)
            
            if submit:
                if user_name.strip() == "":
                    st.error("Lütfen adınızı girin.")
                elif wallet_balance < DISCOUNTED:
                    st.error(f"Yetersiz limit! En az {DISCOUNTED:,.2f} TL bakiye gerekiyor.")
                else:
                    st.session_state.participants.append({"name": user_name, "wallet": wallet_balance})
                    st.success(f"{user_name} başarıyla eklendi!")
                    if len(st.session_state.participants) >= TARGET:
                        st.session_state.status = "Tamamlandı"
                    st.rerun()
                    
        # Katılan Kişilerin Listesi
        if len(st.session_state.participants) > 0:
            st.write("##### 📋 Şu Ana Kadar Katılanlar:")
            for p in st.session_state.participants:
                st.markdown(f"• **{p['name']}** — *Provizyon Onaylandı (Limit: {DISCOUNTED:,.2f} TL)*")
                
        st.markdown('</div>', unsafe_allow_html=True)
        
    # DURUM 2: TAMAMLANDI EKRANI
    elif st.session_state.status == "Tamamlandı":
        st.markdown("""
        <div style="background: #ecfdf5; border: 1.5px solid #10b981; padding: 20px; border-radius: 14px; text-align: center; margin-bottom: 20px;">
            <h3 style="color: #065f46; margin: 0; font-weight: 800;">🎉 İMECE GRUBU BAŞARIYLA TAMAMLANDI!</h3>
            <p style="color: #047857; margin: 6px 0 0 0; font-size: 14px;">Tüm katılımcılar bir araya geldi. Açık Bankacılık motoru eşzamanlı tahsilatı başlattı.</p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.spinner("Ödemeler banka API'lerinden eşzamanlı çekiliyor..."):
            time.sleep(1.5)
            for user in st.session_state.participants:
                st.info(f"💰 **{user['name']}** hesabından **{DISCOUNTED:,.2f} TL** tahsil edildi. (Kalan Bakiye: {user['wallet']-DISCOUNTED:,.2f} TL)")
                
        st.balloons()
        st.success("✅ Tüm siparişler onaylandı ve satıcıya iletildi. Kargolar hazırlanıyor!")
        
    # DURUM 3: ZAMAN AŞIMI (GÜVENLİ İPTAL)
    elif st.session_state.status == "Zaman_Asimi":
        st.markdown("""
        <div style="background: #fef2f2; border: 1.5px solid #ef4444; padding: 20px; border-radius: 14px; margin-bottom: 20px;">
            <h3 style="color: #991b1b; margin: 0; font-weight: 800;">⏳ 24 SAAT DOLDU - GRUP İPTAL EDİLDİ</h3>
            <p style="color: #b91c1c; margin: 6px 0 0 0; font-size: 14px;">Hedef kişi sayısına ulaşılamadığı için İmecePay Güvenlik Protokolü devreye girdi.</p>
        </div>
        """, unsafe_allow_html=True)
        
        if len(st.session_state.participants) == 0:
            st.info("Henüz katılımcı olmadığı için herhangi bir işlem yapılmadı.")
        else:
            for user in st.session_state.participants:
                st.success(f"🔓 **{user['name']}**: Kartındaki {DISCOUNTED:,.2f} TL'lik provizyon blokajı kaldırıldı. (0 TL Tahsilat)")
                
        st.info("🛡️ **Tüketici Dostu Fintek İlkesi:** İmecePay'de hedefe ulaşamayan hiçbir işlem için kullanıcının parası çekilmez!")
