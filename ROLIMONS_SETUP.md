# Rolimons Ad Posting & Sniping Setup Guide

Bu rehber, Discord botunuzun Rolimons'da otomatik ilan verme ve fırsatçı satın alma (sniping) yapabilmesi için gerekli adımları anlatır.

## 📋 Genel Bakış

Botunuz şu Rolimons özellikleriyle donatılmıştır:
- **Otomatik İlan Verme**: Discord komutlarıyla Rolimons'da ilan oluşturma
- **İtem Arama**: Rolimons'da eşya arama
- **Fiyat Kontrolü**: Eşyaların güncel fiyatlarını görme
- **Hesap Yönetimi**: Rolimons hesabınızı güvenli bir şekilde bağlama

## 🚀 Başlangıç

### 1. Adım: Bot Dosyalarını Güncelle

Eski `bot.py` yerine yeni `bot_rolimons.py` dosyasını kullanacağız:

```bash
# Eski dosyayı yedekle
mv bot.py bot_backup.py

# Yeni dosyayı etkinleştir
mv bot_rolimons.py bot.py

# Eski main.py'yi yedekle
mv main.py main_backup.py

# Yeni main.py'yi etkinleştir
mv main_rolimons.py main.py
```

### 2. Adım: Bağımlılıkları Kontrol Et

Rolimons API'si `aiohttp` kullanır. Bu zaten `requirements.txt`'de var, ama emin olmak için:

```bash
pip install aiohttp
```

### 3. Adım: Botu Yeniden Başlat

```bash
python main.py
```

## 🔐 Rolimons Hesabını Bağla

### Adım 1: Giriş Başlat

Discord'da botunuzun bulunduğu sunucuya gidin ve şu komutu yazın:

```
!rolimons_login your_roblox_username
```

**Örnek:**
```
!rolimons_login JohnDoe123
```

Bot size şu şekilde cevap verecektir:
```
🔐 Logging in to Rolimons as `JohnDoe123`...
📝 Verification phrase: `abc123def456`

**Steps:**
1. Go to https://www.rolimons.com
2. Click on your profile
3. Go to Settings
4. Paste this phrase in the verification field
5. Once verified, use `!rolimons_verify user_id`
```

### Adım 2: Rolimons'da Doğrulama

1.  [Rolimons.com](https://www.rolimons.com) adresine gidin
2.  Sağ üstteki **Profil** simgesine tıklayın
3.  **Settings** (Ayarlar) seçeneğini açın
4.  **Verification** (Doğrulama) bölümünü bulun
5.  Bot tarafından verilen kodu (örn: `abc123def456`) yapıştırın
6.  **Verify** butonuna tıklayın

### Adım 3: Doğrulamayı Tamamla

Discord'a geri dönün ve şu komutu yazın:

```
!rolimons_verify user_id
```

Bot size şu mesajı gönderecektir:
```
✅ Successfully authenticated with Rolimons!
```

## 💬 Rolimons Komutları

### İlan Verme

**Komut:**
```
!post_ad giving:item1 receiving:item2
```

**Örnek:**
```
!post_ad giving:123456 receiving:789012
```

**Açıklama:**
- `giving:123456` = Vermek istediğiniz eşyanın ID'si
- `receiving:789012` = Almak istediğiniz eşyanın ID'si

**Sonuç:**
```
✅ Ad posted successfully! Ad ID: `trade_12345`
```

### Aktif İlanları Görme

**Komut:**
```
!my_ads
```

**Sonuç:**
```
📋 Your Active Ads
Ad #1: Created: 2026-02-15T10:30:00
Ad #2: Created: 2026-02-15T09:15:00
...
```

### Eşya Arama

**Komut:**
```
!search_item item_name
```

**Örnek:**
```
!search_item Limiteds
```

**Sonuç:**
```
🔍 Search Results for 'Limiteds'
Limited Item 1
ID: 123456
Price: $50000

Limited Item 2
ID: 123457
Price: $75000
```

### Eşya Fiyatını Kontrol Etme

**Komut:**
```
!item_price item_id
```

**Örnek:**
```
!item_price 123456
```

**Sonuç:**
```
Limited Item Name
ID: 123456
Price: $50000
Demand: High
```

## 🎯 Gelişmiş Özellikler

### Otomatik Sniping (Yakında)

Rolimons'da belirli fiyat aralığında eşya bulunduğunda otomatik olarak satın almak için:

```python
# bot.py'ye eklenecek
@self.command(name="watch_item")
async def watch_item(ctx, item_id: str, min_price: float, max_price: float):
    """Watch an item and snipe if price is in range"""
    ad_sniper.add_watched_item(item_id, min_price, max_price)
    await ctx.send(f"👀 Watching item {item_id} between ${min_price} and ${max_price}")
```

## ⚠️ Güvenlik Notları

1.  **Hesap Bilgileri**: Bot asla şifrenizi istememektedir. Sadece Rolimons'da sağladığınız doğrulama kodunu kullanır.
2.  **Cookies**: Hesap bilgileri `data/rolimons_data.json` dosyasında saklanır. Bu dosyayı kimseyle paylaşmayın.
3.  **Token Güvenliği**: `.env` dosyasındaki bot token'ını güvenli tutun.

## 🐛 Sorun Giderme

### "Not authenticated" Hatası
**Çözüm:** Önce `!rolimons_login` ve `!rolimons_verify` komutlarını çalıştırın.

### "User not found" Hatası
**Çözüm:** Roblox kullanıcı adınızı doğru yazdığınızdan emin olun (büyük/küçük harf duyarlı).

### "Verification failed" Hatası
**Çözüm:** 
1. Rolimons'da doğru kodu yapıştırdığınızdan emin olun
2. Kodu yapıştırdıktan sonra "Verify" butonuna tıklayın
3. Birkaç saniye bekleyin ve tekrar deneyin

### Bot Komutlara Cevap Vermiyor
**Çözüm:** 
1. Bot'un Message Content Intent'i açık olduğundan emin olun
2. Bot'un kanala mesaj gönderme yetkisi olduğundan emin olun

## 📚 API Referansı

### Rolimons API Endpoints

Botun arka planda kullandığı endpoint'ler:

| Endpoint | Açıklama |
|----------|----------|
| `/auth/v1/getphrase/{user_id}` | Doğrulama kodu al |
| `/auth/v1/verifyPhrase` | Doğrulama kodunu doğrula |
| `/trades/v1/createTrade` | Ilan oluştur |
| `/trades/v1/user/{user_id}/trades` | Aktif ilanları getir |
| `/items/v1/search` | Eşya ara |
| `/items/v1/{item_id}` | Eşya fiyatını getir |

## 🚀 Sonraki Adımlar

1.  **Otomatik Yenileme**: İlanlarınızı otomatik olarak yenilemek için bir komut ekleyin
2.  **Fiyat Bildirimleri**: Fiyat değişikliklerinde Discord'da bildirim alın
3.  **Sniping Bot**: Belirli fiyatlarda otomatik satın alma
4.  **Dashboard Integration**: Web dashboard'da Rolimons istatistiklerini gösterin

## 📞 Destek

Sorun yaşıyorsanız:
1. Logları kontrol edin: `data/bot_data.json`
2. Rolimons hesabınızın doğru olduğundan emin olun
3. Bot'un en son sürümünü kullandığınızdan emin olun

Keyifli trading! 🚀📈
