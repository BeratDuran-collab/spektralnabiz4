# Spektral Nabız — TÜBİTAK 2204-A (Streamlit)

ESP32 + EKG + OLED → Firebase → Streamlit sitesi → BPM/HRV analizi → frekans ve günlük yaşam önerisi. Sesli asistan: **Zeta**.

## Dosyalar
| Dosya | Görev |
|---|---|
| `app.py` | Giriş noktası: doğrulama, Zeta, gezinme |
| `layout.py`, `sections/` | Banner, sol panel, altbilgi; Analiz / Raporlar / bilgi sayfaları |
| `team.py` | Ekip, görev tanımları, Atatürk sözü |
| `zeta_nlu.py` | Zeta'nın komut anlama motoru (fiil × nesne çözümleme, yazım hatası toleransı) |
| `zeta_assistant.py` | Doğal dil komutları, parametre doğrulaması, sesli soru yanıtı ve onay akışı |
| `zeta_component/index.html` | Mikrofon, alkış algılama, sürekli dinleme, animasyonlu panel |
| `zeta_chat.py`, `zeta_chat_service.py` | Ayrı Zeta Sohbet ekranı, akışlı yanıt, otomatik araştırma ve güvenli fallback |
| `zeta_research.py`, `zeta_context.py`, `zeta_knowledge.py` | Otomatik web araştırması, kaynak sayfası metni/tarih çıkarımı, yerel proje RAG ve özetlenmiş EKG bağlamı |
| `heart_viz.py`, `heart_component/`, `tools/build_anatomical_heart.py` | Yerel GLB anatomik eğitim görselleştirmesi, Three.js/OrbitControls ve biyometrik HUD |
| `emotion_visuals.py` | Türkçe fizyolojik durum küreleri ve model çıktısı sınırlarının gösterimi |
| `zeta_player/index.html` | Rerun sırasında kesilmeyen kalıcı Zeta ses oynatıcısı |
| `sections/admin.py` | Yalnızca allowlist'teki geliştiricilere açık panel |
| `recommendations.py` | EKG sonucundan durum, frekans ve günlük yaşam önerisi |
| `content.py` | Bilimsel metinler, frekans rehberi, Zeta sunum metinleri |
| `ecg_processing.py` | Taban çizgisi giderme, R tepesi, BPM/SDNN/RMSSD |
| `auth.py`, `mailer.py` | Firebase e-posta/şifre girişi, e-posta doğrulama, Gmail SMTP |
| `record_manager.py`, `database.py`, `ui_state.py` | Kayıtlar, Firebase, kalıcı arayüz ayarları |
| `tests/` | `bash tests/run_all.sh` |

## Kurulum
Python 3.10 veya üzeri gerekir. Gizli ayarlar önce Streamlit Secrets içinden, yoksa aynı isimli ortam değişkenlerinden okunur.
1. `pip install -r requirements.txt`
2. `.streamlit/secrets.toml.example` → Streamlit Cloud *Settings → Secrets* alanına gerçek değerlerle yapıştırın. `AUTH_SIGNING_SECRET` için uzun ve rastgele bir değer belirleyin.
3. Firebase Authentication içinde **E-posta/Şifre** yöntemini etkinleştirin; *Authorized domains* listesine `uygulamaniz.streamlit.app` ekleyin. Google OAuth bu sürümde kapalıdır.
4. Dağıtımdan sonra uygulamayı **Reboot** edin.

## Giriş yöntemi
Kullanıcı, hesap oluşturma ve yönetici girişi yalnızca e-posta/şifre ile çalışır. Google OAuth kodu ve geri dönüş adresi bu sürümden kaldırılmıştır. Firebase Authentication içinde E-posta/Şifre yöntemini etkinleştirin.

