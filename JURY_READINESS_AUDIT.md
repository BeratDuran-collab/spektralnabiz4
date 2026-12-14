# Spektral Nabız — jüri öncesi teknik ve bilimsel risk denetimi (V5.3)

Bu kontrol listesi, ZIP içindeki Python/Streamlit kodu, testler, site metinleri ve mevcut proje tarifine göre hazırlanmıştır. Fiziksel ESP32/AD8232 cihazı, Firebase projesi, API hesapları ve 30 katılımcı üzerinde gerçek deney yapılmadan “tamamen hatasız” veya “klinik olarak doğrulanmış” sonucu verilemez.

## Kodda yapılan düzeltmeler

| Alan | V5.3 düzenlemesi | Kalan doğrulama |
|---|---|---|
| 3D kalp | Sembol kalp denklemi kaldırıldı; yerel GLB + WebGL/OrbitControls görüntüleyici eklendi. | Anatomik uzman incelemesi, mobil/masaüstü gerçek tarayıcı ve 360° kontrol testi. |
| 3D performans | Tekrar eden mikrodamar/chordae/kapak meshleri birleştirildi; DPR 1.4 ile sınırlandı; yalnızca organ ve oda yüzeylerine tel katman eklendi. | En düşük hedef bilgisayarda Chrome/Edge FPS ölçümü. Sabit 60 FPS garanti edilemez. |
| Duygu küreleri | Altı ayrı palet, SVG yüzey haritası, fraktal noise ve parçacık katmanı eklendi. | Gerçek cihazda animasyon akıcılığı ve reduced-motion testi. |
| Zeta araştırma | Soru algılaması, kaynak sayfası metni/tarih çıkarımı ve Brave→Tavily fallback eklendi. | Gerçek API anahtarları, kota, robot engeli, bozuk/eksik kaynaklarla uçtan uca test. |
| Komut anlama | LLM komut çıktısı izinli intent ve tiplenmiş parametrelerle doğrulanıyor. | Mikrofon aksanları, gürültü, kısa/uzun doğal cümlelerle saha testi. |
| Ses | Tarayıcı STT yanında isteğe bağlı yerel faster-whisper CPU yolu eklendi. | `faster-whisper` kurulumu, model indirme, mikrofon izinleri, yerel cihaz gecikmesi. |
| Sohbet teması | Chat composer metalik-lacivert tema ile eşitlendi. | Streamlit Cloud üzerinde görsel doğrulama. |

## Jüri önünde mutlaka açıklanması gereken bilimsel sınırlar

1. **Kalp modeli:** V5.3 GLB, bu projede oluşturulmuş prosedürel ve anatomy-informed bir eğitim görselleştirmesidir. Dört oda, büyük damarlar, koroner yollar, kapakçık benzeri yaprakçıklar ve şematik mikrodamar ağı görünür. Ancak klinik atlas/CT/MRI segmentasyonu veya uzman onayıyla doğrulanmadığı için “hatasız gerçek anatomi” ya da “gerçek kapiller sistem” olarak sunulmamalıdır. Jüri öncesi biyoloji/anatomi veya biyomedikal uzmanı incelemesi gerekir.
2. **EKG örnekleme frekansı:** Site dokümanında 100 Hz'in RR/HRV ölçümü için sınırlı olduğu ve 250 Hz+ örneklemenin tercih edildiği yazılıdır. ESP32 firmware'inin gerçek örnekleme hızı, zaman damgası düzenliliği ve ADC pininin Wi-Fi ile uyumu cihazda ölçülmelidir. Kodda yazan `fs` değeri değil, gerçek ölçülen zaman aralığı kanıt olmalıdır.
3. **Sinyal doğrulama:** R tepesi algılama, artefakt temizleme ve BPM/SDNN/RMSSD sonuçları bir referans EKG cihazı veya doğrulanmış kayıtla karşılaştırılmadan klinik doğruluk iddiası yapılmamalıdır. Hareket, elektrot teması, örnekleme frekansı ve ölçüm süresi sonuçları etkiler.
4. **Duygu çıkarımı:** Kalp hızı/HRV tek başına mutluluk, üzüntü veya stres tanısı koymaz. Uygulama etiketleri yalnızca fizyolojik uyarılma eğilimidir. Öznel anket yanıtları ayrı kaydedilmeli ve fizyolojik metriklerle birebir aynı şey gibi sunulmamalıdır.
5. **Frekans önerileri:** 174/396/432/528/639/741 Hz eşleştirmeleri tedavi yöntemi değildir. Çalışmada ses seviyesi ve uyaran süresi sabitlenmeli, uyaran sırası dengelenmeli, mümkünse kontrol/sahte uyaran koşulu kullanılmalıdır. “Frekans duyguyu iyileştirir” yerine test edilebilir hipotez anlatılmalıdır.

