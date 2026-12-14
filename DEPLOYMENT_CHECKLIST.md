# Dağıtım kontrol listesi

1. ZIP içindeki `spektral_nabiz_final/` klasörünün **içeriğini** GitHub deposunun köküne yükleyin (`app.py`, `assets/`, `zeta_component/`, `zeta_player/`, `sections/` aynı kökte). Klasörü tek parça alt klasör olarak bırakmayın.
2. Streamlit Cloud → Settings → Secrets: `.streamlit/secrets.toml.example` içeriğini gerçek değerlerle doldurun; `AUTH_SIGNING_SECRET` için uzun ve rastgele bir değer üretin. Gerçek `secrets.toml` dosyasını GitHub'a yüklemeyin.
3. `ADMIN_EMAILS` listesine üç geliştiricinin Firebase Authentication'da kayıtlı ve doğrulanmış e-posta adreslerini ekleyin. E-posta/şifre admin girişi Firebase şifresini kullanır; ortak admin parolası kodda tutulmaz.
4. Firebase Authentication'da yalnızca E-posta/Şifre sağlayıcısını etkinleştirin; Authorized domains listesine uygulamanın `*.streamlit.app` alan adını ekleyin. Google OAuth bu sürümde kullanılmaz.
5. Firebase Realtime Database Rules için `SECURITY_AUDIT.md` dosyasını izleyin. `users/{uid}` yalnızca aynı UID'ye açık olsun. Eski `/gruplar/{group_id}` yoluna erişimi yalnızca üç geliştirici UID'siyle sınırlayın. ESP32 yazma iznini mevcut cihaz kimlik doğrulama yöntemine göre ayrıca tanımlayın.
6. Zeta genel sohbeti için `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL = "claude-sonnet-5-5"`, komut sınıflandırması için isteğe bağlı `ANTHROPIC_FAST_MODEL = "claude-haiku-5-5"` tanımlayın. Güncel model kimliklerini Anthropic'in model deprecations sayfasından doğrulayın.
7. Otomatik web araştırması için `BRAVE_SEARCH_API_KEY` veya `TAVILY_API_KEY` tanımlayın. Zeta, sorularda otomatik arama yapar; anahtar yoksa veya sayfa erişimi engellenirse bunu yanıt akışında bildirir.
8. ElevenLabs için `ELEVENLABS_API_KEY` ve `ELEVENLABS_VOICE_ID` alanlarını girin. Model belirtilmezse `eleven_multilingual_v2` kullanılır. Ekrandaki tanılamada her ikisi de tanımlı görünmeli.
9. Gmail doğrulama kodları için `SMTP_USER`, `SMTP_APP_PASSWORD` ve isteğe bağlı `SMTP_FROM_NAME` ekleyin.
10. İsteğe bağlı masaüstü çevrimdışı STT için `pip install -r requirements-voice-local.txt` ve `ZETA_LOCAL_STT = "true"` ayarını kullanın. Varsayılan `tiny` model ilk çalıştırmada indirilir; veri gizliliği ve cihaz yükünü okul sorumlunuzla değerlendirin.
11. Uygulamada Reboot yapın. Chrome/Edge ile HTTPS üzerinden açın; site mikrofon iznini verin.
12. Yerel kontrol: `bash tests/run_all.sh`. GitHub deposu kökünde güvenlik taraması için `SECURITY_AUDIT.md` içindeki `pip-audit`, `bandit` ve `gitleaks` komutlarını çalıştırın.
13. `.git` geçmişinde daha önce anahtar commit edilmişse ilgili sağlayıcıdan anahtarı yenileyin. ZIP dosyasında `.git` bulunmadığı için geçmiş taraması bu teslimatın içinde yapılamaz.
