import sys
sys.path.insert(0, ".")
from zeta_knowledge import retrieve_project_knowledge

result = retrieve_project_knowledge('anatomik 3D kalp kapakçık ve mikrodamar ağı nasıl oluşturuldu?')
assert '[P1]' in result and 'heart_component' in result and 'mikrodamar' in result.lower()
assert 'secrets.toml' not in result or 'gerçek anahtar' in result.lower()
result2 = retrieve_project_knowledge('Firebase kullanıcı veri güvenliği ve Secrets ayarları')
assert result2 and 'Firebase' in result2
print('Zeta yerel proje RAG / doküman alıntıları: OK')
