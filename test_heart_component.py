from pathlib import Path
import json
import struct

html = Path('heart_component/index.html').read_text(encoding='utf-8')
model = Path('heart_component/assets/models/sn-heart-anatomy.glb')
assert 'id="scene"' in html and 'WebGLRenderer' in html and 'GLTFLoader' in html
assert 'OrbitControls' in html and 'enableDamping=true' in html
assert 'requestAnimationFrame(animate)' in html and 'setPixelRatio(Math.min(window.devicePixelRatio||1,1.4))' in html
assert 'heartOutline' not in html and 'Math.pow(Math.sin(t),3)' not in html
assert 'HEART RATE' in html and "'N/A'" in html
assert 'SÜRÜKLE: 360° DÖNDÜR' in html
assert model.exists() and model.stat().st_size > 500_000
raw = model.read_bytes()
magic, version, total_length = struct.unpack_from('<4sII', raw, 0)
assert magic == b'glTF' and version == 2 and total_length == len(raw)
chunk_length, chunk_type = struct.unpack_from('<I4s', raw, 12)
assert chunk_type == b'JSON'
metadata = json.loads(raw[20:20+chunk_length].decode('utf-8'))
node_names = {node.get('name','') for node in metadata.get('nodes',[])}
required = {'myocardium_outer_surface','right_atrium','left_atrium','right_ventricle','left_ventricle',
            'ascending_aorta_and_arch','pulmonary_trunk','superior_vena_cava','inferior_vena_cava',
            'left_anterior_descending','left_circumflex','right_coronary_artery'}
assert required.issubset(node_names), required-node_names
assert 'microvascular_capillary_network' in node_names and 'chordae_tendineae_network' in node_names
assert 'aortic_valve_leaflets' in node_names and 'tricuspid_valve_leaflets' in node_names
assert 'klinik referans model değildir' in html
print('Anatomik 3D GLB / odacıklar / büyük damarlar / koroner ve şematik mikrodamar ağı / 360° görüntüleyici: OK')
