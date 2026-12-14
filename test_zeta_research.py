import sys
sys.path.insert(0, '.')
sys.path.insert(0, 'tests/stubs')
from unittest.mock import patch

import requests
from zeta_research import should_research, search_sources, _is_public_http_url, _PageText

assert not should_research('Merhaba Zeta')
assert should_research('EKG sinyali nasıl işlenir?')
assert should_research('2026 yılında güncel Anthropic model kimlikleri nelerdir?')
assert should_research('Uyku hijyeni konusunda bilimsel kaynakları karşılaştır.')
assert should_research('Bunu neden böyle yaptın?')
assert not should_research('Sohbeti temizle')
assert not _is_public_http_url('http://127.0.0.1/admin')
assert not _is_public_http_url('http://localhost:8501')
assert not _is_public_http_url('file:///etc/passwd')

parser = _PageText()
parser.feed('<html><head><title>Kaynak başlığı</title><meta property="article:published_time" content="2026-12-01"></head><body><nav>Menü</nav><main><p>Bu bilimsel sayfanın ana içeriği yeterince uzun ve anlamlı olmalıdır.</p><script>zararlı()</script></main></body></html>')
assert 'Kaynak başlığı' in ' '.join(parser.title_parts)
assert parser.dates[0] == '2026-12-01'
assert 'bilimsel sayfanın ana içeriği' in ' '.join(parser.text_parts)
assert 'zararlı' not in ' '.join(parser.text_parts)

class FakeResponse:
    ok = True
    def json(self):
        return {'web': {'results': [
            {'title': 'Kaynak A', 'url': 'https://example.com/a', 'description': '<strong>Güvenilir</strong> kısa özet', 'age': '2 gün önce'},
            {'title': 'Geçersiz URL', 'url': 'javascript:alert(1)', 'description': 'atılmalı'},
        ]}}

with patch('zeta_research.secret', side_effect=lambda name: 'fake-key' if name == 'BRAVE_SEARCH_API_KEY' else ''), \
     patch('zeta_research.requests.get', return_value=FakeResponse()) as get, \
     patch('zeta_research._fetch_page', return_value=('', '', '')):
    rows, message = search_sources('EKG sinyali nasıl işlenir?')
    assert len(rows) == 1 and rows[0]['url'] == 'https://example.com/a'
    assert '<strong>' not in rows[0]['snippet'] and '1 kaynak' in message
    assert get.call_args.kwargs['headers']['X-Subscription-Token'] == 'fake-key'

# Brave fails -> Tavily is tried automatically.
with patch('zeta_research.secret', side_effect=lambda name: 'fake-key' if name in ('BRAVE_SEARCH_API_KEY','TAVILY_API_KEY') else ''), \
     patch('zeta_research._brave_search', side_effect=requests.Timeout()), \
     patch('zeta_research._tavily_search', return_value=[{'title':'Tavily result','url':'https://example.org','snippet':'özet','published':'','provider':'Tavily'}]), \
     patch('zeta_research._fetch_page', return_value=('', '', '')):
    rows, message = search_sources('Güncel bilimsel kaynakları araştırır mısın?')
    assert len(rows) == 1 and rows[0]['provider'] == 'Tavily' and 'Yedek sağlayıcı' in message

with patch('zeta_research.secret', return_value=''):
    rows, message = search_sources('güncel bilimsel araştırma')
    assert not rows and 'tanımlanmamış' in message

with patch('zeta_research.secret', side_effect=lambda name: 'fake-key' if name == 'BRAVE_SEARCH_API_KEY' else ''), \
     patch('zeta_research.requests.get', side_effect=requests.Timeout()):
    rows, message = search_sources('en yeni EKG standardı nedir?')
    assert not rows and 'zaman aşımı' in message

print('Zeta otomatik araştırma / tam metin çıkarımı / URL güvenliği / yedek sağlayıcı: OK')