## 30 gönüllü deneyi öncesi saha kontrolü

- Katılımcıları “hasta” yerine gönüllü/katılımcı olarak tanımlayın. Yaş, veli onayı, bilgilendirilmiş onam ve okul/kurum izinlerini danışman öğretmenle yazılı olarak netleştirin.
- Her katılımcıya yeni, tek kullanımlık üç EKG elektrodu kullanın. Yapışkanlı jel pedleri katılımcılar arasında paylaşmayın. Üç renkli kablolar tekrar kullanılabilir; her kullanımdan sonra uygun şekilde temizlenmeli ve hasar kontrolü yapılmalıdır.
- ESP32/AD8232 insan bağlantısındayken şebeke/USB kaynaklı elektrik güvenliği ve izolasyon, deneyden önce uzman tarafından değerlendirilmelidir. Bu prototipi tıbbi cihaz gibi kullanmayın.
- Deney koşullarını eşitleyin: oturma pozisyonu, oda sessizliği/sıcaklığı, dinlenme süresi, ses seviyesi, kulaklık tipi, uyaran sırası ve her aşamanın süresi.
- Her aşama için gerçek kayıt süresi, örnekleme frekansı, geçerli RR sayısı, sinyal kalitesi ve artefakt oranını raporlayın. Kalite koşulu sağlanmayan kayıtta HRV üretmeyin; `N/A` gösterin.
- Gerçek ad yerine kod (K-01 … K-30) kullanın. Katılımcı adı/e-posta ile sağlık verisini aynı tabloda tutmayın. Ham EKG ve anket verilerine erişimi sınırlayın; paylaşım öncesi kimlik bilgilerini çıkarın.
- Önceden belirlenmiş birincil sonuç ölçütü seçin (ör. aşamalar arası ortalama BPM farkı veya RMSSD değişimi). Birden fazla karşılaştırma yapılacaksa istatistiksel analiz planını danışmanla belirleyin; 30 kişi otomatik olarak yeterli örneklem demek değildir.

## Gizlilik ve bağlantı sınırları

- Anthropic anahtarı etkinse sohbet mesajı Anthropic API'sine gönderilir. Türetilmiş EKG/HRV özeti yalnızca kullanıcı ölçüm/analiz bağlamında soru sorarsa eklenir. Brave/Tavily araması etkinse soru metni arama sağlayıcısına gönderilir. Bu nedenle V5.3 tamamen yerel/kapalı devre yapay zekâ değildir.
- Ham EKG örnekleri web arama sağlayıcısına gönderilmez; Zeta sohbetine yalnızca ölçümle ilgili sorularda mevcut ölçümün özetlenmiş metrikleri eklenebilir. Katılımcı adı, UID, e-posta veya tanımlayıcı bilgi yazmayın.
- Gerçek API anahtarları `secrets.toml` içinde kalmalı; GitHub'a yalnızca `secrets.toml.example` yüklenmelidir. Firebase Rules'da kullanıcıya özel okuma/yazma, ESP32 cihaz erişimi ve admin yolu ayrıca doğrulanmalıdır.
- Zeta internet araştırması yapabilmek için dış servislere bağlıdır. İnternet kesilirse kapsamlı canlı araştırma çalışmaz; uygulama bunu kullanıcıya bildirmelidir.

## Uygulama kabul testi (yayından önce)

- Windows Chrome ve Edge: giriş, sohbet, otomatik araştırma, kaynak açma, TTS, STT, canlı analiz, dosya analizi, raporlar.
- Masaüstü PyWebView hedefleniyorsa: Web Speech API varsayılmamalı; yerel Whisper yolu ve Three.js modüllerinin internet/yerel paket davranışı ayrıca test edilmeli.
- Telefon/tablet: 360° kalp, pinch zoom, duygu küreleri, chat input, sayfa taşması.
- Zayıf PC: model yüklenme süresi, ölçülen FPS, CPU/RAM kullanımı ve tarayıcı konsol hataları kaydedilmeli.
- API anahtarı yok, kota dolu, ağ kesik, 3D asset yok, Firebase erişimi reddedildi, elektrot teması bozuk durumlarının her birinde kullanıcıya anlaşılır hata gösterilmeli; sessizce sahte veri üretmemeli.

## Açıkça doğrulanmamış

Bu çalışma ortamında gerçek ESP32/AD8232/OLED donanımı, Firebase kuralları, Anthropic/Brave/Tavily/ElevenLabs hesap anahtarları, Streamlit Cloud, Windows PyWebView ve katılımcılar üzerinde uçtan uca test yapılamadı. V5.3 kod paketi otomatik kontrollerden geçse de saha ve yayın öncesi kabul testleri zorunludur.
