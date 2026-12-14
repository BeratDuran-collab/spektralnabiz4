import base64
from unittest.mock import patch
from voice_service import transcribe_audio_base64

with patch('voice_service.secret', side_effect=lambda name, default='': 'false' if name == 'ZETA_LOCAL_STT' else default):
    text, note = transcribe_audio_base64(base64.b64encode(b'example valid audio payload').decode(), 'audio/webm')
    assert text == '' and 'kapalı' in note.lower()

with patch('voice_service.secret', side_effect=lambda name, default='': 'true' if name == 'ZETA_LOCAL_STT' else default):
    text, note = transcribe_audio_base64('not_base64###', 'audio/webm')
    assert text == '' and 'okunamadı' in note.lower()
print('Yerel ses tanıma: devre dışı / bozuk payload güvenli geri dönüş: OK')
