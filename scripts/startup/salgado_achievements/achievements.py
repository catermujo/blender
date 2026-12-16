"""Achievement catalog for Salgado's Blender animation & posing progression."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TierInfo:
    id: str
    label: str
    icon: str
    accent_rgba: tuple[float, float, float, float]


TIERS: dict[str, TierInfo] = {
    "common": TierInfo(
        id="common",
        label="First Steps",
        icon="badge_common",
        accent_rgba=(0.40, 0.75, 0.96, 1.0),
    ),
    "uncommon": TierInfo(
        id="uncommon",
        label="Posing & Rig Mastery",
        icon="badge_uncommon",
        accent_rgba=(0.24, 0.84, 0.56, 1.0),
    ),
    "rare": TierInfo(
        id="rare",
        label="Principles & Timing",
        icon="badge_rare",
        accent_rgba=(0.32, 0.58, 1.00, 1.0),
    ),
    "very_rare": TierInfo(
        id="very_rare",
        label="Graph Editor & Polish",
        icon="badge_very_rare",
        accent_rgba=(0.74, 0.45, 0.98, 1.0),
    ),
    "ultra_rare": TierInfo(
        id="ultra_rare",
        label="Endgame",
        icon="badge_ultra_rare",
        accent_rgba=(0.98, 0.78, 0.24, 1.0),
    ),
    "hidden": TierInfo(
        id="hidden",
        label="Hidden",
        icon="badge_hidden",
        accent_rgba=(0.94, 0.32, 0.40, 1.0),
    ),
}

TIER_ORDER: tuple[str, ...] = (
    "common",
    "uncommon",
    "rare",
    "very_rare",
    "ultra_rare",
    "hidden",
)


@dataclass(frozen=True)
class Achievement:
    id: str
    title: str
    description: str
    tier: str
    auto: bool = False

    @property
    def is_hidden(self) -> bool:
        return self.tier == "hidden"

    @property
    def icon_key(self) -> str:
        return TIERS[self.tier].icon

    @property
    def accent_rgba(self) -> tuple[float, float, float, float]:
        return TIERS[self.tier].accent_rgba


ACHIEVEMENTS: tuple[Achievement, ...] = (
    # First Steps (Common)
    Achievement(
        id="its_alive",
        title="It's Alive!",
        description="Enter Pose Mode (Ctrl+Tab) and insert your first keyframe (I).",
        tier="common",
        auto=True,
    ),
    Achievement(
        id="look_ma_no_hands",
        title="Look Ma, No Hands!",
        description="Turn on Auto Keying and animate a 3-second clip without manually pressing I.",
        tier="common",
        auto=True,
    ),
    Achievement(
        id="strike_a_pose",
        title="Strike a Pose",
        description="Create a readable silhouette pose where the action is obvious even in pure black-and-white.",
        tier="common",
        auto=False,
    ),
    Achievement(
        id="ctrl_z_copilot",
        title="Ctrl+Z Is My Co-Pilot",
        description="Reset a bone's transforms with Alt+G, Alt+R, or Alt+S instead of undoing 40 times.",
        tier="common",
        auto=True,
    ),
    Achievement(
        id="playblast_veteran",
        title="Playblast Veteran",
        description="Render out a Viewport Render Animation (View -> Viewport Render Animation) and share it.",
        tier="common",
        auto=True,
    ),
    # Posing & Rig Mastery (Uncommon)
    Achievement(
        id="line_of_action",
        title="Line of Action",
        description="Pose a character with a clear, sweeping C- or S-curve through the spine and limbs.",
        tier="uncommon",
        auto=False,
    ),
    Achievement(
        id="weight_watcher",
        title="Weight Watcher",
        description="Shift a character's center of gravity convincingly over the planted foot.",
        tier="uncommon",
        auto=False,
    ),
    Achievement(
        id="two_worlds",
        title="Two Worlds",
        description="Use both FK and IK in the same shot (and know why you picked each).",
        tier="uncommon",
        auto=True,
    ),
    Achievement(
        id="mirror_match",
        title="Mirror Match",
        description="Copy a pose and paste it flipped (Ctrl+Shift+V) to build a symmetrical cycle.",
        tier="uncommon",
        auto=True,
    ),
    Achievement(
        id="asset_hoarder",
        title="Asset Hoarder",
        description="Save 5 reusable poses into the Pose Library.",
        tier="uncommon",
        auto=True,
    ),
    Achievement(
        id="hands_are_hard",
        title="Hands Are Hard",
        description="Pose all 10 fingers intentionally on a shot—no default barbie hands.",
        tier="uncommon",
        auto=False,
    ),
    # Principles & Timing (Rare)
    Achievement(
        id="sacred_donut",
        title="The Sacred Donut... Wrong Tutorial",
        description="Animate a bouncing ball with believable spacing, timing, and squash & stretch.",
        tier="rare",
        auto=False,
    ),
    Achievement(
        id="pendulum_theory",
        title="Pendulum Theory",
        description="Animate overlapping action or follow-through that settles after the main body stops.",
        tier="rare",
        auto=False,
    ),
    Achievement(
        id="wait_for_it",
        title="Wait for It...",
        description="Add an anticipation pose before a jump, throw, or punch so the hit lands.",
        tier="rare",
        auto=False,
    ),
    Achievement(
        id="walking_simulator",
        title="Walking Simulator",
        description="Complete a seamless, looping walk cycle with contact, down, passing, and up poses.",
        tier="rare",
        auto=False,
    ),
    Achievement(
        id="in_betweenie",
        title="In-Betweenie",
        description="Use the Breakdowner (Shift+E) to favor a key pose and sharpen your timing.",
        tier="rare",
        auto=True,
    ),
    Achievement(
        id="stepped_to_spline",
        title="Stepped to Spline",
        description="Block out a shot in Constant (stepped) interpolation before converting to Bezier.",
        tier="rare",
        auto=True,
    ),
    # Graph Editor & Polish (Very Rare)
    Achievement(
        id="tamer_of_curves",
        title="Tamer of Curves",
        description="Open the Graph Editor, fix a floaty motion by editing Bezier handles, and live to tell the tale.",
        tier="very_rare",
        auto=True,
    ),
    Achievement(
        id="gimbal_exorcist",
        title="Gimbal Exorcist",
        description="Spot a rotation flip in the Graph Editor and banish it (Euler filter or rotation order).",
        tier="very_rare",
        auto=True,
    ),
    Achievement(
        id="arc_reactor",
        title="Arc Reactor",
        description="Enable Motion Paths on a hand, foot, or head and clean up the trajectory into smooth arcs.",
        tier="very_rare",
        auto=True,
    ),
    Achievement(
        id="nla_alchemist",
        title="NLA Alchemist",
        description="Blend two separate Actions together cleanly in the Non-Linear Animation editor.",
        tier="very_rare",
        auto=True,
    ),
    Achievement(
        id="smear_campaign",
        title="Smear Campaign",
        description="Pull off a 1- or 2-frame smear pose or extreme stretch during a fast motion.",
        tier="very_rare",
        auto=False,
    ),
    # Endgame (Ultra Rare)
    Achievement(
        id="acting_darling",
        title="Acting, Darling",
        description="Animate a 5+ second character shot with a clear mood change.",
        tier="ultra_rare",
        auto=False,
    ),
    Achievement(
        id="heavy_metal",
        title="Heavy Metal",
        description="Animate a character lifting a genuinely heavy object—strain, weight shift, and recovery.",
        tier="ultra_rare",
        auto=False,
    ),
    Achievement(
        id="directors_cut",
        title="Director's Cut",
        description="Finish and export a 10+ second animated scene with at least two camera cuts.",
        tier="ultra_rare",
        auto=False,
    ),
    # Hidden Achievements
    Achievement(
        id="where_did_my_rig_go",
        title="Where Did My Rig Go?",
        description="Accidentally keyframe the armature in Object Mode instead of Pose Mode, panic, then fix it.",
        tier="hidden",
        auto=True,
    ),
    Achievement(
        id="frame_0_purgatory",
        title="Frame 0 Purgatory",
        description="Spend 20 minutes tweaking a pose before realizing Auto Keying was off.",
        tier="hidden",
        auto=False,
    ),
    Achievement(
        id="at_24_fps",
        title="At 24 FPS, No One Can Hear You Scream",
        description="Spend over an hour polishing a 12-frame gesture.",
        tier="hidden",
        auto=False,
    ),
)

ACHIEVEMENTS_BY_ID: dict[str, Achievement] = {a.id: a for a in ACHIEVEMENTS}
