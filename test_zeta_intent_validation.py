import sys
sys.path.insert(0, 'tests/stubs')
sys.path.insert(0, '.')
import types
import streamlit
components_pkg = types.ModuleType('streamlit.components')
components_v1 = types.ModuleType('streamlit.components.v1')
def declare_component(name, **kwargs):
    def component(*args, **kw):
        return kw.get('default')
    return component
components_v1.declare_component = declare_component
components_pkg.v1 = components_v1
sys.modules['streamlit.components'] = components_pkg
sys.modules['streamlit.components.v1'] = components_v1
import zeta_assistant

assert zeta_assistant._is_natural_question('EKG sinyali nasıl işlenir ve neden önemlidir?')
assert not zeta_assistant._is_natural_question('canlı EKG akışını başlat')

ok = zeta_assistant._validate_llm_intent({'intent': 'set_poll', 'params': {'value': 5}}, 'yenileme aralığını beş saniye yap')
assert ok is not None and ok.name == 'set_poll' and ok.params['value'] == 5
assert zeta_assistant._validate_llm_intent({'intent': 'set_poll', 'params': {'value': 99}}, 'aralığı 99 yap') is None
assert zeta_assistant._validate_llm_intent({'intent': 'navigate', 'params': {'page': 'Bilinmeyen sayfa'}}, 'şuraya git') is None
assert zeta_assistant._validate_llm_intent({'intent': 'delete_all', 'params': {}}, 'hepsini sil') is None
assert zeta_assistant._validate_llm_intent({'intent': 'set_stimulus', 'params': {'value': 'Sahte koşul'}}, 'başka uyaran') is None
print('Zeta komut sınıflandırması / izinli eylem ve parametre doğrulama: OK')
