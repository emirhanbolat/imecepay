import streamlit as st
import time

# 1. Sayfa Ayarları
st.set_page_config(page_title="İmecePay - Sosyal Ödeme Ağı", page_icon="🤝", layout="centered")

# 2. Oturum (Session) Verilerini Başlatma
# Streamlit her butona basıldığında sayfayı baştan okur. 
# Verilerin kaybolmaması için session_state (oturum hafızası) kullanırız.
if 'participants' not in st.session_state:
    st.session_state.participants = []
if 'status' not in st.session_state:
    st.session_state.status = "Beklemede"

# 3. Kampanya Sabitleri
TARGET_USERS = 3
ORIGINAL_PRICE = 1000
DISCOUNT_PRICE = 800
PRODUCT_NAME = "🎧 Bluetooth Kulaklık"

# --- ARAYÜZ TASARIMI ---
st.title("🚀 İmecePay - Birlikte Al, Ucuza Al!")
st.subheader(f"Ürün: {PRODUCT_NAME}")

# Fiyat Bilgisi (3 Sütunlu Metrik Gösterimi)
col1, col2, col3 = st.columns(3)
col1.metric(label="Normal Fiyat", value=f"{ORIGINAL_PRICE} TL")
col2.metric(label="İmece Fiyatı", value=f"{DISCOUNT_PRICE} TL", delta="-200 TL")
col3.metric(label="Gereken Kişi", value=f"{len(st.session_state.participants)} / {TARGET_USERS}")

# İlerleme Çubuğu (Progress Bar)
progress_val = len(st.session_state.participants) / TARGET_USERS
st.progress(progress_val)

st.divider()

# --- KULLANICI KATILIM EKRANI ---
# Eğer kampanya bitmediyse katılım formunu göster
if st.session_state.status == "Beklemede":
    st.write("### Kampanyaya Katıl (Davet Linki Simülasyonu)")
    
    with st.form("join_form"):
        user_name = st.text_input("Adınız Soyadınız:")
        wallet_balance = st.number_input("Paycell/Cüzdan Bakiyeniz (TL):", min_value=0, value=1500)
        
        submit = st.form_submit_button("💳 İmecePay ile Katıl (Provizyon Ver)")
        
        if submit:
            if user_name == "":
                st.error("Lütfen bir isim girin!")
            elif wallet_balance < DISCOUNT_PRICE:
                st.error(f"Bakiyeniz yetersiz! En az {DISCOUNT_PRICE} TL gerekiyor.")
            else:
                # Başarılı katılım (Veriyi hafızaya ekle)
                st.session_state.participants.append({"name": user_name, "wallet": wallet_balance})
                st.success(f"Tebrikler {user_name}! Provizyon alındı ve gruba eklendin.")
                
                # Hedef kontrolü
                if len(st.session_state.participants) >= TARGET_USERS:
                    st.session_state.status = "Tamamlandı"
                
                st.rerun() # Arayüzü güncellemek için sayfayı yenile
                
# --- HEDEF TAMAMLANDIĞINDA ÇALIŞACAK MOTOR ---
if st.session_state.status == "Tamamlandı":
    st.success("🎉 HEDEF KİŞİ SAYISINA ULAŞILDI! AKILLI KONTRAT TETİKLENDİ.")
    
    st.write("### 🏦 Eşzamanlı Ödeme İşlemleri")
    
    # Gerçekçi bir API bekleme simülasyonu (dönen animasyon)
    with st.spinner("Banka API'lerine bağlanılıyor ve ödemeler çekiliyor..."):
        time.sleep(2) 
        
        for user in st.session_state.participants:
            kalan_bakiye = user['wallet'] - DISCOUNT_PRICE
            st.info(f"💰 **{user['name']}** adlı kullanıcının cüzdanından {DISCOUNT_PRICE} TL tahsil edildi. (Kalan: {kalan_bakiye} TL)")
            
    st.balloons() # Ekranda balonlar uçur!
    st.success("✅ Tüm tahsilatlar başarılı! Siparişler E-Ticaret sitesine iletildi.")
    
    # Sistemi Sıfırlama Butonu
    if st.button("🔄 Yeni Kampanya Başlat"):
        st.session_state.participants = []
        st.session_state.status = "Beklemede"
        st.rerun()

