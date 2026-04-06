import asyncio
import time
from telethon import TelegramClient, events
import instaloader

# --- AYARLAR ---
API_ID = 24580952
API_HASH = 'e2f0513a46ea102b64c7ee9dac833709'
INSTA_KULLANICI = 'HEDEF_INSTAGRAM_KULLANICI' # Takip edilecek hesap
KENDI_ID = 'me' # Bildirimi kendi "Kayıtlı Mesajlar"ına atar. Ya da kendi ID'ni yaz.

client = TelegramClient('oturum_dosyasi', API_ID, API_HASH)
L = instaloader.Instaloader()

# --- INSTAGRAM HIKAYE KONTROLÜ ---
async def instagram_kontrol():
    print(f"[*] {INSTA_KULLANICI} hesabı hikayeleri için takip başlatıldı...")
    son_hikaye_id = None
    
    while True:
        try:
            # Not: Instagram giriş yapmanızı isteyebilir. 
            # L.login('kendi_fake_hesabın', 'şifren') eklemen gerekebilir.
            profile = instaloader.Profile.from_username(L.context, INSTA_KULLANICI)
            for story in L.get_stories(userids=[profile.userid]):
                for item in story.get_items():
                    if son_hikaye_id != item.mediaid:
                        msg = f"📸 YENİ HİKAYE! {INSTA_KULLANICI} bir hikaye paylaştı."
                        await client.send_message(KENDI_ID, msg)
                        son_hikaye_id = item.mediaid
        except Exception as e:
            print(f"Insta Hatası: {e}")
        
        await asyncio.sleep(600) # 10 dakikada bir kontrol et (Ban yememek için)

# --- TELEGRAM MESAJ TAKİBİ ---
@client.on(events.NewMessage)
async def telegram_handler(event):
    # Gelen mesajı terminale yazdır (Log)
    sender = await event.get_sender()
    name = getattr(sender, 'first_name', 'Bilinmeyen')
    
    print(f"📩 Mesaj Geldi -> {name}: {event.raw_text}")

    # ÖNEMLİ: Burada bir filtre koyabilirsin. 
    # Örneğin sadece belirli bir kişiden gelirse seni uyarsın:
    # if event.sender_id == 12345678: 
    
    uyari_notu = f"⚠️ ACİL BİLDİRİM!\nKimden: {name}\nMesaj: {event.raw_text}"
    
    # Kendine (Kayıtlı Mesajlara) bildirim atar
    await client.send_message(KENDI_ID, uyari_notu)

# --- ANA DÖNGÜ ---
async def main():
    print("🚀 Sistem başlatıldı. Mesajlar dinleniyor...")
    await client.start()
    
    # Hem Telegram'ı hem Instagram'ı aynı anda çalıştırır
    await asyncio.gather(
        client.run_until_disconnected(),
        instagram_kontrol()
    )

if __name__ == '__main__':
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())
