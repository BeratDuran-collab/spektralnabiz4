# Spektral Nabız V5.3 — anatomik 3D, Zeta araştırma ve ses iyileştirmeleri

## Bu sürümde
- `heart_component/index.html`: 2D canvas ve sembolik kalp formülü kaldırıldı. Three.js + GLTFLoader + OrbitControls tabanlı WebGL görüntüleyici eklendi; yerel GLB yükleme, gerçek 3B dönme/yakınlaştırma, otomatik dönüş, düşük donanım için 1.4 DPR sınırı ve çizim çağrısı azaltma uygulandı.
- `heart_component/assets/models/sn-heart-anatomy.glb`: 34 birleştirilmiş mesh grubu içeren yerel GLB eklendi. Miyokard yüzeyi, dört oda hacmi, büyük damarlar, pulmoner venler, koroner arter/ven yolları, kapakçık yaprakçıkları, chordae/trabeculae ve şematik mikrodamar ağı adlandırılmıştır.
- `tools/build_anatomical_heart.py`: modelin tekrar üretilebilmesi için parametrik/implicit yüzey ve damar ağı oluşturucusu eklendi.
- `zeta_research.py`: anlamlı soru ve açıklama isteklerinde otomatik araştırma tetiklenir; ilk dört kaynak sayfasından sınırlı metin ve yayın tarihi metaverisi alınır; Brave başarısızsa Tavily yedeklenir; private/local URL ve yönlendirmeler reddedilir.
- `zeta_knowledge.py`: yerel proje dokümanları üzerinde hafif BM25/kelime temelli RAG eklendi; proje sorularında ilgili README, jüri denetimi, dağıtım ve model dokümanı parçaları Zeta'ya aktarılır. EKG/HRV oturum özeti yalnızca soru ölçüm bağlamıyla ilgiliyse LLM'e eklenir.
- `zeta_chat_service.py`: genel sohbet varsayılanı `claude-sonnet-5-5`, yanıt uzunluğu 2600 token; kaynak metinleri ve yayın tarihleri sistem bağlamına eklenir; modelin tarih/kanıt ayrımına dikkat etmesi için talimatlar güçlendirildi.
- `zeta_assistant.py`: model tabanlı komut sınıflandırması JSON şemasıyla sınırlandı; sayfa, örnekleme, yenileme ve uyaran parametreleri eylemden önce doğrulanır.
- `voice_service.py`, `zeta_component/index.html`, `requirements-voice-local.txt`: tarayıcı SpeechRecognition kullanılamadığında isteğe bağlı yerel faster-whisper CPU int8 yolu eklendi. Bu özellik açıkça etkinleştirilmeli ve bağımlılığı kurulmalıdır. Sesli doğal dil soruları da komut sınıflandırmasına takılıp kaybolmak yerine Zeta'nın otomatik araştırma + sohbet yanıt akışına yönlendirilir.
- `emotion_visuals.py`, `styles.py`: duygu kürelerine altı ayrı yüzey haritası, SVG noise dokusu, parçacık katmanı, atmosferik rim ve daha belirgin aktif sınıf vurgusu eklendi. Zeta sohbet giriş kutusu metalik-lacivert tema ile eşitlendi.
- `JURY_READINESS_AUDIT.md`: jüri öncesi kritik bilimsel, donanım, etik, gizlilik ve performans kontrolleri listelendi.

## Doğrulama
- Python derleme ve mevcut otomatik testler.
- GLB 2.0 dosya başlığı, JSON bölümü, adlandırılmış node grupları ve damar grubu sayımı.
- Kalp bileşeninin ES module JavaScript sözdizimi.
- Zeta araştırma URL güvenliği / sayfa çıkarımı / provider fallback / doğal soru algılama testleri.
- Duygu görselleştirmesi için altı küre ve texture tanımları.

## Açık sınırlar
- Anatomik GLB, klinik atlas/segmentasyon kaynaklı veya uzman tarafından onaylanmış model değildir. İnce damar ağı görselleştirme amaçlı şematik mikrodamar ağıdır; gerçek kapiller yatak doğruluğu iddiası taşımaz.
- Üç.js modülleri jsDelivr CDN'den yüklendiği için ilk render için internet gerekir. GLB yereldir.
- Gerçek 60 FPS tüm cihazlarda garanti edilemez; çözünürlük ve draw call sayısı optimize edilmiştir. Donanımda FPS ölçümü yapılmalıdır.
- Local Whisper, `faster-whisper` kurulduğunda ve `ZETA_LOCAL_STT=true` yapıldığında çalışır. İlk model indirme ve 8 GB RAM'li giriş seviyesi CPU'da gecikme olabilir.
- Genel sohbet ve web araştırması Anthropic / Brave / Tavily API anahtarlarına bağlıdır. Bu sürüm GPT-6 veya ChatGPT'nin özel model/yeteneklerini kopyalamaz ve tamamen çevrimdışı değildir.
- ESP32 / AD8232 / OLED fiziksel cihaz akışı, Firebase izinleri ve gerçek 30 gönüllü deneyi bu kod ortamında uçtan uca doğrulanmamıştır.
