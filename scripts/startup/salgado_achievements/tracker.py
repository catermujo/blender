"""Lightweight auto-detection for objective Blender animation & posing achievements."""

from __future__ import annotations

import bpy
from bpy_extras import anim_utils

from . import storage, toast

_POLL_INTERVAL_SEC = 1.0
_last_operator_count = 0
_saw_constant_interpolation = False
_timer_registered = False


def unlock(achievement_id: str) -> bool:
    """Unlock an achievement if not already unlocked, and show a Steam toast."""
    if storage.mark_unlocked(achievement_id):
        toast.enqueue_toast(achievement_id)
        return True
    return False


def _iter_fcurves(adt: bpy.types.AnimData):
    if adt is None or adt.action is None:
        return
    try:
        slot = getattr(adt, "action_slot", None)
        if slot is not None:
            cbag = anim_utils.action_get_channelbag_for_slot(adt.action, slot)
            if cbag is not None:
                yield from cbag.fcurves
                return
    except Exception:
        pass
    fcurves = getattr(adt.action, "fcurves", None)
    if fcurves is not None:
        yield from fcurves


def _check_operators() -> None:
    global _last_operator_count

    wm = getattr(bpy.context, "window_manager", None)
    if wm is None:
        return
    ops = wm.operators
    count = len(ops)
    if count <= _last_operator_count:
        _last_operator_count = count
        return

    new_ops = ops[_last_operator_count:count]
    _last_operator_count = count

    for op in new_ops:
        bl_id = getattr(op, "bl_idname", "")
        if bl_id in {"POSE_OT_loc_clear", "POSE_OT_rot_clear", "POSE_OT_scale_clear"}:
            unlock("ctrl_z_copilot")
        elif bl_id == "RENDER_OT_opengl":
            unlock("playblast_veteran")
        elif bl_id == "POSE_OT_paste":
            props = getattr(op, "properties", None)
            if props is not None and getattr(props, "flipped", False):
                unlock("mirror_match")
        elif bl_id == "POSE_OT_breakdown":
            unlock("in_betweenie")
        elif bl_id == "GRAPH_OT_euler_filter":
            unlock("gimbal_exorcist")
        elif bl_id.startswith("GRAPH_OT_") and bl_id not in {
            "GRAPH_OT_view_all",
            "GRAPH_OT_view_selected",
            "GRAPH_OT_select_all",
            "GRAPH_OT_clickselect",
        }:
            unlock("tamer_of_curves")


def _check_scene_state() -> None:
    global _saw_constant_interpolation

    scene = getattr(bpy.context, "scene", None)
    if scene is None:
        return

    auto_key = bool(getattr(scene.tool_settings, "use_keyframe_insert_auto", False))
    fps = max(1, int(getattr(scene.render, "fps", 24)))
    active_obj = getattr(bpy.context, "active_object", None)
    in_pose_mode = active_obj is not None and active_obj.type == "ARMATURE" and active_obj.mode == "POSE"

    # Count saved pose assets in the file
    if not storage.is_unlocked("asset_hoarder"):
        pose_assets = sum(1 for act in bpy.data.actions if getattr(act, "asset_data", None) is not None)
        if pose_assets >= 5:
            unlock("asset_hoarder")

    for obj in scene.objects:
        adt = getattr(obj, "animation_data", None)

        # NLA Alchemist: >= 2 NLA strips
        if adt is not None and not storage.is_unlocked("nla_alchemist"):
            total_strips = sum(len(track.strips) for track in adt.nla_tracks)
            if total_strips >= 2:
                unlock("nla_alchemist")

        if obj.type != "ARMATURE":
            continue

        # Check pose bones for IK, Motion Paths, and non-XYZ rotation modes
        has_ik = False
        has_motion_path = False
        has_alt_rot = False
        if obj.pose is not None:
            for pbone in obj.pose.bones:
                if not has_motion_path and getattr(pbone, "motion_path", None) is not None:
                    has_motion_path = True
                if not has_alt_rot and pbone.rotation_mode not in {"XYZ", "QUATERNION"}:
                    has_alt_rot = True
                if not has_ik:
                    for c in pbone.constraints:
                        if c.type in {"IK", "SPLINE_IK"} and not c.mute:
                            has_ik = True
                            break

        if has_motion_path:
            unlock("arc_reactor")
        if has_alt_rot and in_pose_mode and obj == active_obj:
            unlock("gimbal_exorcist")

        if adt is None or adt.action is None:
            continue

        pose_frames: set[float] = set()
        has_object_loc_rot_keys = False
        has_constant = False
        has_bezier = False
        posed_bones_with_keys: set[str] = set()

        for fcu in _iter_fcurves(adt):
            kps = fcu.keyframe_points
            if not kps:
                continue
            dp = fcu.data_path
            if dp.startswith('pose.bones["'):
                bone_name = dp.split('"', 2)[1]
                posed_bones_with_keys.add(bone_name)
                for kp in kps:
                    pose_frames.add(kp.co.x)
                    if kp.interpolation == "CONSTANT":
                        has_constant = True
                    elif kp.interpolation == "BEZIER":
                        has_bezier = True
            elif dp in {"location", "rotation_euler", "rotation_quaternion"}:
                has_object_loc_rot_keys = True

        if pose_frames:
            if in_pose_mode and obj == active_obj:
                unlock("its_alive")
            if auto_key and (max(pose_frames) - min(pose_frames)) >= (fps * 3):
                unlock("look_ma_no_hands")
            if has_ik and len(posed_bones_with_keys) >= 2:
                unlock("two_worlds")
            if has_constant:
                _saw_constant_interpolation = True
            if _saw_constant_interpolation and has_bezier:
                unlock("stepped_to_spline")

        if has_object_loc_rot_keys:
            unlock("where_did_my_rig_go")


def _poll_timer() -> float | None:
    if not _timer_registered:
        return None
    try:
        _check_operators()
        _check_scene_state()
    except Exception:
        pass
    return _POLL_INTERVAL_SEC


def register() -> None:
    global _timer_registered, _last_operator_count
    _last_operator_count = 0
    if not _timer_registered:
        _timer_registered = True
        bpy.app.timers.register(_poll_timer, first_interval=2.0, persistent=True)


def unregister() -> None:
    global _timer_registered
    _timer_registered = False
