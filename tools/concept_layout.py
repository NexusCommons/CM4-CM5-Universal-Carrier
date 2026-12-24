# SPDX-License-Identifier: GPL-3.0-only
"""Shared floorplan coordinates (mm) for the Rev A carrier concept model and its textures.

X is board right, Z is board front (positive Z = front edge, negative Z = I/O edge),
Y is up with the carrier PCB top at Y = 1.6 mm.  These are planning positions for a
mechanical concept, not a routed PCB layout.
"""
from __future__ import annotations

CARRIER_W, CARRIER_D, PCB_T = 110.0, 90.0, 1.6
TOP = PCB_T
BOARD_R = 3.0

MOD_X, MOD_Z = -16.0, 5.0
MOD_W, MOD_D, MOD_TH = 55.0, 40.0, 1.2
MOD_BOT = TOP + 4.0          # 5.6: module PCB underside
MOD_TOP = MOD_BOT + MOD_TH   # 6.8: module PCB top
MOD_R = 2.0

J3_X, J3_Z = 8.4, MOD_Z
J3_W, J3_D = 3.8, 24.0

MOUNT_HOLES = [(-51.0, -42.0), (51.0, -42.0), (-51.0, 42.0), (51.0, 42.0)]
MOUNT_R_OUT, MOUNT_R_IN = 2.9, 1.65

MOD_HOLES = [
    (MOD_X - MOD_W / 2 + 3.5, MOD_Z - MOD_D / 2 + 3.5),
    (MOD_X + MOD_W / 2 - 3.5, MOD_Z - MOD_D / 2 + 3.5),
    (MOD_X - MOD_W / 2 + 3.5, MOD_Z + MOD_D / 2 - 3.5),
    (MOD_X + MOD_W / 2 - 3.5, MOD_Z + MOD_D / 2 - 3.5),
]
MOD_HOLE_R_OUT, MOD_HOLE_R_IN = 2.6, 1.55

# Back / I/O edge (z = -45)
HDMI_X, HDMI_Z = -39.5, -40.0
ETH_X, ETH_Z = -21.2, -40.0
USB2_X, USB2_Z = -4.5, -40.2
USB3_X, USB3_Z = 9.4, -40.2
BARREL_X, BARREL_Z = 21.0, -40.0
IO_BACK_Z = -45.2

# Left edge microSD
SD_X, SD_Z = -49.3, 5.0
SD_W, SD_D = 11.4, 13.4

# M.2 M-key socket + 2280 card
M2_X, M2_Z = 36.7, 1.4
M2_CARD_W, M2_CARD_L = 22.0, 80.0
M2_CARD_BOT = TOP + 2.2
M2_CARD_TOP = M2_CARD_BOT + 0.9
M2_SOCKET_Z = -40.0
M2_SCREW_Z = 39.0

# Front controls
COIN_X, COIN_Z = -11.0, 35.2
COIN_R = 8.8
VSEL_X, VSEL_Z = 4.8, 35.0
BOOT_X, BOOT_Z = 5.0, 41.8
JUMPER_X = 18.0
JUMPERS = [
    ("JP1", 27.3, 2, "RADXA_5V_HDMI"),
    ("JP2", 30.5, 3, "SD_DET_VBAT"),
    ("JP3", 33.7, 3, "VREF_SEL"),
    ("JP4", 36.9, 2, "EEPROM_WP"),
]
DEBUG_X, DEBUG_Z = 18.0, 42.0

# Power strip between the module site and the M.2 card
PWR_X = 18.9
BUCK_Z = [-24.5, -11.5, 1.5]
BUCK_IND_X, BUCK_CTRL_X = 16.9, 22.3
BULK_CAPS = [(-35.5, 31.5), (-35.5, 40.5), (18.4, 11.5), (18.4, 20.2)]
BULK_R = 3.7

# Main module sockets (carrier side)
SOCKET_Z = [MOD_Z - 15.0, MOD_Z + 15.0]
SOCKET_W, SOCKET_D = 24.0, 3.8

# Optional antenna keepout candidate at the module left short end
ANT_X = MOD_X - MOD_W / 2 + 6.0
ANT_Z = MOD_Z
ANT_W, ANT_D = 12.0, MOD_D

# Keepout annotation height: just above the socket bodies, below the module PCB
KEEPOUT_Y = TOP + 2.75


def jumper_pin_xs(count: int, x: float = JUMPER_X):
    pitch = 2.54
    start = x - pitch * (count - 1) / 2.0
    return [start + i * pitch for i in range(count)]


def debug_pin_xs():
    return jumper_pin_xs(4, DEBUG_X)


# Module overlay component floorplans (module-local board coordinates, mm).
# Each tuple is (x, z, size_x, size_z) unless noted.
MODULE_LAYOUTS = {
    "wireless": {
        "shields": [(-20.0, 5.0, 19.0, 16.0), (-4.0, 6.5, 8.5, 7.0)],
        "chips": [(-12.0, 18.0, 5.5, 6.5), (-4.5, 18.0, 5.0, 6.0), (3.0, 14.0, 4.5, 4.5)],
        "crystal": (-25.0, -7.5, 3.2, 2.4),
        "ufls": [(-36.5, 2.0), (-36.5, 9.0)],
        "passives": [
            (-28.0, -8.0), (-22.0, -8.0), (-20.0, -8.0), (-18.0, -8.0),
            (-16.0, -8.0), (-14.0, -8.0), (-12.0, -8.0),
            (-29.0, 15.0), (-27.0, 15.0), (-25.0, 15.0),
            (-8.0, 15.0), (-6.0, 15.0), (-4.0, 15.0), (-2.0, 15.0),
            (0.0, 11.5), (2.0, 11.5), (4.0, 11.5),
            (-30.4, 1.0), (-30.4, 4.0), (-30.4, 7.0),
            (-9.4, 1.0), (-9.4, 4.0), (-9.4, 7.0),
            (5.0, 3.0), (5.0, 5.5),
        ],
        "leds": [(5.2, 8.2), (5.2, 10.2)],
    },
    "libre": {
        "shields": [],
        "chips": [(-24.0, 5.0, 11.0, 11.0), (-36.0, 5.0, 8.0, 9.0), (-12.5, 5.0, 8.0, 9.0),
                  (-24.0, 18.0, 6.0, 7.0), (-4.0, 17.0, 4.5, 4.5)],
        "crystal": (-24.0, -7.5, 3.2, 2.4),
        "ufls": [],
        "passives": [
            (-35.0, -8.0), (-33.0, -8.0), (-31.0, -8.0), (-29.0, -8.0), (-27.0, -8.0),
            (-21.0, -8.0), (-19.0, -8.0), (-17.0, -8.0),
            (-15.0, -8.0), (-13.0, -8.0),
            (-33.0, 15.0), (-31.0, 15.0), (-29.0, 15.0), (-27.0, 15.0), (-25.0, 15.0),
            (-17.0, 15.0), (-15.0, 15.0), (-13.0, 15.0), (-11.0, 15.0), (-9.0, 15.0),
            (-7.0, 15.0), (-5.0, 15.0), (-3.0, 15.0), (-1.0, 15.0),
            (-17.0, 1.0), (-17.0, 4.0), (-17.0, 7.0),
            (3.0, 4.0), (3.0, 6.5), (3.0, 9.0),
        ],
        "leds": [(5.2, 8.2), (5.2, 10.2)],
    },
}
