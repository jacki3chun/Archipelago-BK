from dataclasses import dataclass

from typing import Dict

from Options import Choice, Option, DefaultOnToggle, Toggle, Range, OptionList, StartInventoryPool, DeathLink, PerGameCommonOptions


class LogicDifficulty(Choice):
    """Set the logic difficulty used when generating."""
    display_name = "Logic Difficulty"
    # ~ option_easy = 0
    option_normal = 1
    #option_obscure_glitchless = 2
    #option_glitched = 3
    option_no_logic = 4
    # ~ alias_baby = option_easy
    default = 1


class Notesanity(Toggle):
    """Set whether notes will be shuffled."""
    display_name = "Notesanity"

class Talonlobby(Toggle):
    """Set whether the player is able to climb the 50 note door slope without talon trot."""
    display_name = "Talonlobby"

# class Eggsanity(Toggle):
#     """Set whether blue eggs will be shuffled."""
#     display_name = "Eggsanity"

# class Feathersanity(Toggle):
#     """Set whether red feathers will be shuffled."""
#     display_name = "Feathersanity"

class ExtraLocations(Toggle):
    """Set whether extra locations will be shuffled.
    
    Prevents generation failures."""
    display_name = "Extra Locations"

class LevelUnlockMode(Choice):
    """How worlds beyond Mumbo's Mountain are unlocked.
    
    Thresholds: Collecting jiggies unlocks worlds automatically at set thresholds.
    Items: World unlock items are shuffled into the multiworld item pool."""
    display_name = "Level Unlock Mode"
    option_thresholds = 0
    option_items = 1
    default = 0

class Jinjosanity(DefaultOnToggle):
    """Set whether Jinjos are items.

    Rescuing a Jinjo is always a check. With this on, the Jinjos themselves are shuffled into the
    item pool, and a world's Jinjo Jiggy is awarded once all five of its Jinjos are received."""
    display_name = "Jinjosanity"

class NoteDoorCostPercent(Range):
    """Note door costs, as a percentage of the base game's (50, 180, 260 ... 882)."""
    display_name = "Note Door Cost Percent"
    range_start = 10
    range_end = 100
    default = 100

class LevelUnlockCostPercent(Range):
    """Jiggies needed to unlock each world in threshold mode, as a percentage of the base game's
    puzzle costs (3, 8, 15, 23, 32, 42, 54, 69, then 94 for the final battle)."""
    display_name = "Level Unlock Cost Percent"
    range_start = 10
    range_end = 100
    default = 100

class FurnaceFunSanity(Toggle):
    """Set whether Furnace Fun board tiles are individual locations.
    
    Each question tile on the Furnace Fun game board becomes a check
    when answered correctly. Adds 77 locations."""
    display_name = "Furnace Fun Sanity"

class RandomizeMoves(DefaultOnToggle):
    """Set whether Bottles' moves are shuffled into the item pool.

    When off, each molehill teaches its own move, as in the base game."""
    display_name = "Randomize Moves"

class StartingMoves(Choice):
    """Moves given at the start when moves are randomized.

    None: start with no moves.
    Spiral Mountain: start with the 9 moves Bottles teaches in Spiral Mountain (Jump, Feathery Flap,
    Flap Flip, Swim, Climb, Beak Barge, Claw Swipe, Roll, Rat-a-Tat Rap).
    All: start with every move."""
    display_name = "Starting Moves"
    option_none = 0
    option_spiral_mountain = 1
    option_all = 2
    default = 0

class GoalDefeatGruntilda(DefaultOnToggle):
    """Require defeating Gruntilda to complete the goal.

    Every goal requirement that is enabled must be met. If none are, defeating Gruntilda is the goal."""
    display_name = "Goal: Defeat Gruntilda"

class GoalJiggies(Range):
    """Number of Jiggies that must be received to complete the goal (0 = not required)."""
    display_name = "Goal: Jiggies"
    range_start = 0
    range_end = 100
    default = 0

class GoalNotes(Range):
    """Number of Notes that must be received to complete the goal (0 = not required).

    At most 882 of the 900, the last note door's base cost: a goal needing nearly every Note leaves
    the generator no room to place them."""
    display_name = "Goal: Notes"
    range_start = 0
    range_end = 882
    default = 0

class GoalJinjos(Range):
    """Number of Jinjos that must be rescued to complete the goal (0 = not required)."""
    display_name = "Goal: Jinjos"
    range_start = 0
    range_end = 45
    default = 0

@dataclass
class BKOptions(PerGameCommonOptions):
    start_inventory_from_pool: StartInventoryPool
    logic_difficulty: LogicDifficulty
    notesanity: Notesanity
    talon_lobby: Talonlobby
    # eggsanity: Eggsanity
    # feathersanity: Feathersanity
    extra_locations: ExtraLocations
    level_unlock_mode: LevelUnlockMode
    furnace_fun_sanity: FurnaceFunSanity
    randomize_moves: RandomizeMoves
    jinjosanity: Jinjosanity
    note_door_cost_percent: NoteDoorCostPercent
    level_unlock_cost_percent: LevelUnlockCostPercent
    starting_moves: StartingMoves
    goal_defeat_gruntilda: GoalDefeatGruntilda
    goal_jiggies: GoalJiggies
    goal_notes: GoalNotes
    goal_jinjos: GoalJinjos
    death_link: DeathLink