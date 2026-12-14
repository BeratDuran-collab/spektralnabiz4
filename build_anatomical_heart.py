"""Build an anatomy-informed holographic heart GLB for Spektral Nabız.

This is an educational visualization mesh, not a clinically validated anatomical model.
Requires: numpy, scikit-image, trimesh.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import trimesh
from skimage.measure import marching_cubes

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "heart_component" / "assets" / "models" / "sn-heart-anatomy.glb"

# Anterior-view coordinates, metres-like normalized units; y is superior.
GRID = {
    "x": np.linspace(-0.95, 0.95, 132, dtype=np.float32),
    "y": np.linspace(-1.20, 1.18, 166, dtype=np.float32),
    "z": np.linspace(-0.82, 0.90, 120, dtype=np.float32),
}


def _ellipsoid_sdf(x, y, z, center, radii, rz=0.0, rx=0.0):
    x0, y0, z0 = center
    dx, dy, dz = x - x0, y - y0, z - z0
    cz, sz = math.cos(rz), math.sin(rz)
    dx, dy = cz * dx + sz * dy, -sz * dx + cz * dy
    cx, sx = math.cos(rx), math.sin(rx)
    dy, dz = cx * dy + sx * dz, -sx * dy + cx * dz
    rxv, ryv, rzv = radii
    q = np.sqrt((dx / rxv) ** 2 + (dy / ryv) ** 2 + (dz / rzv) ** 2 + 1e-9)
    # Approximate signed distance; smooth enough for metaball unions.
    return (q - 1.0) * min(radii)


def _smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def body_field(x, y, z):
    """Asymmetric myocardium shell with tapered apex, basal shoulders and anterior groove.

    The surface is an implicit, non-ellipsoidal organ field; it is not a heart-symbol outline.
    """
    t = (y + 1.12) / 1.95
    tc = np.clip(t, 0.002, 0.998)
    sin_profile = np.power(np.maximum(np.sin(np.pi * tc), 1e-4), 0.58)
    basal_shoulder = 1.0 + 0.38 * np.exp(-((tc - 0.78) / 0.14) ** 2)
    ventricular_lobing = 1.0 + 0.075 * np.cos(2.0 * np.arctan2(z + 0.02, x + 1e-4)) * np.exp(-((tc - 0.40) / 0.34) ** 2)
    width = 0.57 * sin_profile * basal_shoulder * ventricular_lobing + 0.006
    depth = width * (0.70 + 0.06 * np.cos(2.8 * tc))
    x_center = 0.055 + 0.13 * np.power(1.0 - tc, 1.35) + 0.026 * np.sin(4.2 * tc)
    z_center = -0.025 + 0.025 * np.sin(2.4 * tc)
    xn = (x - x_center) / width
    zn = (z - z_center) / depth
    # Superellipse section with a gentle non-circular exponent; this yields a muscular,
    # broad base, asymmetric ventricular contour and a distinctly tapered apex.
    radial = np.power(np.abs(xn) ** 2.35 + np.abs(zn) ** 2.35 + 1e-8, 1.0 / 2.35)
    field = (radial - 1.0) * np.minimum(width, depth)
    # Closed basal/apical caps. The superior base remains broad for the great-vessel roots.
    field = np.maximum(field, -1.12 - y)
    field = np.maximum(field, y - 0.83)
    # The anterior interventricular groove separates the right and left ventricular masses.
    front_weight = np.clip((z - z_center) / np.maximum(depth, 1e-5), 0.0, 1.0)
    groove = 0.052 * np.exp(-((x - 0.045) / 0.068) ** 2) * np.exp(-((y + 0.22) / 0.72) ** 2) * front_weight
    # Atrioventricular sulcus: a shallow curved groove between atrial and ventricular masses.
    av_groove = 0.020 * np.exp(-((y - (0.18 - 0.10*x)) / 0.055) ** 2) * np.clip((z-z_center)/np.maximum(depth,1e-5), 0, 1)
    # Restrained myocardial relief avoids a smooth, toy-like surface.
    relief = 0.008 * np.sin(11.5 * x + 1.9 * y) * np.sin(8.7 * y - 2.3 * z)
    relief += 0.005 * np.sin(18.0 * x + 7.5 * z) * np.cos(12.0 * y)
    return field + groove + av_groove + relief


def make_isosurface(field_fn, bounds=None, step=1):
    x, y, z = GRID["x"], GRID["y"], GRID["z"]
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    values = field_fn(X, Y, Z).astype(np.float32)
    verts, faces, normals, _ = marching_cubes(values, level=0.0, spacing=(
        float(x[1] - x[0]), float(y[1] - y[0]), float(z[1] - z[0])))
    verts += np.array([x[0], y[0], z[0]], dtype=np.float32)
    mesh = trimesh.Trimesh(vertices=verts, faces=faces, process=True)
    mesh.fix_normals()
    return mesh


def chamber_field(center, radii, phase):
    def _field(x, y, z):
        base = _ellipsoid_sdf(x, y, z, center, radii, rz=phase)
        warp = 0.018 * np.sin(8*x + phase) * np.cos(7*y - phase) + 0.012 * np.sin(9*z + y)
        return base + warp
    return _field


def bezier(points, count=38):
    p = np.asarray(points, dtype=np.float64)
    if len(p) == 2:
        t = np.linspace(0, 1, count)[:, None]
        return p[0] * (1-t) + p[1] * t
    # Catmull-Rom over control points, sampled uniformly by segment.
    result = []
    segs = len(p) - 1
    for i in range(segs):
        p0 = p[max(0, i-1)]; p1 = p[i]; p2 = p[i+1]; p3 = p[min(segs, i+2)]
        for t in np.linspace(0, 1, max(3, count // segs), endpoint=(i == segs-1)):
            t2, t3 = t*t, t*t*t
            q = 0.5*((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t2 + (-p0+3*p1-3*p2+p3)*t3)
            result.append(q)
    return np.asarray(result)


def tube_mesh(points, radius, sides=8, taper=True):
    points = np.asarray(points, dtype=np.float64)
    if len(points) < 2:
        return None
    tangents = np.gradient(points, axis=0)
    tangents /= np.maximum(np.linalg.norm(tangents, axis=1, keepdims=True), 1e-8)
    verts, faces = [], []
    ref = np.array([0.0, 0.0, 1.0])
    for i, (p, t) in enumerate(zip(points, tangents)):
        if abs(float(np.dot(t, ref))) > 0.92:
            ref = np.array([0.0, 1.0, 0.0])
        n = np.cross(t, ref); n /= max(np.linalg.norm(n), 1e-8)
        b = np.cross(t, n); b /= max(np.linalg.norm(b), 1e-8)
        u = i / max(1, len(points)-1)
        r = radius * (0.72 + 0.28 * math.sin(math.pi * u)) if taper else radius
        for j in range(sides):
            a = j / sides * math.tau
            verts.append(p + r * (math.cos(a)*n + math.sin(a)*b))
    for i in range(len(points)-1):
        for j in range(sides):
            a = i*sides+j; b = i*sides+(j+1)%sides
            c = (i+1)*sides+(j+1)%sides; d = (i+1)*sides+j
            faces.extend(((a,b,d),(b,c,d)))
    return trimesh.Trimesh(vertices=np.asarray(verts), faces=np.asarray(faces), process=True)


def add_tube(scene, name, points, radius, color, sides=9):
    mesh = tube_mesh(points, radius, sides=sides)
    if mesh is None:
        return
    rgba = np.array(color, dtype=np.uint8)
    mesh.visual.vertex_colors = np.tile(rgba, (len(mesh.vertices), 1))
    scene.add_geometry(mesh, geom_name=name, node_name=name)


def surface_z(xv, yv):
    """Find the anterior body surface crossing at a given x/y; None outside myocardium."""
    zs = np.linspace(0.86, -0.48, 100)
    vals = [float(body_field(np.asarray(xv), np.asarray(yv), np.asarray(z))) for z in zs]
    for i in range(len(zs)-1):
        if vals[i] <= 0 <= vals[i+1]:
            a, b = zs[i], zs[i+1]
            for _ in range(16):
                m = (a+b)/2
                if float(body_field(np.asarray(xv), np.asarray(yv), np.asarray(m))) <= 0:
                    a = m
                else:
                    b = m
            return (a+b)/2 + 0.012
    return None


def surface_path(xy_points, samples=42):
    raw = bezier([(x, y, 0) for x, y in xy_points], samples)
    out = []
    for x, y, _ in raw:
        z = surface_z(float(x), float(y))
        if z is not None:
            out.append((x, y, z))
    return np.asarray(out) if len(out) >= 3 else None


def add_vessel(scene, name, controls, radius, color, surface=False, samples=42, sides=8):
    pts = surface_path(controls, samples) if surface else bezier(controls, samples)
    if pts is not None:
        add_tube(scene, name, pts, radius, color, sides=sides)


def build_scene():
    scene = trimesh.Scene()

    myocardium = make_isosurface(body_field)
    myocardium.visual.vertex_colors = np.tile(np.array([73, 191, 218, 190], dtype=np.uint8), (len(myocardium.vertices), 1))
    scene.add_geometry(myocardium, geom_name="myocardium_outer_surface", node_name="myocardium_outer_surface")

    # Distinct chamber structures: anatomy-informed lumen surfaces, kept translucent for the hologram.
    chamber_specs = [
        ("right_atrium", (-0.245, 0.40, -0.005), (0.155, 0.205, 0.135), -0.20, [77, 202, 239, 115]),
        ("left_atrium", (0.205, 0.41, -0.045), (0.158, 0.195, 0.135), 0.12, [174, 142, 246, 115]),
        ("right_ventricle", (-0.17, -0.19, 0.045), (0.19, 0.36, 0.145), -0.12, [69, 183, 234, 120]),
        ("left_ventricle", (0.19, -0.22, 0.025), (0.205, 0.40, 0.16), 0.16, [231, 113, 194, 120]),
    ]
    for name, center, radii, phase, color in chamber_specs:
        mesh = make_isosurface(chamber_field(center, radii, phase))
        mesh.visual.vertex_colors = np.tile(np.asarray(color, dtype=np.uint8), (len(mesh.vertices), 1))
        scene.add_geometry(mesh, geom_name=name, node_name=name)

    # Septal ridge and papillary/trabecular structures as curved tissue meshes.
    septum = bezier([(0.00, 0.29, 0.17), (0.015, 0.08, 0.22), (0.035, -0.24, 0.20), (0.13, -0.78, 0.045)], 46)
    add_tube(scene, "interventricular_septum_ridge", septum, 0.017, [167, 210, 237, 170], 6)
    for side in (-1, 1):
        for k in range(3):
            x0 = side * (0.075 + k*0.045)
            p = bezier([(x0, -0.12-k*0.07, 0.12), (x0+side*0.025, -0.25-k*0.05, 0.16), (x0+side*0.02, -0.38-k*0.04, 0.11)], 12)
            add_tube(scene, f"trabeculae_{side}_{k}", p, 0.0065, [137, 199, 230, 145], 5)

    # Four valve complexes: curved leaflet sheets and chordae are separate named meshes.
    def leaflet_patch(name, center, direction, color, radius=0.075, height=0.045):
        c = np.asarray(center, dtype=float)
        dx, dy, dz = direction
        axis = np.asarray([dx, dy, dz], dtype=float); axis /= max(np.linalg.norm(axis), 1e-8)
        side = np.cross(axis, np.array([0.0, 0.0, 1.0])); side /= max(np.linalg.norm(side), 1e-8)
        normal = np.cross(axis, side); normal /= max(np.linalg.norm(normal), 1e-8)
        verts, faces = [], []
        rows, cols = 9, 8
        for ri in range(rows + 1):
            u = ri / rows
            for ci in range(cols + 1):
                v = (ci / cols * 2.0 - 1.0)
                width = radius * (1.0 - 0.72 * u) * max(0.1, 1.0 - v*v)
                p = c + axis * (u * height) + side * (v * width) + normal * (0.018 * math.sin(math.pi*u) * (1-v*v))
                verts.append(p)
        for ri in range(rows):
            for ci in range(cols):
                a = ri*(cols+1)+ci; b=a+1; d=(ri+1)*(cols+1)+ci; e=d+1
                faces.extend(((a,b,d),(b,e,d)))
        mesh = trimesh.Trimesh(vertices=np.asarray(verts), faces=np.asarray(faces), process=False)
        mesh.visual.vertex_colors = np.tile(np.asarray(color, dtype=np.uint8), (len(mesh.vertices), 1))
        scene.add_geometry(mesh, geom_name=name, node_name=name)
    valve_colors = [156, 210, 241, 190]
    for valve_name, center, axis, leaflet_count in (
        ("aortic_valve_leaflet", (0.14,0.39,0.06), (0.0,1.0,0.0), 3),
        ("pulmonary_valve_leaflet", (-0.10,0.32,0.12), (-0.1,1.0,0.0), 3),
        ("mitral_valve_leaflet", (0.17,0.12,0.055), (0.0,1.0,0.0), 2),
        ("tricuspid_valve_leaflet", (-0.15,0.12,0.10), (0.0,1.0,0.0), 3),
    ):
        for leaflet in range(leaflet_count):
            theta = math.tau * leaflet / leaflet_count
            offset = (0.035*math.cos(theta), 0, 0.035*math.sin(theta))
            ctr = (center[0]+offset[0], center[1], center[2]+offset[2])
            leaflet_patch(f"{valve_name}_{leaflet+1}", ctr, axis, valve_colors, radius=0.055 if leaflet_count>2 else 0.066, height=0.05)
    for chord in range(12):
        angle = math.tau * chord / 12
        side = -1 if chord < 6 else 1
        start = (side*0.13 + 0.04*math.cos(angle), 0.11, 0.11 + 0.035*math.sin(angle))
        end = (side*0.16 + 0.06*math.cos(angle), -0.22, 0.09 + 0.04*math.sin(angle))
        add_tube(scene, f"chordae_tendineae_{chord+1}", bezier([start, ((start[0]+end[0])/2, -0.04, (start[2]+end[2])/2), end], 14), 0.0035, [163, 204, 231, 160], 5)

    # Great vessels; smooth curves with continuous, tapered, non-cylindrical tube profiles.
    artery = [232, 102, 164, 235]
    vein = [69, 190, 228, 225]
    # Auricles (atrial appendages): organically tapered, bent muscular pouches.
    add_vessel(scene, "right_atrial_appendage", [(-0.27,0.48,0.13),(-0.43,0.56,0.16),(-0.58,0.48,0.18),(-0.61,0.31,0.20)], 0.054, [83, 190, 221, 205], samples=42, sides=10)
    add_vessel(scene, "left_atrial_appendage", [(0.20,0.48,0.08),(0.36,0.56,0.13),(0.51,0.48,0.17),(0.54,0.33,0.20)], 0.049, [174, 133, 232, 205], samples=42, sides=10)
    add_vessel(scene, "ascending_aorta_and_arch", [(0.15,0.38,-0.06),(0.18,0.63,-0.08),(0.19,0.85,-0.10),(0.34,0.94,-0.12),(0.53,0.82,-0.16),(0.55,0.55,-0.21)], 0.072, artery, samples=76, sides=12)
    # Three branches of the aortic arch.
    for i, (x, z) in enumerate(((0.28,-0.12),(0.42,-0.14),(0.54,-0.16))):
        add_vessel(scene, f"aortic_arch_branch_{i+1}", [(x,0.85,z),(x-0.035,1.02,z),(x-0.05,1.20,z+0.015),(x-0.06,1.34,z+0.03)], 0.030-i*0.003, artery, samples=30, sides=9)
    add_vessel(scene, "pulmonary_trunk", [(-0.10,0.31,0.14),(-0.14,0.55,0.16),(-0.17,0.76,0.15),(-0.29,0.87,0.11)], 0.076, [74, 201, 243, 235], samples=60, sides=12)
    add_vessel(scene, "right_pulmonary_artery", [(-0.27,0.78,0.11),(-0.48,0.83,0.05),(-0.64,0.79,0.00)], 0.047, [86, 197, 235, 230])
    add_vessel(scene, "left_pulmonary_artery", [(-0.22,0.81,0.11),(0.00,0.87,0.04),(0.13,0.82,-0.02)], 0.045, [86, 197, 235, 230])
    add_vessel(scene, "superior_vena_cava", [(-0.35,1.24,-0.20),(-0.35,0.91,-0.16),(-0.34,0.62,-0.09),(-0.29,0.38,0.03)], 0.061, vein, samples=60, sides=12)
    add_vessel(scene, "inferior_vena_cava", [(0.25,-1.10,-0.22),(0.25,-0.65,-0.18),(0.21,-0.20,-0.12),(0.19,0.22,-0.08)], 0.058, vein, samples=48, sides=11)
    # Pulmonary venous returns from both lungs to left atrium.
    for i, controls in enumerate((
        [(-0.68,0.28,-0.12),(-0.46,0.35,-0.10),(-0.20,0.42,0.00)],
        [(-0.67,0.60,-0.13),(-0.46,0.58,-0.10),(-0.18,0.49,0.00)],
        [(0.69,0.27,-0.14),(0.46,0.34,-0.12),(0.20,0.43,-0.01)],
        [(0.68,0.62,-0.15),(0.44,0.62,-0.12),(0.17,0.51,-0.02)],
    )):
        add_vessel(scene, f"pulmonary_vein_{i+1}", controls, 0.033, [113, 148, 233, 215], samples=32, sides=8)

    # Major coronary arteries and cardiac veins, routed over the anterior myocardium.
    red = [241, 96, 165, 245]
    blue = [81, 204, 239, 235]
    major = [
        ("left_coronary_main", [(0.12,0.40),(0.08,0.31),(0.03,0.25)], 0.012, red),
        ("left_anterior_descending", [(0.03,0.29),(0.03,0.06),(0.06,-0.22),(0.10,-0.56),(0.17,-0.88)], 0.009, red),
        ("left_circumflex", [(0.04,0.27),(0.24,0.34),(0.43,0.27),(0.54,0.08),(0.48,-0.04)], 0.009, red),
        ("right_coronary_artery", [(-0.20,0.36),(-0.40,0.27),(-0.48,0.04),(-0.42,-0.25),(-0.28,-0.50)], 0.011, red),
        ("great_cardiac_vein", [(0.12,-0.80),(0.08,-0.48),(0.04,-0.18),(0.14,0.12),(0.27,0.31)], 0.007, blue),
        ("middle_cardiac_vein", [(-0.28,-0.52),(-0.18,-0.28),(-0.09,-0.02),(-0.08,0.18)], 0.007, blue),
    ]
    for name, controls, r, col in major:
        add_vessel(scene, name, controls, r, col, surface=True, samples=58, sides=8)

    # Dense, branching microvascular illustration. These are schematic arterioles/venules,
    # not a claim of a histologically accurate capillary bed.
    rng = np.random.default_rng(2204)
    seed_lines = [
        ((0.07,-0.02),(0.33,-0.22)), ((0.06,-0.18),(-0.26,-0.34)),
        ((0.12,-0.36),(0.39,-0.55)), ((-0.20,-0.18),(-0.43,0.00)),
        ((0.30,0.18),(0.48,0.02)), ((-0.30,0.06),(-0.45,-0.20)),
        ((0.01,-0.55),(-0.18,-0.73)), ((0.24,-0.48),(0.35,-0.76)),
        ((-0.10,0.03),(-0.32,-0.12)), ((0.30,-0.05),(0.43,-0.22)),
        ((-0.02,-0.34),(0.22,-0.42)), ((0.05,0.08),(0.28,0.03)),
    ]
    vessel_index = 0
    for branch_id, (start, end) in enumerate(seed_lines):
        a = np.array(start, dtype=float); b = np.array(end, dtype=float)
        parent = np.linspace(a, b, 14)
        for side in (-1, 1):
            base_idx = int(rng.integers(3, 10))
            base = parent[base_idx]
            direction = b-a
            norm = np.linalg.norm(direction) or 1
            normal = np.array([-direction[1], direction[0]])/norm
            drift = side * normal * float(rng.uniform(.10,.22)) + direction * float(rng.uniform(.08,.18))
            mid = base + drift
            end2 = mid + side*normal*float(rng.uniform(.06,.12)) + direction*float(rng.uniform(.08,.16))
            pts2 = surface_path([tuple(base), tuple(mid), tuple(end2)], 17)
            if pts2 is not None:
                add_tube(scene, f"microvascular_branch_{vessel_index:03d}", pts2, float(rng.uniform(.0040,.0062)), [206, 138, 235, 205] if side > 0 else [104, 211, 241, 180], 6)
                vessel_index += 1
            # Tiny tertiary branches, progressively thinner, create the spectral capillary-like texture.
            anchor = mid
            for tertiary in range(2):
                tside = -1 if tertiary == 0 else 1
                tip = anchor + tside*normal*float(rng.uniform(.035,.075)) + direction*float(rng.uniform(.035,.085))
                pts3 = surface_path([tuple(anchor), tuple((anchor+tip)/2), tuple(tip)], 10)
                if pts3 is not None:
                    add_tube(scene, f"microvascular_fine_{vessel_index:03d}", pts3, float(rng.uniform(.0024,.0038)), [150, 185, 245, 185], 5)
                    vessel_index += 1

    # Merge dense, visually similar substructures to lower WebGL draw calls on entry-level PCs.
    def merge_group(predicate, merged_name):
        names = [name for name in list(scene.geometry.keys()) if predicate(name)]
        if len(names) < 2:
            return
        merged = trimesh.util.concatenate([scene.geometry[name] for name in names])
        scene.delete_geometry(names)
        scene.add_geometry(merged, geom_name=merged_name, node_name=merged_name)

    merge_group(lambda n: n.startswith("microvascular_"), "microvascular_capillary_network")
    merge_group(lambda n: n.startswith("chordae_tendineae_"), "chordae_tendineae_network")
    merge_group(lambda n: n.startswith("trabeculae_"), "trabeculae_network")
    for valve in ("aortic", "pulmonary", "mitral", "tricuspid"):
        merge_group(lambda n, v=valve: n.startswith(v + "_valve_leaflet_"), valve + "_valve_leaflets")

    # Node metadata to help future annotation / inspection tools.
    scene.metadata["model_name"] = "Spektral Nabız anatomy-informed holographic heart"
    scene.metadata["model_scope"] = "Educational illustrative external anatomy with schematic microvascular detail; not clinical"
    scene.metadata["built_from"] = "Project-local procedural surface and vessel mesh"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    scene.export(OUT, file_type="glb")
    print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes), geometries={len(scene.geometry)}")
    print("geometry names:", ", ".join(sorted(scene.geometry.keys())))


if __name__ == "__main__":
    build_scene()
