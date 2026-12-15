"""Read-only inventory of an already-loaded trusted Blender scene.

Run inside Blender via --python; stdout contains a single marked JSON record
in addition to Blender's own logging. No mutation, rendering, or export.
"""
import argparse
from collections import Counter
import json
import math
import sys


def vector(values):
    # Strict JSON has no NaN or Infinity. Report invalid components as null.
    return [v if math.isfinite(v) else None for v in map(float, values)]


def mesh_counts(mesh):
    return {"vertices": len(mesh.vertices), "edges": len(mesh.edges),
            "polygons": len(mesh.polygons)}


def object_detail(obj):
    data = obj.data
    result = {"name": obj.name, "type": obj.type,
              "dimensions_current": vector(obj.dimensions),
              "scale": vector(obj.scale),
              "parent": obj.parent.name if obj.parent is not None else None,
              "modifiers": [{"name": m.name, "type": m.type} for m in obj.modifiers],
              "materials": [s.material.name if s.material is not None else None
                            for s in obj.material_slots]}
    if obj.type == "MESH":
        result.update(base_mesh=mesh_counts(data), uv_layers=[u.name for u in data.uv_layers])
    if obj.type == "ARMATURE":
        result["bones"] = len(data.bones)
    anim = obj.animation_data
    result["active_action"] = anim.action.name if anim is not None and anim.action is not None else None
    return result


def select_exact(collection, names, kind):
    by_name = {item.name: item for item in collection}
    missing = [name for name in names if name not in by_name]
    if missing:
        raise ValueError(f"unknown {kind} name(s): {missing!r}")
    return [by_name[name] for name in dict.fromkeys(names)]


def inventory(bpy, object_names=(), action_names=(), names=False):
    scene = bpy.context.scene
    objects = list(scene.objects)
    actions = list(bpy.data.actions)
    selected_objects = select_exact(objects, object_names, "scene object")
    selected_actions = select_exact(actions, action_names, "file action")
    types = Counter(obj.type for obj in objects)
    # Per-object base totals intentionally count shared meshes per object.
    # They do not measure rendered triangles, modifier output or instance expansion.
    base_totals = Counter(vertices=0, edges=0, polygons=0)
    for obj in objects:
        if obj.type == "MESH":
            base_totals.update(mesh_counts(obj.data))
    render = scene.render
    report = {
        "schema": 1,
        "blender_version": bpy.app.version_string,
        "scene": scene.name,
        "scene_objects_by_type": dict(sorted(types.items())),
        "base_mesh_totals_per_object": dict(base_totals),
        "file_counts": {"actions": len(actions), "armatures": len(bpy.data.armatures),
                        "materials": len(bpy.data.materials)},
        "scene_frame_range": [scene.frame_start, scene.frame_end],
        "frame_rate": {"fps": render.fps, "fps_base": vector([render.fps_base])[0]},
        "objects": [object_detail(obj) for obj in selected_objects],
        "actions": [{"name": action.name, "frame_range": vector(action.frame_range)}
                    for action in selected_actions],
    }
    if names:
        report["scene_object_names"] = sorted(obj.name for obj in objects)
        report["file_action_names"] = sorted(action.name for action in actions)
    return report


def main(argv=None):
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--object", action="append", default=[])
    parser.add_argument("--action", action="append", default=[])
    parser.add_argument("--names", action="store_true")
    args = parser.parse_args(argv)
    import bpy
    report = inventory(bpy, args.object, args.action, args.names)
    print("CODEX_EFFICIENCY_BLENDER " + json.dumps(report, ensure_ascii=True,
                                                allow_nan=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
