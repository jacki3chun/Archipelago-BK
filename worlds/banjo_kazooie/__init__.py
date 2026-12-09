from typing import List
from typing import Dict

from BaseClasses import Region, Tutorial, CollectionState
from worlds.AutoWorld import WebWorld, World
from .Items import BKItem, item_data_table, item_table, code_to_item_table
from .Locations import BKLocation, BKLocationData, num_total_extra_locs, location_data_table, extra_location_table, extra_location_table_old_names, location_table, code_to_location_table, locked_locations
from .LairCosts import note_door_costs, level_unlock_thresholds
from .Options import BKOptions
from .Regions import region_data_table, get_exit
from .NormalRules import *
from .Constants import *

class BKWebWorld(WebWorld):
    
    setup_en = Tutorial(
        "Multiworld Setup Guide",
        "A guide to setting up the Banjo-Kazooie randomizer connected to an Archipelago multiworld",
        "English",
        "setup_en.md",
        "setup/en",
        ["PixelShake92", "JadeCurtiss90", "Spicy Wolf", "LittleCube", "ThatHypedPerson", "Muervo_"]
    )
    
    tutorials = [setup_en]


class BKWorld(World):
    """
    Banjo-Kazooie is a 3D platforming game. You control Banjo the bear and Kazooie the bird on their quest to save
    Banjo's sister Tooty from the evil witch Gruntilda. Climb Grunty's Lair, explore 9 unique worlds, and defeat
    the evil witch!
    """

    game = "Banjo-Kazooie"
    data_version = 1
    web = BKWebWorld()
    options_dataclass = BKOptions
    options = BKOptions
    location_name_to_id = location_table
    item_name_to_id = item_table

    def generate_early(self):
        # With every goal requirement turned off, defeating Gruntilda is the goal.
        o = self.options
        if not (o.goal_defeat_gruntilda.value or o.goal_jiggies.value or o.goal_notes.value or o.goal_jinjos.value):
            o.goal_defeat_gruntilda.value = 1

        # Unshuffled moves stay at their molehills, so there is nothing to place early.
        if self.options.randomize_moves.value and self.options.starting_moves.value != 2:
            early_items = [ITEM_TALON_TROT]

            for item in early_items:
                self.multiworld.local_early_items[self.player][item] = 1
    
    def create_item(self, name: str) -> BKItem:
        return BKItem(name, item_data_table[name].type, item_data_table[name].code, self.player)

    def place(self, location, item):
        player = self.player
        mw = self.multiworld

        mw.get_location(location, player).place_locked_item(self.create_item(item))

    LEVEL_NAMES = {"MM": "Mumbo's Mountain", "TTC": "Treasure Trove Cove", "CC": "Clanker's Cavern",
                   "BGS": "Bubblegloop Swamp", "FP": "Freezeezy Peak", "GV": "Gobi's Valley",
                   "MMM": "Mad Monster Mansion", "RBB": "Rusty Bucket Bay", "CCW": "Click Clock Wood"}

    SPIRAL_MOUNTAIN_MOVES = [ITEM_JUMP, ITEM_FEATHERY_FLAP, ITEM_FLAP_FLIP, ITEM_SWIM, ITEM_CLIMB,
                             ITEM_BEAK_BARGE, ITEM_CLAW_SWIPE, ITEM_ROLL, ITEM_RAT_A_TAT_RAP]

    def starting_moves(self) -> List[str]:
        if not self.options.randomize_moves.value:
            return []
        if self.options.starting_moves.value == 1:
            return self.SPIRAL_MOUNTAIN_MOVES
        if self.options.starting_moves.value == 2:
            return [name for name, data in item_data_table.items()
                    if data.code is not None and (data.code & 0xFF000000) == 0x04000000 and data.can_create(self.options)]
        return []

    def progression_notes(self) -> int:
        # With notesanity, enough Notes must be progression for the costliest door and the goal;
        # the rest of the 900 stay filler.
        if not self.options.notesanity.value:
            return 900
        return min(900, max(750, max(note_door_costs(self.options)), self.options.goal_notes.value))

    def item_count(self, name: str, default: int) -> int:
        if name == ITEM_NOTE:
            return self.progression_notes()
        if name == ITEM_NOTE_FILLER:
            return 900 - self.progression_notes()
        return default

    def is_unshuffled_move(self, code: int) -> bool:
        # Move items are 0x04000000 | ability, the same ID as the molehill that teaches the move.
        return not self.options.randomize_moves.value and (code & 0xFF000000) == 0x04000000

    def create_items(self) -> None:
        mw = self.multiworld
        player = self.player

        # Starting moves are given up front instead of being placed; filler takes their place.
        starting = self.starting_moves()
        for name in starting:
            mw.push_precollected(self.create_item(name))

        item_pool: List[BKItem] = []
        item_pool_count: Dict[str, int] = {}
        for name, item in item_data_table.items():
            item_pool_count[name] = 0
            if name in starting:
                continue
            if item.code and item.can_create(self.options) and not self.is_unshuffled_move(item.code):
                while item_pool_count[name] < self.item_count(name, item.num_exist):
                    item_pool.append(self.create_item(name))
                    item_pool_count[name] += 1

        mw.itempool += item_pool

        total_unfilled = sum(
            1 for loc in mw.get_locations(player)
            if not loc.item
        )
        total_items = sum(1 for item in mw.itempool if item.player == player)
        
        filler_needed = total_unfilled - total_items
        if filler_needed > 0:
            self.create_and_add_filler_items(filler_needed)

    def create_regions(self) -> None:
        player = self.player
        mw = self.multiworld

        for region_name in region_data_table.keys():
            region = Region(region_name, player, mw)
            mw.regions.append(region)

        for region_name, region_data in region_data_table.items():
            region = mw.get_region(region_name, player)
            region.add_locations({
                location_name: location_data.address for location_name, location_data in location_data_table.items()
                if location_data.region == region_name and location_data.can_create(self.options)
            }, BKLocation)
            region.add_exits(region_data.connecting_regions)

        for location_name, location_data in locked_locations.items():
            if not location_data.can_create(self.options):
                continue

            self.place(location_name, location_data_table[location_name].locked_item)

        if not self.options.randomize_moves.value:
            for location_name, location_data in location_data_table.items():
                if location_data.address is not None and self.is_unshuffled_move(location_data.address) \
                        and location_data.can_create(self.options):
                    self.place(location_name, code_to_item_table[location_data.address])

        if not self.options.notesanity.value:
            for location_name, location_data in location_data_table.items():
                if location_data.address is not None and (location_data.address & 0xFF000000) == 0x01000000:
                    self.place(location_name, ITEM_NOTE)

    def pre_fill(self) -> None:
        from BaseClasses import CollectionState

        player = self.player
        mw = self.multiworld

        # In threshold mode, lock the 9 unlock items to the 9 threshold locations
        # so every jiggy threshold guarantees a world unlock
        if self.options.level_unlock_mode.value == 0:
            world_items = [
                ITEM_OPEN_TTC, ITEM_OPEN_CC, ITEM_OPEN_BGS,
                ITEM_OPEN_FP, ITEM_OPEN_GV, ITEM_OPEN_MMM,
                ITEM_OPEN_RBB, ITEM_OPEN_CCW,
            ]
            world_locations = [
                LOC_LEVEL_UNLOCK_1, LOC_LEVEL_UNLOCK_2, LOC_LEVEL_UNLOCK_3,
                LOC_LEVEL_UNLOCK_4, LOC_LEVEL_UNLOCK_5, LOC_LEVEL_UNLOCK_6,
                LOC_LEVEL_UNLOCK_7, LOC_LEVEL_UNLOCK_8,
            ]
            self.random.shuffle(world_items)
            for loc_name, item_name in zip(world_locations, world_items):
                loc = mw.get_location(loc_name, player)
                item = next((i for i in mw.itempool if i.player == player and i.name == item_name), None)
                if item:
                    loc.place_locked_item(item)
                    mw.itempool.remove(item)

            # Final boss always last threshold
            loc = mw.get_location(LOC_LEVEL_UNLOCK_9, player)
            item = next((i for i in mw.itempool if i.player == player and i.name == ITEM_OPEN_FIGHT), None)
            if item:
                loc.place_locked_item(item)
                mw.itempool.remove(item)

        # Place a jiggy in sphere 0 to kickstart progression
        state = CollectionState(mw)
        sphere0_locations = [
            loc for region in mw.regions if region.player == player
            for loc in region.locations if not loc.item and loc.can_reach(state)
        ]

        if sphere0_locations:
            jiggy = next((i for i in mw.itempool if i.player == player and i.name == ITEM_JIGGY), None)
            if jiggy:
                loc = self.random.choice(sphere0_locations)
                loc.place_locked_item(jiggy)
                mw.itempool.remove(jiggy)

        # ============================================================
        # Notes go through the main fill so they can appear in other
        # players' worlds. Their progression_skip_balancing classification
        # ensures AP places them in reachable locations without trying
        # to balance them across spheres (which would deadlock with 750).
        # ============================================================

    def create_and_add_filler_items(self, count: int = 1):
        for i in range(count):
            self.multiworld.itempool.append(self.create_item(self.get_filler_item_name()))

    def get_filler_item_name(self) -> str:
        filler_items = [ITEM_EGG_REFILL, ITEM_REDFEATHER_REFILL, ITEM_GOLDFEATHER_REFILL]
        return self.random.choice(filler_items)

    def set_rules(self) -> None:
        player = self.player
        mw = self.multiworld
        options = self.options

        mw.completion_condition[player] = self.goal_rule()

        if (self.options.logic_difficulty.value == 4):
            return

        if (self.options.logic_difficulty.value == 1):
            region_rules = get_region_rules(player, options)
            location_rules = get_location_rules(player, options)

        for entrance_name, rule in region_rules.items():
            entrance = mw.get_entrance(entrance_name, player)
            entrance.access_rule = rule

        # Jinjosanity: a world's Jinjo Jiggy needs its five Jinjo items.
        if options.jinjosanity.value:
            for level in ("MM", "TTC", "CC", "BGS", "FP", "GV", "MMM", "RBB", "CCW"):
                jinjos = [item_name for item_name in item_data_table
                          if item_name.startswith(f"{self.LEVEL_NAMES[level]} ") and item_name.endswith(" Jinjo")]
                location_rules = dict(location_rules)
                location_rules[f"{level} Jinjo Jiggy"] = (lambda names: lambda state: state.has_all(names, player))(jinjos)

        for location in mw.get_locations(player):
            name = location.name
            if name in location_rules and location_data_table[name].can_create(self.options):
                location.access_rule = location_rules[name]
            elif name in extra_location_table and location_data_table[name].can_create(self.options):
                old_name = extra_location_table_old_names[name]
                if old_name in location_rules:
                    location.access_rule = location_rules[old_name]

    def goal_rule(self):
        player = self.player
        options = self.options
        need_grunty = bool(options.goal_defeat_gruntilda.value)
        # Logic counts progression copies only: 2 Jiggies and, with notesanity, 150 Notes are filler.
        need_jiggies = min(options.goal_jiggies.value, item_data_table[ITEM_JIGGY].num_exist)
        need_notes = min(options.goal_notes.value, self.progression_notes())
        need_jinjos = options.goal_jinjos.value
        jinjo_locations = [name for name, data in location_data_table.items()
                           if data.address is not None and (data.address & 0xFF000000) == 0x06000000]

        def rule(state: CollectionState) -> bool:
            if need_grunty and not state.has("Victory", player):
                return False
            if need_jiggies and not state.has(ITEM_JIGGY, player, need_jiggies):
                return False
            if need_notes and not state.has(ITEM_NOTE, player, need_notes):
                return False
            if need_jinjos:
                reached = 0
                for name in jinjo_locations:
                    if state.can_reach_location(name, player):
                        reached += 1
                if reached < need_jinjos:
                    return False
            return True

        return rule

    def fill_slot_data(self):
        return {
            "talon_lobby": self.options.talon_lobby.value,
            "extra_locations": self.options.extra_locations.value,
            "level_unlock_mode": self.options.level_unlock_mode.value,
            "furnace_fun_sanity": self.options.furnace_fun_sanity.value,
            "randomize_moves": self.options.randomize_moves.value,
            "goal_defeat_gruntilda": self.options.goal_defeat_gruntilda.value,
            "goal_jiggies": self.options.goal_jiggies.value,
            "goal_notes": self.options.goal_notes.value,
            "goal_jinjos": self.options.goal_jinjos.value,
            "death_link": self.options.death_link.value,
            "jinjosanity": self.options.jinjosanity.value,
            "note_door_costs": ",".join(str(c) for c in note_door_costs(self.options)),
            "level_unlock_thresholds": ",".join(str(c) for c in level_unlock_thresholds(self.options)),
        }