"""Note door costs and level unlock Jiggy thresholds, shared by logic, the item pool and slot data."""

# The base game's note doors, in door order (50 Note Door .. 882 Note Door).
VANILLA_NOTE_DOOR_COSTS = [50, 180, 260, 350, 450, 640, 765, 810, 828, 846, 864, 882]

# Jiggies needed for each world after Mumbo's Mountain, then the final battle: the running
# total of the base game's puzzle costs (TTC 2, CC 5, BGS 7, FP 8, GV 9, MMM 10, RBB 12,
# CCW 15, Door of Grunty 25), not counting Mumbo's Mountain's 1.
VANILLA_LEVEL_UNLOCK_THRESHOLDS = [3, 8, 15, 23, 32, 42, 54, 69, 94]


def scaled(values, percent):
    return [max(1, (v * percent + 50) // 100) for v in values]


def note_door_costs(options):
    return scaled(VANILLA_NOTE_DOOR_COSTS, options.note_door_cost_percent.value)


def level_unlock_thresholds(options):
    return scaled(VANILLA_LEVEL_UNLOCK_THRESHOLDS, options.level_unlock_cost_percent.value)
