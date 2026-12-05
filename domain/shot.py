from dataclasses import dataclass
from enum import Enum


class AmmoType(Enum):
    WEAK = "weak"
    NORMAL = "normal"
    CONCRETE_PIERCING = "concrete_piercing"
    INCENDIARY = "incendiary"


@dataclass(frozen=True)
class AmmoSpec:
    ammo_type: AmmoType
    damage: int
    speed: float
    can_break_concrete: bool = False
    is_incendiary: bool = False


AMMO_PRESETS = {
    AmmoType.WEAK: AmmoSpec(
        ammo_type=AmmoType.WEAK,
        damage=1,
        speed=260.0,
    ),
    AmmoType.NORMAL: AmmoSpec(
        ammo_type=AmmoType.NORMAL,
        damage=2,
        speed=320.0,
    ),
    AmmoType.CONCRETE_PIERCING: AmmoSpec(
        ammo_type=AmmoType.CONCRETE_PIERCING,
        damage=2,
        speed=340.0,
        can_break_concrete=True,
    ),
    AmmoType.INCENDIARY: AmmoSpec(
        ammo_type=AmmoType.INCENDIARY,
        damage=2,
        speed=300.0,
        is_incendiary=True,
    ),
}