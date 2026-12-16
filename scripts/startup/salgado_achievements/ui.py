"""3D Viewport Achievements panel, custom badge icons, and operators."""

from __future__ import annotations

import os
import bpy
import bpy.utils.previews

from . import storage, toast, tracker
from .achievements import ACHIEVEMENTS, ACHIEVEMENTS_BY_ID, TIER_ORDER, TIERS

_ICONS_DIR = os.path.join(os.path.dirname(__file__), "icons")
_preview_collections: dict[str, bpy.utils.previews.ImagePreviewCollection] = {}


def _load_icons() -> None:
    pcoll = bpy.utils.previews.new()
    icon_names = (
        "badge_common",
        "badge_uncommon",
        "badge_rare",
        "badge_very_rare",
        "badge_ultra_rare",
        "badge_hidden",
        "badge_locked",
    )
    for name in icon_names:
        path = os.path.join(_ICONS_DIR, f"{name}.png")
        if os.path.exists(path):
            pcoll.load(name, path, "IMAGE")
    _preview_collections["badges"] = pcoll


def _unload_icons() -> None:
    for pcoll in _preview_collections.values():
        bpy.utils.previews.remove(pcoll)
    _preview_collections.clear()


def _icon_id(name: str) -> int:
    pcoll = _preview_collections.get("badges")
    if pcoll is None or name not in pcoll:
        return 0
    return pcoll[name].icon_id


class SALGADO_OT_claim_achievement(bpy.types.Operator):
    bl_idname = "salgado.claim_achievement"
    bl_label = "Unlock Achievement"
    bl_description = "Mark this achievement as completed and trigger the Steam-style unlock toast"

    achievement_id: bpy.props.StringProperty()

    def execute(self, context):
        ach = ACHIEVEMENTS_BY_ID.get(self.achievement_id)
        if ach is None:
            return {"CANCELLED"}
        if not tracker.unlock(ach.id):
            toast.enqueue_toast(ach.id)
        return {"FINISHED"}


class SALGADO_OT_replay_toast(bpy.types.Operator):
    bl_idname = "salgado.replay_toast"
    bl_label = "Replay Toast"
    bl_description = "Preview this achievement's unlock notification in the 3D Viewport"

    achievement_id: bpy.props.StringProperty()

    def execute(self, context):
        if self.achievement_id in ACHIEVEMENTS_BY_ID:
            toast.enqueue_toast(self.achievement_id)
        return {"FINISHED"}


class SALGADO_OT_test_toast(bpy.types.Operator):
    bl_idname = "salgado.test_toast"
    bl_label = "Preview Toast"
    bl_description = "Show a sample Steam-style achievement popup in the 3D Viewport"

    def execute(self, context):
        toast.enqueue_toast("its_alive")
        return {"FINISHED"}


class SALGADO_OT_reset_achievements(bpy.types.Operator):
    bl_idname = "salgado.reset_achievements"
    bl_label = "Reset All Achievements"
    bl_description = "Clear all unlocked achievement progress"

    def invoke(self, context, event):
        return context.window_manager.invoke_confirm(self, event)

    def execute(self, context):
        storage.reset_all()
        self.report({"INFO"}, "Salgado Achievements reset.")
        return {"FINISHED"}


class SALGADO_PT_achievements(bpy.types.Panel):
    bl_label = "Achievements"
    bl_idname = "SALGADO_PT_achievements"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Achievements"

    def draw(self, context):
        layout = self.layout
        wm = context.window_manager
        unlocked = storage.load_unlocked()
        total = len(ACHIEVEMENTS)
        done = sum(1 for a in ACHIEVEMENTS if a.id in unlocked)
        pct = int(round((done / total) * 100)) if total else 0

        # Progress header
        box = layout.box()
        row = box.row(align=True)
        row.label(text=f"Unlocked: {done} / {total} ({pct}%)", icon="SOLO_ON")
        box.progress(factor=(done / total) if total else 0.0, type="BAR")

        # Tier filter
        layout.prop(wm, "salgado_achievement_filter", text="")

        selected_filter = wm.salgado_achievement_filter
        tiers_to_show = TIER_ORDER if selected_filter == "ALL" else (selected_filter,)

        for tier_id in tiers_to_show:
            tier = TIERS[tier_id]
            tier_items = [a for a in ACHIEVEMENTS if a.tier == tier_id]
            if not tier_items:
                continue
            tier_done = sum(1 for a in tier_items if a.id in unlocked)

            header = layout.row()
            header.label(text=f"{tier.label} ({tier_done}/{len(tier_items)})")

            for ach in tier_items:
                is_done = ach.id in unlocked
                card = layout.box()
                row = card.row(align=True)

                badge_key = ach.icon_key if is_done else "badge_locked"
                badge_id = _icon_id(badge_key)

                col_icon = row.column()
                col_icon.scale_x = 1.15
                col_icon.scale_y = 1.15
                if badge_id:
                    col_icon.template_icon(icon_value=badge_id, scale=2.2)
                else:
                    col_icon.label(text="", icon="CHECKMARK" if is_done else "LOCKED")

                col_text = row.column(align=True)
                if ach.is_hidden and not is_done:
                    col_text.label(text="Hidden Achievement")
                    sub = col_text.row()
                    sub.enabled = False
                    sub.label(text="Keep animating to discover this one...")
                else:
                    title_row = col_text.row(align=True)
                    title_row.label(text=ach.title, icon="CHECKMARK" if is_done else "NONE")
                    sub = col_text.row()
                    sub.enabled = is_done
                    sub.label(text=ach.description)

                action_row = card.row(align=True)
                if is_done:
                    action_row.label(text=f"Unlocked {unlocked[ach.id]}")
                    op = action_row.operator("salgado.replay_toast", text="Replay", icon="PLAY")
                    op.achievement_id = ach.id
                else:
                    tag = "Auto" if ach.auto else "Manual"
                    action_row.label(text=f"Mode: {tag}")
                    op = action_row.operator("salgado.claim_achievement", text="Claim", icon="CHECKMARK")
                    op.achievement_id = ach.id

        # Utilities footer
        tools = layout.box()
        row = tools.row(align=True)
        row.operator("salgado.test_toast", icon="INFO")
        row.operator("salgado.reset_achievements", text="Reset", icon="TRASH")


_CLASSES = (
    SALGADO_OT_claim_achievement,
    SALGADO_OT_replay_toast,
    SALGADO_OT_test_toast,
    SALGADO_OT_reset_achievements,
    SALGADO_PT_achievements,
)


def register() -> None:
    _load_icons()
    for cls in _CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.WindowManager.salgado_achievement_filter = bpy.props.EnumProperty(
        name="Tier",
        items=[("ALL", "All Tiers", "Show every achievement")]
        + [(t, TIERS[t].label, f"Show {TIERS[t].label} achievements") for t in TIER_ORDER],
        default="ALL",
    )


def unregister() -> None:
    if hasattr(bpy.types.WindowManager, "salgado_achievement_filter"):
        del bpy.types.WindowManager.salgado_achievement_filter
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
    _unload_icons()
