import asyncio
import os
from telethon import TelegramClient, events
import instaloader

# --- AYARLAR ---
API_ID = 24580952
API_HASH = 'e2f0513a46ea102b64c7ee9dac833709'

# Instagram Bilgileri
INSTA_USER = 'tunagulllll44'
INSTA_PASS = '123456instagram.'
HEDEF_INSTAGRAM_KULLANICI = 'tunywalker' # Burayı değiştir!

# Telegram Botu Başlat (Userbot)
client = TelegramClient('oturum_dosyasi', API_ID, API_HASH)

# Instagram Hazırlığı
L = instaloader.Instaloader()

def insta_login():
    try:
        # Oturum dosyasını yüklemeyi dene, yoksa giriş yap
        session_file = f"session-{INSTA_USER}"
        if os.path.exists(session_file):
            L.load_session_from_file(INSTA_USER, filename=session_file)
            print("Instagram oturumu dosyadan yüklendi.")
        else:
            L.login(INSTA_USER, INSTA_PASS)
            L.save_session_to_file(filename=session_file)
            print("Instagram girişi başarılı ve oturum kaydedildi.")
        return True
    except Exception as e:
        print(f"Instagram Giriş Hatası: {e}")
        return False

# --- INSTAGRAM HIKAYE TAKIBI ---
async def instagram_story_checker():
    print(f"[*] {HEDEF_INSTAGRAM_KULLANICI} hikayeleri takip ediliyor...")
    son_hikaye_id = set()
    
    while True:
        try:
            profile = instaloader.Profile.from_username(L.context, HEDEF_INSTAGRAM_KULLANICI)
            for story in L.get_stories(userids=[profile.userid]):
                for item in story.get_items():
                    if item.mediaid not in son_hikaye_id:
                        # Yeni bir hikaye bulundu
                        msg = f"📸 **YENİ INSTAGRAM HİKAYESİ!**\nKullanıcı: {HEDEF_INSTAGRAM_KULLANICI}\nTarih: {item.date_utc}"
                        await client.send_message('me', msg)
                        son_hikaye_id.add(item.mediaid)
                        
            # Set'in çok büyümesini engelle (opsiyonel)
            if len(son_hikaye_id) > 50:
                son_hikaye_id.clear()

        except Exception as e:
            print(f"Insta Döngü Hatası: {e}")
        
        # Instagram'dan ban yememek için 15 dakika bekle
        await asyncio.sleep(900) 

# --- TELEGRAM MESAJ DINLEYICI ---
@client.on(events.NewMessage)
async def telegram_handler(event):
    # Kendi gönderdiğin mesajları veya botun kendi attığı bildirimleri yoksay
    if event.is_private:
        sender = await event.get_sender()
        sender_name = getattr(sender, 'first_name', 'Bilinmeyen')
        
        # Eğer mesaj 'me' (Kayıtlı Mesajlar) değilse sana bildirir
        if not event.out:
            print(f"📩 Mesaj yakalandı: {sender_name}: {event.raw_text}")
            uyari = f"⚠️ **TELEGRAM'DAN MESAJ VAR!**\n**Kimden:** {sender_name}\n**Mesaj:** {event.raw_text}"
            await client.send_message('me', uyari)

# --- ANA CALISTIRICI ---
async def main():
    print("🚀 Sistem başlatılıyor...")
    
    # 1. Instagram Girişi
    if not insta_login():
        print("❌ Instagram girişi başarısız, sadece Telegram dinlenecek.")
    
    # 2. Telegram Client Başlat
    await client.start()
    print("✅ Telegram aktif. Mesajlar 'Kayıtlı Mesajlar' kısmına iletilecek.")

    # 3. İki görevi de aynı anda çalıştır
    await asyncio.gather(
        client.run_until_disconnected(),
        instagram_story_checker()
    )

if __name__ == '__main__':
    asyncio.run(main())
