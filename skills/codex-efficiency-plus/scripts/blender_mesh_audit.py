"""Inspect named evaluated meshes at the current frame; no saving or mesh editing."""
import argparse
import json
import math
import sys


def metrics(mesh):
    mesh.calc_loop_triangles()
    vertices = len(mesh.vertices)
    polygons = len(mesh.polygons)
    nonfinite = sum(not all(math.isfinite(float(x)) for x in v.co) for v in mesh.vertices)
    zero = invalid = 0
    for p in mesh.polygons:
        area = float(p.area)
        if not math.isfinite(area):
            invalid += 1
        elif area == 0:
            zero += 1
    return {'vertices': vertices, 'polygons': polygons, 'triangles': len(mesh.loop_triangles),
            'nonfinite_vertices': nonfinite, 'zero_area_polygons': zero, 'nonfinite_polygon_areas': invalid,
            'uv_layers': [u.name for u in mesh.uv_layers], 'materials': [m.name if m else None for m in mesh.materials]}


def audit(bpy, names):
    if not names:
        raise ValueError('select at least one exact mesh object name')
    scene = bpy.context.scene
    selected = []
    for name in dict.fromkeys(names):
        obj = scene.objects.get(name)
        if obj is None or obj.type != 'MESH':
            raise ValueError(f'not a mesh object in current scene: {name!r}')
        selected.append(obj)
    graph = bpy.context.evaluated_depsgraph_get()
    rows = []
    for obj in selected:
        evaluated = obj.evaluated_get(graph)
        try:
            mesh = evaluated.to_mesh(preserve_all_data_layers=True, depsgraph=graph)
            if mesh is None:
                raise ValueError(f'no evaluated mesh: {obj.name!r}')
            rows.append({'name': obj.name, **metrics(mesh)})
        finally:
            evaluated.to_mesh_clear()
    return {'schema': 1, 'blender_version': bpy.app.version_string, 'frame': scene.frame_current,
            'objects': rows, 'note': 'Evaluated local mesh at current frame; excludes separate instances, export triangulation, animation, UV overlap and visual quality.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--object', action='append', required=True)
    args = p.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    import bpy
    print('CODEX_EFFICIENCY_MESH ' + json.dumps(audit(bpy, args.object), ensure_ascii=True, allow_nan=False, separators=(',', ':')))

if __name__ == '__main__':
    main()
