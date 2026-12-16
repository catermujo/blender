"""Steam-style animation & posing achievements built into Blender."""

from . import toast, tracker, ui


def register() -> None:
    toast.register()
    ui.register()
    tracker.register()


def unregister() -> None:
    tracker.unregister()
    ui.unregister()
    toast.unregister()