## Üç geliştirici için Admin girişi
1. Üç geliştirici için Firebase Authentication'da ayrı hesap oluşturun ve e-posta adreslerini doğrulayın. E-posta/şifre yöntemiyle hesap oluşturup e-posta adresini doğrulayın.
2. Streamlit Cloud → Settings → Secrets bölümündeki `ADMIN_EMAILS` listesine bu üç hesabın e-posta adresini ekleyin.
3. Uygulamada yalnızca **Admin** adlı sekmeyi kullanın. E-posta/şifre girişi Firebase Authentication ile doğrulanır. Şifre, her geliştiricinin kendi Firebase hesabı şifresidir; uygulama parolayı saklamaz ve ayrıca ortak bir admin şifresi yoktur. Admin yetkisi yalnızca doğrulanmış ve allowlist içinde bulunan e-posta hesabına verilir.
4. Admin hesabı sol menüde **Geliştirici Paneli** sayfasını görür. Sayfa ayrıca sunucu tarafında rol kontrolü yapar. Secrets içindeki admin e-posta listesinden çıkarılan hesap, sonraki uygulama çalıştırmasında admin yetkisini kaybeder.

`ADMIN_EMAILS` örneği:
```toml
ADMIN_EMAILS = [
  "berat@example.com",
  "cagdas@example.com",
  "ecrin@example.com",
]
```

## E-posta doğrulama ve Gmail
- **Gmail yapılandırılmışsa** (`SMTP_USER`, `SMTP_APP_PASSWORD`): hesap açılınca adrese **kendi Gmail hesabınızdan** (gönderen: *Spektral Nabız <hesabınız@gmail.com>*) 6 haneli doğrulama kodu gider; kod siteye girilir. Doğrulama sunucu sırrıyla imzalanarak kaydedilir, istemci sahte üretemez. Doğrulanmadan siteye girilemez.
- **Gmail yapılandırılmamışsa** Firebase bağlantısı kullanılır (gönderen `noreply@…firebaseapp.com` olur; bu adres Firebase'in kendi kısıtıdır, kodla değiştirilemez).
- Doğrulanmış ilk girişte Gmail'den marka uyumlu *hoş geldiniz* e-postası gider.
- **Şifre sıfırlama** e-postası yalnızca Firebase'in kendi bağlantısıyla çalışabildiği için Firebase'den gelir. Gönderen adını/konu/metni Firebase Console > Authentication > Templates > *Password reset* bölümünden (kalem simgesi) Türkçe ve resmi hâle getirin.
- Realtime Database kurallarında kullanıcı geçmişi/profili yalnızca kendi UID'sinden okunup yazılmalıdır. Eski ortak `/gruplar/{group_id}` ESP32 yolu uygulama tarafında yalnızca admin oturumlarına açıldı; Firebase Rules tarafında da yalnızca üç geliştirici UID'sini okuyacak şekilde izin verilmelidir. ESP32 yazma izinlerini herkese açmayın. Tam kural örneği ve cihaz yolu notları için `SECURITY_AUDIT.md` dosyasına bakın.
- E-posta/şifre girişinde profil fotoğrafı yoksa baş harfli metalik daire gösterilir.

## Bulut kaydı hatası (düzeltildi)
Kayıt anahtarlarından biri `/` içeriyordu (Firebase anahtarlarında `. $ # [ ] /` yasak), bu yüzden Firebase kaydı reddediyordu. Anahtar `Grup Adı` oldu ve kayıtlar yazılmadan önce yasak karakterlerden arındırılıyor. Başka bir sorun olursa ekranda artık Firebase'in gerçek hata gövdesi görünür (ör. kural reddi).

## Tema ayarı
`.streamlit/config.toml` dosyasının, `streamlit run` komutunun çalıştığı **depo kökünde** durması gerekir. Zip'teki `spektral_nabiz_final/` klasörünü olduğu gibi yüklerseniz dosyalar bir alt klasörde kalır; içindekileri depo köküne taşıyın. Gümüş renkler yine de CSS ile zorlanır.

## Zeta
- Mikrofonu etkinleştir → **iki alkış** → Zeta kapatana kadar **sürekli dinler**; komuttan sonra veya anlayamazsa alkışa dönmez. "Mikrofonu kapat" (düğme ya da sesle) → yeniden açınca iki alkış beklenir. "Alkışsız başlat" düğmesi alkış beklemeden dinletir.
- Kısa, tanımlı uygulama komutları eylem motorunda doğrulanır. Doğal dildeki genel sorular ise Zeta'nın otomatik araştırmalı sohbet akışına yönlendirilir; yıkıcı/ayar değiştiren eylemler yalnızca allowlist ve parametre doğrulamasından geçerse uygulanır.
- Chrome/Edge Web Speech servisi tercih edilir. Tarayıcı hizmeti kullanılamıyorsa `ZETA_LOCAL_STT=true` ve `requirements-voice-local.txt` kuruluysa CPU int8 faster-whisper yedeği kullanılabilir. Tarayıcı mikrofon izni HTTPS üzerinden verilmelidir.
- Sağ ve sol gümüş dalga çizgileri tam görünümde ve kompakt sayfa görünümünde gösterilir. Mikrofon sesi yükseldikçe ve Zeta konuşurken dalgaların genliği/parlaklığı artar.
- Ekip: *proje katılımcıları hakkında bilgi ver*, *projeyi yapanlar*, *görevlendirmeleri söyle*, *Berat Duran kimdir* (sitenin altında da yazar).
- Öneriler parça parça: *günlük yaşam önerilerini söyle*, *nefes önerisini söyle*, *frekans gerekçesini söyle*, *duygu durumumu söyle*, *BPM'imi / SDNN'imi / RMSSD'imi söyle*, *tümünü söyle*. *Bana öneri ver* yalnızca kısa özet verir.
- *Tony Stark bunu bir mağarada yapabildi* → Zeta konuşmadan `assets/audio/tony_stark.mp3` dosyasını çalar. Ses, sayfa yenilemelerinde iframe'i yeniden oluşturulmayan kalıcı bir bileşende oynatılır. Dosyayı değiştirmek için aynı adla üzerine yazın. (Kamuya açık yayında kullanım hakkını kontrol edin.)
- Örnek komutlar: *test sinyali modunu aç/aktifleştir/başlat/kapat/durdur*, *canlı akışı otomatik yenile*, *veriyi şimdi çek*, *raporlara git*, *grubun adını Ali yap*, *ölçümü bitir ve sonraki veriye geç*, *bana öneri ver*, *önerilen frekansı çal*, *kendini anlat*, *siteyi anlat*, *bana siteyi ve kendini anlatır mısın*, *veri tabanından siteye aktarılan şeyi anlat*, *hangi frekans hangi duyguya etki ediyor*, *kayıtları sil* (onay ister).
- ElevenLabs üretimi, V2'de kullanılan doğrudan `ELEVENLABS_API_KEY` / `ELEVENLABS_VOICE_ID` Secrets adlarıyla tekrar uyumlu hâle getirildi; alternatif isimler ve `[elevenlabs]` TOML bölümü de desteklenir. Cache anahtarı metin, Voice ID, model ve API anahtarı parmak izine bağlıdır.
- Ses duyulmuyorsa: Zeta panelinin altındaki **"Zeta · yazıyla komut ve ses tanılama"** bölümünde API anahtarı/Voice ID varlığı ve hata nedeni görünür. `ELEVENLABS_API_KEY` ve `ELEVENLABS_VOICE_ID` (alternatif yazımlar: `ELEVEN_LABS_API_KEY`, `ELEVEN_LABS_VOICE_ID`) değerlerini Streamlit Secrets'te tanımlayın ve uygulamayı Reboot edin. Voice ID'nin aynı ElevenLabs hesabına ait ve API ile kullanılabilir olduğundan emin olun. `401` anahtar/izin, `404` Voice ID, `402` plan/erişim, `429` kota/servis yanıtıdır. ElevenLabs başarısızsa tarayıcının Türkçe sesi yedek olarak denenir.
- `ANTHROPIC_API_KEY` tanımlanırsa Zeta'nın genel sorulara yanıtı için Anthropic Messages API kullanılır. `ANTHROPIC_FAST_MODEL` yalnızca komut sınıflandırmasında kullanılır. Bu model GPT-6/ChatGPT'nin özel modelini veya tüm araçlarını kopyalamaz.

## Zeta V5 – sohbet, otomatik araştırma ve 3D BioCore

- **Zeta Sohbet** sol menüye ayrı bir görünüm olarak eklendi. Serbest yazışma, Türkçe Markdown yanıtları, sohbet temizleme, hızlı başlangıçlar ve kopyalanabilir Markdown yanıtı içerir.
- Zeta, sorunun güncellik/bilimsel/teknik araştırma gerektirip gerektirmediğini kendi değerlendirir; kullanıcıya araştırma tik kutusu veya manuel araştırma anahtarı gösterilmez. Araştırma gerekiyorsa önce Brave Search, anahtarı yoksa Tavily kullanılır. Arama API anahtarı tanımlanmamışsa durum açıkça gösterilir ve uygulama güvenli fallback ile devam eder.
- Genel sohbet için Anthropic Messages API kullanılır ve yanıtlar SSE üzerinden akıtılır. Varsayılan model `claude-sonnet-5-5`; `ANTHROPIC_MODEL` ile değiştirilebilir. Komut sınıflandırması ayrı, daha hafif `ANTHROPIC_FAST_MODEL` değerini kullanır. Model adları sağlayıcıda değişebilir; uygulama çalıştırılmadan önce resmî model durum sayfası kontrol edilmelidir.
- **Gizlilik sınırı:** Arama sağlayıcısına yalnızca kullanıcının sorusu gönderilir. Ham EKG örnekleri, Firebase token'ı, UID, ad veya e-posta sohbet/arama API'sine aktarılmaz. Kullanıcı EKG/ölçüm bağlamına ilişkin soru sorarsa Zeta'ya yalnızca özet BPM/SDNN/RMSSD, kalite ve sentetik/canlı kaynak bilgisi aktarılır. Anthropic anahtarı yapılandırılmışsa bu özetler Anthropic API'sine gönderilir; bu kurulum tamamen yerel/çevrimdışı LLM değildir.
- API anahtarı yoksa sohbet çökmez; proje tanıtımı ve sınırlı günlük yaşam fallback metinleri çalışır. Kapsamlı genel sohbet ve canlı araştırma için anahtarlar gereklidir.
- Ana Analiz ekranında yerel `sn-heart-anatomy.glb` dosyasını kullanan Three.js/GLTFLoader/OrbitControls 3D görüntüleyici bulunur. Sürükleyerek 360° döndürme, tekerlek/pinch zoom, otomatik dönüş, spektral zemin, yan EKG hatları ve gerçek veri alanları bulunur. Three.js ve yardımcı modülleri jsDelivr üzerinden yüklenir; bu nedenle 3D renderer için internet gerekir.
- GLB, `tools/build_anatomical_heart.py` ile oluşturulmuş anatomy-informed eğitim görselleştirmesidir: miyokard dış yüzeyi, sağ/sol atriyum ve ventrikül hacimleri, aort yayı/dalları, pulmoner damarlar, vena kava, koroner yollar, kapakçık benzeri yaprakçıklar ve şematik ince damar ağı ayrı adlandırılmış mesh gruplarıdır. **Klinik atlas/CT/MRI segmentasyonu veya anatomi uzmanı tarafından doğrulanmış model değildir; kılcal damar ağı şematiktir.** Jüri sunumunda bu sınır açıkça anlatılmalıdır.
- Kalp vurgusu yalnızca görsel senkronizasyondur; gerçek sistol/diyastol simülasyonu değildir. HUD'daki öneri alanı ölçülmüş biyolojik frekans değil, `recommended_hz` deneysel önerisidir. Veri yoksa BPM ve önerilen Hz `N/A` olur. Render FPS etiketi cihazda ölçülen kare hızını gösterir; her bilgisayarda sabit 60 FPS garantisi verilemez.
- Duygu küreleri Türkçedir. Altı ayrı doku, parçacık ve aktif sınıf parlaklığı bulunur. Mevcut öneri motoru doğrudan duygu sınıflandırıcısı olmadığı için görünüm “fizyolojik örüntü/uyarılma eğilimi” olarak adlandırılır; Mutlu/Üzgün sınıfları için model çıktısı bulunmadığı açıkça gösterilir.

### Yeni Zeta anahtarları
`.streamlit/secrets.toml.example` dosyasına eklendi:

```toml
ANTHROPIC_API_KEY = "YOUR_ANTHROPIC_API_KEY"
ANTHROPIC_MODEL = "claude-sonnet-5-5"
ANTHROPIC_FAST_MODEL = "claude-haiku-5-5"
BRAVE_SEARCH_API_KEY = "YOUR_BRAVE_SEARCH_API_KEY"
# Alternatif arama sağlayıcısı
TAVILY_API_KEY = "YOUR_TAVILY_API_KEY"
```

`BRAVE_SEARCH_API_KEY` ve `TAVILY_API_KEY` seçeneklerinden biri yeterlidir. Araştırma gerektiğinde Zeta web araması yapar, erişilebilen ilk dört HTML sayfasından sınırlı metin alır ve yayın tarihi metaverisini inceler; bazı siteler bot erişimini engelleyebilir, bu durumda yalnızca arama özeti kullanılabilir. Arama anahtarları yoksa canlı araştırma yapılamaz. Zeta genel sohbeti için Anthropic anahtarı ayrıca gerekir. Gerçek anahtarları ZIP'e veya GitHub'a koymayın.

Yerel ve isteğe bağlı konuşma tanıma için `pip install -r requirements-voice-local.txt`, ardından Secrets içinde `ZETA_LOCAL_STT = "true"` ayarlayın. Varsayılan model `tiny` ve CPU int8'dir; model dosyası ilk çalıştırmada indirilir. 8 GB RAM'li bilgisayarda daha büyük model seçmek performansı düşürebilir. Chrome/Edge Web Speech API çalışıyorsa normalde tarayıcı tanıma yolu tercih edilir. Sesli doğal dil soruları da Zeta'nın otomatik araştırmalı yanıtına yönlendirilir.

### Çalıştırma ve test

```bash
pip install -r requirements.txt
streamlit run app.py
```

Mevcut ve eklenen otomatik kontroller:

```bash
bash tests/run_all.sh
```

Canlı ESP32/AD8232 bağlantısı bu ZIP'te donanım firmware'i bulunmadığı için fiziksel sensörle uçtan uca doğrulanamaz. Mevcut Firebase veri sözleşmesi korunmuştur: kullanıcıya ait `/users/{uid}/groups/{group_id}` altında `samples`, tercihen `fs` ve `seq`/`timestamp` içeren paket beklenir. ESP32 yazılımının bu paketi göndermesi ve Firebase Rules yetkileri ayrıca test edilmelidir.

## Güvenlik
- CORS ve XSRF koruması açık, statik dosya sunumu kapalı, kullanıcıya teknik traceback gösterimi kapalıdır. Dinamik HTML alanları kaçışlanır; gizli değerler arayüzde gösterilmez.
- Kullanıcı kayıtları `/users/{uid}/subject_records` ve profiller `/users/{uid}/profile` yolunda tutulur. Normal kullanıcı yalnızca kendi UID yolunu okur. ESP32 hâlâ eski `/gruplar/{group_id}` yoluna yazıyorsa bu canlı akış admin hesabında çalışır; normal kullanıcıların canlı veriyi görmesi için ESP32 tarafı da kullanıcı/cihaz UID’sine özel `/users/{uid}/groups/{group_id}` yoluna ve kimlik doğrulamasına geçirilmelidir. ESP32 kaynak kodu bu ZIP içinde olmadığı için donanım tarafındaki geçiş burada yapılamadı.
- Genel kullanım için ziyaretçi/istek kotası veya rate limit eklenmedi. Kimlik doğrulama kodunun hatalı deneme koruması yalnızca hesabı korumak içindir.
- Güvenlik yapılandırması, Firebase Rules örneği ve yapılması gereken depo taramaları `SECURITY_AUDIT.md` içinde. ZIP paketinde `.git` klasörü olmadığı için eski Git commit geçmişi bu teslimatta taranamadı.

## Önemli
- Zeta'nın kural tabanlı motoru ve öneri etiketleri araştırma prototipidir; tıbbi tanı değildir. Frekans eşleşmeleri deneysel hipotezdir (bkz. *Proje & Bilimsel Notlar*).
- Kaynakçayı jüriden önce orijinallerinden doğrulayın.
- Logo: yeni logoyu `assets/logo.png` ve `zeta_component/logo.png` üzerine kopyalayın.


## Zeta analiz bağlamı ve duygu sınıflandırma (V5.1)
- Dosya analizi ve canlı analiz aynı `zeta_analysis_context` oturum nesnesini üretir. `zeta_active_analysis` geriye dönük uyumluluk için korunur.
- Zeta Sohbet yalnızca EKG/ölçümle ilgili soru sorulduğunda aktif özeti bağlama ekler; ilgisiz genel sorularda katılımcı metrikleri LLM'e gönderilmez. Ham örnekler, Firebase token'ı ve UID modele gönderilmez.
- `emotion_classifier.py` varsa `models/emotion_classifier.joblib` modelini kullanır. Model yoksa mevcut `recommendations.py` anahtarlarından yalnızca sınırlı fizyolojik eğilim yedeği üretir. Bu yedek Mutlu/Üzgün tahmin etmez ve güven yüzdesi üretmez.
- Bu ZIP'te eğitilmiş duygu modeli veya öznel duygu etiketli eğitim verisi yoktur. Gerçek model eğitimi için `pip install -r requirements-ml.txt` ve `python train_emotion_model.py --input emotion_labeled.csv` komutlarını kullanın. CSV sütunları ve etikete ilişkin bilimsel koşullar `models/README.md` içinde açıklanmıştır.
- EKG'den spektral frekans bandı/PSD analizi mevcut değil; bağlam yalnızca öneri motorunun atadığı deneysel `recommended_hz` değerini aktarır. Bu değer ölçülmüş EKG frekans bandı değildir.


## V5.2 düzeltme notları (tarihsel)
Bu notlar V5.2 ara sürümünü açıklar; V5.3'te kalp bileşeni Three.js + yerel GLB ile değiştirilmiştir.
- Zeta sohbet avatarları geçerli emojiye sabitlendi; geçmiş kayıtları doğrulanıyor ve araştırma/yanıt hataları sohbet ekranını çökertmeden gösteriliyor.
- Google OAuth rotası ve giriş düğmesi kaldırıldı; normal ve yönetici erişimi e-posta/şifre ile sınırlı. Eski e-posta doğrulama imzaları, eski istemci sırrı mevcutsa uyumluluk için doğrulanmaya devam eder.
- V5.2 ara sürümünde sembolik/prosedürel kalp sahnesi kullanılmıştı. Bu yaklaşım V5.3'te kaldırılarak yerel GLB + Three.js anatomik eğitim görselleştirmesine geçildi. V5.3 modelinin anatomik sınırları için `JURY_READINESS_AUDIT.md` ve `heart_component/assets/models/README.md` dosyalarına bakın.
- Altı duygu küresi ayrı gezegen dokusu ve ayrı renk paleti kullanır. Aktif sınıfta vurgu belirginleşir; sınıflandırıcı veri üretmediğinde duygu tahmini yapılmaz.
- Araştırma sorusu daha anlaşılır dile çekildi; kaynakça `content.py` içindeki `REFERENCES_MD` sabitinden tek başına güncellenebilir.
- Sesli komut, mevcut sürümde tarayıcının Web Speech / SpeechRecognition desteğine bağlıdır; Chrome/Edge ve mikrofon izni gerekir. Bu, PyWebView veya çevrimdışı STT uyumluluğu garantisi değildir.
