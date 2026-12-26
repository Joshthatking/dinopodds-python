import os
import pygame

PLAYER_NAME = 'Jet'

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
DARK = "#201624"
LIGHT = "#c0c0b9"
GRAY = '#3a373b'
LIGHT_GRAY = '#4b484d'
MAGMA = "#da563e"
AQUA = '#50b0d8'
EARTH = '#64a990'
SOFT_WHITE = '#f0f0f0'
ROCK = "#57513e"
SPIKE = "#d4ba93"
FLYING = "#b1c5da"
LIGHTNING = "#f3ed7a"
ICE = "#73dfe9"
ANCIENT = "#521F45"

# Screen
WIDTH = 640
HEIGHT = 480
FPS = 60

# World
TILE_SIZE = 32
PLAYER_SPEED = TILE_SIZE

# Font paths
FONT_PATH_B = os.path.join('assets', 'Items', 'PixeloidSans-Bold.ttf')
FONT_PATH   = os.path.join('assets', 'Items', 'PixeloidSans.ttf')
FONT_PATH_R = os.path.join('assets', 'Items', 'PixeloidMono.ttf')

FONT_XS     = 12
FONT_SMALL  = 16
FONT_MEDIUM = 24
FONT_LARGE  = 28

FONT_DEFS = {
    "BAG":      (FONT_PATH_B, FONT_SMALL),
    "BATTLE":   (FONT_PATH_B, FONT_MEDIUM),
    "BATTLE2":  (FONT_PATH_R, FONT_SMALL),
    "XS":       (FONT_PATH_B, FONT_XS),
    "DIALOGUE": (FONT_PATH_B, FONT_LARGE),
    "DIALOGUE_BOX": (FONT_PATH_B, 22),  # overworld dialogue box — a bit smaller than FONT_LARGE
}

# Asset paths
ASSETS_PATH  = "assets/MapAssets"
DINOS_PATH   = "assets/DINOS"
DINOS_FRONT  = "assets/DINOS/FRONT"
DINOS_BACK   = "assets/DINOS/BACK"
# Shiny recolors (tools/make_shinies.py): same layout as DINOS_PATH, e.g.
# assets/DINOS/SHINY/FRONT/Luna.png. A missing file falls back to the normal art.
DINOS_SHINY  = "assets/DINOS/SHINY"
SHINY_ODDS   = 500   # 1 in this many wild / legendary encounters (and eggs) are shiny; 1 = always
ITEMS_PATH   = "assets/Items"

# Map tiles
TILE_PATHS = {
    "G": os.path.join(ASSETS_PATH, "grassa.png"),
    "g": os.path.join(ASSETS_PATH, "grass_spawn.png"),
    "W": os.path.join(ASSETS_PATH, "water1.png"),
    "t": os.path.join(ASSETS_PATH, "tree1.png"),
    "T": os.path.join(ASSETS_PATH, "tree2.png"),
}

# Encounter assets
ENCOUNTER_BG_PATH = os.path.join(ASSETS_PATH, 'Grass_Encounter.png')
CAVE_ENCOUNTER_BG_PATH = os.path.join('assets', 'SCREENS', 'cave_encounter.png')
HORIZON_ENCOUNTER_BG_PATH = os.path.join('assets', 'SCREENS', 'horizon_encounter.png')
LUNAR_ENCOUNTER_BG_PATH = os.path.join('assets', 'SCREENS', 'lunar_encounter.png')   # tools/make_planets.py
SOLAR_ENCOUNTER_BG_PATH = os.path.join('assets', 'SCREENS', 'solar_encounter.png')
WATER_ENCOUNTER_BG_PATH = os.path.join('assets', 'SCREENS', 'water_encounter.png')
LAVA_ENCOUNTER_BG_PATH = os.path.join('assets', 'SCREENS', 'lava_encounter.png')   # tools/make_lava_pools.py
ENCOUNTER_DINOS_PATHS = {
    'Vusion':     os.path.join(DINOS_FRONT, 'Vusion.png'),
    'Vusion2':    os.path.join(DINOS_FRONT, 'Vusion.png'),
    'Anemamace':  os.path.join(DINOS_FRONT, 'Anemamace.png'),
    'Anemamace2': os.path.join(DINOS_FRONT, 'Anemamace2.png'),
    'Corlave':    os.path.join(DINOS_FRONT, 'Corlave.png'),
    'Corlave2':   os.path.join(DINOS_FRONT, 'Corlave2.png'),
    'Creuw':      os.path.join(DINOS_FRONT, 'Creuw.png'),
    'Creuw2':     os.path.join(DINOS_FRONT, 'Creuw.png'),
    'Luna':       os.path.join(DINOS_FRONT, 'Luna.png'),
    'Luna2':      os.path.join(DINOS_FRONT, 'Luna.png'),
    'Prowscar':   os.path.join(DINOS_FRONT, 'Prowscar.PNG'),
    'Prowscar2':  os.path.join(DINOS_FRONT, 'Prowscar.PNG'),
    'Floravel':   os.path.join(DINOS_FRONT, 'Floravel.PNG'),
    'Floravel2':  os.path.join(DINOS_FRONT, 'Floravel.PNG'),
    'Bullicorn':   os.path.join(DINOS_FRONT, 'Bullicorn.png'),
    'Bullicorn2':  os.path.join(DINOS_FRONT, 'Bullicorn.png'),
    'Netaslam':    os.path.join(DINOS_FRONT, 'Netaslam.png'),
    'Netaslam2':   os.path.join(DINOS_FRONT, 'Netaslam.png'),
    'Netyrant':         os.path.join(DINOS_FRONT, 'Netyrant.png'),
    'Netyrant2':        os.path.join(DINOS_FRONT, 'Netyrant.png'),
    'Sortle':           os.path.join(DINOS_FRONT, 'Sortle.png'),
    'Sortle2':          os.path.join(DINOS_FRONT, 'Sortle.png'),
    'Sharktastrophe':   os.path.join(DINOS_FRONT, 'Sharktastrophe.png'),
    'Sharktastrophe2':  os.path.join(DINOS_FRONT, 'Sharktastrophe.png'),
    'Magnecrab':        os.path.join(DINOS_FRONT, 'Magnecrab.png'),
    'Magnecrab2':       os.path.join(DINOS_FRONT, 'Magnecrab.png'),
    'Volkit':           os.path.join(DINOS_FRONT, 'Volkit.png'),
    'Volkit2':          os.path.join(DINOS_FRONT, 'Volkit.png'),
    'Drafy':            os.path.join(DINOS_FRONT, 'Drafy.png'),
    'Drafy2':           os.path.join(DINOS_FRONT, 'Drafy.png'),
    'Drafyton':         os.path.join(DINOS_FRONT, 'Drafyton.png'),
    'Drafyton2':        os.path.join(DINOS_FRONT, 'Drafyton.png'),
    'Auraliz':          os.path.join(DINOS_FRONT, 'Auraliz.png'),
    'Auraliz2':         os.path.join(DINOS_FRONT, 'Auraliz.png'),
    'Voltzbee':         os.path.join(DINOS_FRONT, 'Voltzbee.png'),
    'Voltzbee2':        os.path.join(DINOS_FRONT, 'Voltzbee.png'),
    'Teamtwood':        os.path.join(DINOS_FRONT, 'Teamtwood.png'),
    'Teamtwood2':       os.path.join(DINOS_FRONT, 'Teamtwood.png'),
    'Tygraflare':        os.path.join(DINOS_FRONT, 'Tygraflare.png'),
    'Tygraflare2':       os.path.join(DINOS_FRONT, 'Tygraflare.png'),
    'Bouldava':         os.path.join(DINOS_FRONT, 'Bouldava.png'),
    'Bouldava2':        os.path.join(DINOS_FRONT, 'Bouldava.png'),
    'Volem':        os.path.join(DINOS_FRONT, 'Volem.png'),
    'Volem2':       os.path.join(DINOS_FRONT, 'Volem.png'),
    'Ghoulflame':       os.path.join(DINOS_FRONT, 'Ghoulflame.png'),
    'Ghoulflame2':      os.path.join(DINOS_FRONT, 'Ghoulflame.png'),
    'Ghoulmage':        os.path.join(DINOS_FRONT, 'Ghoulmage.png'),
    'Ghoulmage2':       os.path.join(DINOS_FRONT, 'Ghoulmage.png'),
    'Scarecrux':        os.path.join(DINOS_FRONT, 'scarecrux.png'),
    'Scarecrux2':       os.path.join(DINOS_FRONT, 'scarecrux.png'),
    'Palidian':         os.path.join(DINOS_FRONT, 'Palidian.png'),
    'Palidian2':        os.path.join(DINOS_FRONT, 'Palidian.png'),
    'Rockull':          os.path.join(DINOS_FRONT, 'Rockull.png'),
    'Rockull2':         os.path.join(DINOS_FRONT, 'Rockull.png'),
    'Prickly':          os.path.join(DINOS_FRONT, 'Prickly.png'),
    'Prickly2':         os.path.join(DINOS_FRONT, 'Prickly.png'),
    'Cyflactus':        os.path.join(DINOS_FRONT, 'Cyflactus.png'),
    'Cyflactus2':       os.path.join(DINOS_FRONT, 'Cyflactus.png'),
    'Gourdecrux':       os.path.join(DINOS_FRONT, 'Gourdecrux.png'),
    'Gourdecrux2':      os.path.join(DINOS_FRONT, 'Gourdecrux.png'),
    'Rhysnow':          os.path.join(DINOS_FRONT, 'Rhysnow.png'),
    'Rhysnow2':         os.path.join(DINOS_FRONT, 'Rhysnow.png'),
    'Seasoo':           os.path.join(DINOS_FRONT, 'Seasoo.png'),
    'Seasoo2':          os.path.join(DINOS_FRONT, 'Seasoo.png'),
    'Chomper':          os.path.join(DINOS_FRONT, 'Chomper.png'),
    'Chomper2':         os.path.join(DINOS_FRONT, 'Chomper.png'),
    'Cobaltion':        os.path.join(DINOS_FRONT, 'Cobaltion.png'),
    'Cobaltion2':       os.path.join(DINOS_FRONT, 'Cobaltion.png'),
    'Roxer':            os.path.join(DINOS_FRONT, 'Roxer.png'),
    'Roxer2':           os.path.join(DINOS_FRONT, 'Roxer.png'),
    'Skolt':            os.path.join(DINOS_FRONT, 'Skolt.png'),
    'Skolt2':           os.path.join(DINOS_FRONT, 'Skolt.png'),
    'Frostle':          os.path.join(DINOS_FRONT, 'Frostle.png'),
    'Frostle2':         os.path.join(DINOS_FRONT, 'Frostle.png'),
    'Typhoonray':       os.path.join(DINOS_FRONT, 'Typhoonray.png'),
    'Typhoonray2':      os.path.join(DINOS_FRONT, 'Typhoonray.png'),
    'Rhinecicle':       os.path.join(DINOS_FRONT, 'Rhinecicle.png'),
    'Rhinecicle2':      os.path.join(DINOS_FRONT, 'Rhinecicle.png'),
    'Celestreeyl':      os.path.join(DINOS_FRONT, 'Celestreeyl.png'),
    'Celestreeyl2':     os.path.join(DINOS_FRONT, 'Celestreeyl.png'),
    'Sharka':           os.path.join(DINOS_FRONT, 'Sharka.png'),
    'Sharka2':          os.path.join(DINOS_FRONT, 'Sharka.png'),
    'Deimo':            os.path.join(DINOS_FRONT, 'Deimo.png'),
    'Deimo2':           os.path.join(DINOS_FRONT, 'Deimo.png'),
    'VY':               os.path.join(DINOS_FRONT, 'VY.png'),
    'VY2':              os.path.join(DINOS_FRONT, 'VY.png'),
    'Stormulus':        os.path.join(DINOS_FRONT, 'Stormulus.png'),
    'Stormulus2':       os.path.join(DINOS_FRONT, 'Stormulus.png'),
    'Tempestulos':      os.path.join(DINOS_FRONT, 'Tempestulos.png'),
    'Tempestulos2':     os.path.join(DINOS_FRONT, 'Tempestulos.png'),
    'Lavaleo':          os.path.join(DINOS_FRONT, 'Lavaleo.png'),
    'Lavaleo2':         os.path.join(DINOS_FRONT, 'Lavaleo.png'),
    'Laviathan':        os.path.join(DINOS_FRONT, 'Laviathan.png'),
    'Laviathan2':       os.path.join(DINOS_FRONT, 'Laviathan.png'),
    'Pectura':          os.path.join(DINOS_FRONT, 'Pectura.png'),
    'Pectura2':         os.path.join(DINOS_FRONT, 'Pectura.png'),
    'Ghoslink':         os.path.join(DINOS_FRONT, 'Ghoslink.png'),
    'Ghoslink2':        os.path.join(DINOS_FRONT, 'Ghoslink.png'),
    'Browler':          os.path.join(DINOS_FRONT, 'Browler.png'),
    'Browler2':         os.path.join(DINOS_FRONT, 'Browler.png'),
    'Scarlust':         os.path.join(DINOS_FRONT, 'Scarlust.png'),
    'Scarlust2':        os.path.join(DINOS_FRONT, 'Scarlust.png'),
    'Relucturen':       os.path.join(DINOS_FRONT, 'Relucturen.png'),
    'Relucturen2':      os.path.join(DINOS_FRONT, 'Relucturen.png'),
    'Malmallow':        os.path.join(DINOS_FRONT, 'Malmallow.png'),
    'Malmallow2':       os.path.join(DINOS_FRONT, 'Malmallow.png'),
    'Mallowking':       os.path.join(DINOS_FRONT, 'Mallowking.png'),
    'Mallowking2':      os.path.join(DINOS_FRONT, 'Mallowking.png'),
    'Frynx':            os.path.join(DINOS_FRONT, 'Frynx.png'),
    'Frynx2':           os.path.join(DINOS_FRONT, 'Frynx.png'),
    'Crystalynx':       os.path.join(DINOS_FRONT, 'Crystalynx.png'),
    'Crystalynx2':      os.path.join(DINOS_FRONT, 'Crystalynx.png'),
    'Mayvoid':          os.path.join(DINOS_FRONT, 'Mayvoid.png'),
    'Mayvoid2':         os.path.join(DINOS_FRONT, 'Mayvoid.png'),
    'Bullu':            os.path.join(DINOS_FRONT, 'Bullu.png'),
    'Bullu2':           os.path.join(DINOS_FRONT, 'Bullu.png'),
    'Voltzqueen':       os.path.join(DINOS_FRONT, 'Voltzqueen.png'),
    'Voltzqueen2':      os.path.join(DINOS_FRONT, 'Voltzqueen.png'),
    'Forestwood':       os.path.join(DINOS_FRONT, 'Forestwood.png'),
    'Forestwood2':      os.path.join(DINOS_FRONT, 'Forestwood.png'),
    'Tridacian':        os.path.join(DINOS_FRONT, 'Tridacian.png'),
    'Tridacian2':       os.path.join(DINOS_FRONT, 'Tridacian.png'),
    'Gartunis':         os.path.join(DINOS_FRONT, 'Gartunis.png'),
    'Gartunis2':        os.path.join(DINOS_FRONT, 'Gartunis.png'),
    'Auralizer':        os.path.join(DINOS_FRONT, 'Auralizer.png'),
    'Auralizer2':       os.path.join(DINOS_FRONT, 'Auralizer.png'),
    'Draxolotyl':       os.path.join(DINOS_FRONT, 'Draxolotyl.png'),
    'Draxolotyl2':      os.path.join(DINOS_FRONT, 'Draxolotyl.png'),
    'Typhantom':        os.path.join(DINOS_FRONT, 'Typhantom.png'),
    'Typhantom2':       os.path.join(DINOS_FRONT, 'Typhantom.png'),
    'Tsunami':          os.path.join(DINOS_FRONT, 'Tsunami.png'),
    'Tsunami2':         os.path.join(DINOS_FRONT, 'Tsunami.png'),
    'Tsukito':          os.path.join(DINOS_FRONT, 'Tsukito.png'),
    'Tsukito2':         os.path.join(DINOS_FRONT, 'Tsukito.png'),
    'Yetiwoo':          os.path.join(DINOS_FRONT, 'Yetiwoo.png'),
    'Yetiwoo2':         os.path.join(DINOS_FRONT, 'Yetiwoo.png'),
}

NPC_SHEETS = {
    # sprite_key -> path to 4x4 spritesheet (32x32 per cell)
    # row 0=down, 1=left, 2=right, 3=up  |  col 0=still, 1=walk, 2=still, 3=walk
    'amber':              os.path.join('assets', 'NPC', 'Professor_Amber.png'),
    'dc_lady':            os.path.join('assets', 'NPC', 'DC_LADY.png'),
    'dcmart_lady':        os.path.join('assets', 'NPC', 'DCMart_LADY.png'),
    'basic_trainer':      os.path.join('assets', 'NPC', 'BasicTrainer.png'),
    'basic_trainer2':     os.path.join('assets', 'NPC', 'BasicTrainer2.png'),
    'basic_trainer_girl': os.path.join('assets', 'NPC', 'BasicGirlTrainer.png'),
    'blk_b':              os.path.join('assets', 'NPC', 'BLK_B.png'),
    'skyy':               os.path.join('assets', 'NPC', 'Skyy.png'),
    'gray':               os.path.join('assets', 'NPC', 'gray.png'),
    'enemy_male':         os.path.join('assets', 'NPC', 'Enemy_Male.png'),
    'scarecrux':          os.path.join('assets', 'NPC', 'scarecrux_overworld.png'),
    'rocko':              os.path.join('assets', 'NPC', 'Beard.png'),
    'log':                os.path.join('assets', 'NPC', 'Log.png'),
    'curfeu':             os.path.join('assets', 'NPC', 'Curfeu.png'),
    'abby':               os.path.join('assets', 'NPC', 'Abby.png'),
    'vanessa':            os.path.join('assets', 'NPC', 'Enemy_Girl.png'),
    'emerson':            os.path.join('assets', 'NPC', 'Emerson.png'),
    'cobaltion':          os.path.join('assets', 'NPC', 'Cobaltion_overworld.png'),
    'sam':                os.path.join('assets', 'NPC', 'Sam.png'),
    'mom':                os.path.join('assets', 'NPC', 'Mom.png'),
    'barley':             os.path.join('assets', 'NPC', 'Volkit_overworld.png'),
    'cade':               os.path.join('assets', 'NPC', 'cade.png'),
    'farmer':             os.path.join('assets', 'NPC', 'farmer.png'),
    'debby':              os.path.join('assets', 'NPC', 'Blue_G.png'),
    'josh':               os.path.join('assets', 'NPC', 'Josh.png'),
    'celestreeyl':        os.path.join('assets', 'NPC', 'Celestreeyl_overworld.png'),
    'sparky':             os.path.join('assets', 'NPC', 'sparky_overworld.png'),
    'carrie':             os.path.join('assets', 'NPC', 'lady2.png'),
    'deimo':              os.path.join('assets', 'NPC', 'Deimo_overworld.png'),
    'vy':                 os.path.join('assets', 'NPC', 'VY_overworld.png'),
    'saydie':             os.path.join('assets', 'NPC', 'saydie.png'),
    'xander':             os.path.join('assets', 'NPC', 'Xander.png'),
    'malmallow':          os.path.join('assets', 'DINOS', 'OVERWORLD', 'Malmallow_overworld.png'),   # NPC/Malmallow_sprite.png, rows reordered
    'drafyton':           os.path.join('assets', 'DINOS', 'OVERWORLD', 'Drafyton_overworld.png'),   # game-size copy of Drafyton_sprite.png
}

# Static (non-4x4-sheet) NPC images scaled down to fit inside this (w, h)
# box, aspect ratio kept and transparent padding trimmed. Keyed by NPC_SHEETS key.
NPC_STATIC_FIT = {
    'barley': (32, 32),
    'celestreeyl': (48, 80),   # 1254px source art, ~2.5 tiles tall in the overworld
    'deimo': (56, 64),         # planet legendaries, ~2 tiles tall
    'vy':    (60, 60),
}

# Walk sheets of the dinos that follow the player (ANIM/follower.py), one per
# dino: <Name>_overworld.png, 4x4 square frames, rows down/left/right/up.
# tools/make_overworld.py makes them; no sheet = that dino doesn't follow.
DINO_OVERWORLD_DIR = os.path.join('assets', 'DINOS', 'OVERWORLD')

# Dinos don't follow inside buildings: every world that's a single .tmx, except
# these caves and planets, plus the Power Plant (the one building that's a .world).
DINO_FOLLOW_TMX = ('HORIZON_CAVE1.tmx', 'LUNAR_PLANET.tmx', 'SOLAR_PLANET.tmx', 'ROUGE_VOLCANO.tmx')
DINO_NO_FOLLOW_WORLDS = ('POWERPLANT.world',)

# Flyers, ghosts and swimmers: off the ground, with a shadow, and they keep
# moving while the player stands still. Name -> seconds per frame.
DINO_FLOATS = {
    'Voltzbee': 0.06, 'Voltzqueen': 0.06,
    'Luna': 0.11, 'Pectura': 0.10, 'Browler': 0.11, 'Netaslam': 0.10, 'Netyrant': 0.12, 'VY': 0.12,
    'Ghoslink': 0.17, 'Ghoulflame': 0.17, 'Ghoulmage': 0.17, 'Scarecrux': 0.17, 'Gourdecrux': 0.17,
    'Stormulus': 0.18, 'Tempestulos': 0.16, 'Cobaltion': 0.18, 'Mayvoid': 0.16,
    'Sharka': 0.12, 'Sharktastrophe': 0.13, 'Seasoo': 0.16, 'Typhoonray': 0.14, 'Typhantom': 0.14,
}

# Maps trainer_id -> NPC_SHEETS key for trainers that share a sprite.
# If a trainer_id isn't listed here, it falls back to its own trainer_id as the key.
NPC_SPRITE_KEY = {
    'ethan':         'basic_trainer',
    'shinji':        'basic_trainer2',
    'gym_trainer_a': 'blk_b',
    'gym_trainer_b': 'blk_b',
    'gym2_trainer_a': 'blk_b',
    'gym2_trainer_b': 'blk_b',
    'gym2_trainer_c': 'blk_b',
    'gym2_trainer_d': 'blk_b',
    'gym3_trainer_a': 'blk_b',
    'gym3_trainer_b': 'blk_b',
    'grunt1':        'enemy_male',
    'grunt2':        'enemy_male',
    'route2_girl':   'basic_trainer_girl',
    'route2_boy':    'basic_trainer',
    'dylan':         'basic_trainer2',
    'john':          'rocko',
    'cornmaze1':     'basic_trainer_girl',
    'cornmaze2':     'basic_trainer',
    'cornmaze3':     'rocko',
    'cornmaze4':     'basic_trainer_girl',
    'gray2':         'gray',
    'pp_grunt1':     'enemy_male',
    'pp_grunt2':     'enemy_male',
    'pp_grunt3':     'enemy_male',
    'pp_grunt_a':    'enemy_male',
    'pp_grunt_b':    'enemy_male',
    'pp_grunt_c':    'enemy_male',
    'pp_grunt_d':    'enemy_male',
    'hq_grunt_a':    'enemy_male',
    'hq_grunt_b':    'enemy_male',
    'cc_grunt_a':    'enemy_male',
    'cc_grunt_b':    'enemy_male',
    'cc_grunt_c':    'enemy_male',
    'vanessa_hq':    'vanessa',
    'gray_home':     'gray',
    'abby_home':     'abby',
    'collector':     'rocko',
    'jill':          'carrie',   # lady2.png
    'solar_lady':    'carrie',   # lady2.png
    'horizon_beard': 'rocko',    # Beard.png
    'matthew':       'rocko',    # Beard.png
    'dawson':        'farmer',   # farmer.png
    'nick':          'farmer',   # farmer.png
    'keller':        'farmer',   # farmer.png
    'luka':          'basic_trainer2',
    'riley':         'debby',    # Blue_G.png
    'dr_taft':       'rocko',    # Beard.png
    'jt':            'basic_trainer',
    'ty':            'basic_trainer2',
    'gym2_guard_a':  'enemy_male',
    'gym2_guard_b':  'enemy_male',
    'gym2_guard_c':  'enemy_male',
    'hannah':        'basic_trainer_girl',
    'tommy':         'basic_trainer',
    'gracie':        'carrie',   # lady2.png
    'becca':         'debby',    # Blue_G.png
    'nora':          'debby',    # Blue_G.png
    'kate':          'basic_trainer_girl',
    'grayson':       'basic_trainer2',
    'lilly':         'basic_trainer_girl',
    'kylie':         'basic_trainer_girl',
    'tucker':        'basic_trainer',
    'sammy':         'rocko',    # Beard.png
    'kendal':        'basic_trainer_girl',
    'malmallow_a':   'malmallow',
    'malmallow_b':   'malmallow',
    'malmallow_c':   'malmallow',
    'malmallow_d':   'malmallow',
    'malmallow_e':   'malmallow',
    'malmallow_f':   'malmallow',
    'malmallow_g':   'malmallow',
    'malmallow_h':   'malmallow',
}

# Dialogue-box speaker portraits: the display name used in a dialogue tag
# (e.g. "[Log] ...", from _tag_dialogue()/_split_dialogue()'s `name`) ->
# an NPC_SHEETS key to crop a small portrait from. Only named story cast
# members need an entry here; anyone not listed just shows no portrait.
DIALOGUE_PORTRAITS = {
    'Log':     'log',
    'Curfeu':  'curfeu',
    'Abby':    'abby',
    'Skyy':    'skyy',
    'Vanessa': 'vanessa',
    'Amber':   'amber',
    'Gray':    'gray',
    'Emerson': 'emerson',
    'Sam':     'sam',
    'Mom':     'mom',
    'Cade':    'cade',
    'Hollis':  'farmer',
    'Debby':   'debby',
    'Collector': 'rocko',
    'Josh':    'josh',
    'Carrie':  'carrie',
    'Kayla':   'carrie',   # lady2.png
    'Brady':   'rocko',    # Beard.png
    'Dawson':  'farmer',   # farmer.png
    'Nick':    'farmer',   # farmer.png
    'Keller':  'farmer',   # farmer.png
    'Luka':    'basic_trainer2',
    'Riley':   'debby',    # Blue_G.png
    'Dr. Taft': 'rocko',   # Beard.png
    'Hannah':  'basic_trainer_girl',
    'Tommy':   'basic_trainer',
    'Gracie':  'carrie',   # lady2.png
    'Saydie':  'saydie',
    'Xander':  'xander',
}

DOUBLE_BATTLE_BG_PATH = os.path.join('assets', 'SCREENS', 'Grass_Double Battles.png')

# Per-world NPC definitions: (trainer_id, tile_x, tile_y, facing, sight_range, npc_type)
WORLD_NPCS = {
    'LOST_REGION.world': [
        #Route 1.0 single battles
        ('basic_trainer_girl', 8, 29, 'left', 5, 'trainer'),
        ('ethan', -4, 20, 'up', 4, 'trainer'),
        ('nora', 11, 0, 'up', 5, 'trainer'),          # ROUTE_1.3

        # ROUTE_1.3 double battle pair — face south (down) watching for the player
        ('basic_trainer',  -2, -4, 'down', 6, 'trainer'),
        ('basic_trainer2', -1, -4, 'down', 6, 'trainer'),
        ('shinji', 13, -12, 'down', 5, 'trainer'),

        # ROUTE_2 double battle pair — ROUTE2.4, face north
        # Only spawns after the corn maze reveal (see game.py _spawn_world_npcs)
        ('grunt1', 50, -20, 'up', 6, 'trainer'),
        ('grunt2', 51, -20, 'up', 6, 'trainer'),

        # ROUTE_2.1 single battle
        ('route2_girl', 36, -37, 'up', 5, 'trainer'),
        ('rocko', 16, -35, 'right', 5, 'trainer'),

        # ROUTE_2.2 single battle
        ('route2_boy', 59, -29, 'up', 5, 'trainer'),
        ('dylan', 67, -38, 'down', 5, 'trainer'),

        # ROUTE2.7 single battle
        ('john', 68, -47, 'up', 5, 'trainer'),

        # CORN_MAZE3 lore prop
        ('scarecrux', 145, -53, 'down', 0, 'story'),
        ('sparky', 101, -71, 'down', 0, 'story'),

        # Lore NPC — worried about the solar panels' damage
        ('solar_lady', 33, -17, 'down', 0, 'story'),

        # Saydie side quest — talk to her on 5 different days/nights (ANIM/saydie_quest.py)
        ('saydie', -112, -24, 'left', 0, 'story'),

        # Lore NPC — rumors of Horizon Cave to the north
        ('horizon_beard', 88, -66, 'down', 0, 'story'),

        # Lore NPC — Matthew, shrugs off the blackouts
        ('matthew', 17, -21, 'down', 0, 'story'),

        # Sierra Town — Lilly hands out 5 DinoPods once (flag: lilly_gift_done)
        ('lilly', 33, 5, 'down', 0, 'story'),

        # Lore NPC — Dawson, wary of the activists at the power plant
        ('dawson', 60, -63, 'right', 0, 'story'),

        # Lore NPC — Nick, a farmer whose crops suffer from the solar panels
        ('nick', 82, -72, 'down', 0, 'story'),

        # Lore NPC — Hannah, watches for the lights over Lake Meridian
        ('hannah', 37, -91, 'up', 0, 'story'),

        # Lore NPC — Tommy, blames the solar panels for the flares/eclipses
        ('tommy', 27, -8, 'left', 0, 'story'),

        # Luka — scared of the corn maze; trades a Lv 15 Sharka for a Ghoulflame (flag: luka_traded)
        ('luka', 58, -48, 'left', 0, 'story'),

        # Shadow grunts blocking the path — gone once Gym 2 is beaten (see game.py GYM2_GUARDS)
        ('gym2_guard_a', 55, -70, 'down', 0, 'story'),
        ('gym2_guard_b', 55, -69, 'down', 0, 'story'),
        ('gym2_guard_c', 55, -68, 'down', 0, 'story'),

        # Dr. Taft — explains the power plant takeover, gives 2 Mega Sprays once (flag: taft_gift_done)
        ('dr_taft', -3, -51, 'down', 0, 'story'),

        # Riley — gives 5 DinoPods + 1 Revival Gem once (flag: riley_gift_done)
        ('riley', 109, -76, 'left', 0, 'story'),

        # Lore NPC — Gracie, hints at the corn maze's night-only rare dino
        ('gracie', 80, -58, 'down', 0, 'story'),

        # ROUTE4_2 / PALM_PORT9 single battles
        ('jill', -72, -41, 'down', 5, 'trainer'),
        ('becca', -49, 3, 'right', 5, 'trainer'),
        ('kylie', -40, 7, 'left', 5, 'trainer'),
        ('tucker', -37, 12, 'up', 5, 'trainer'),

        # ROUTE3_4 / ROUTE3_2 single battles
        ('kate', -13, -71, 'down', 5, 'trainer'),
        ('grayson', 30, -71, 'left', 5, 'trainer'),

        # Corn Maze single battles
        ('cornmaze1', 96, -56, 'right', 5, 'trainer'),
        ('cornmaze2', 119, -57, 'down', 5, 'trainer'),
        ('cornmaze3', 97, -71, 'down', 5, 'trainer'),
        ('cornmaze4', 115, -48, 'up', 5, 'trainer'),

        # Shadow Team Leader Vanessa — only spawns once the corn maze
        # reveal is done (see game.py _spawn_world_npcs); dormant (sight
        # range 0) until the post-grunt-battle story event activates her.
        ('vanessa', 47, -22, 'down', 0, 'story'),

    ],
    'DINOCENTER.tmx': [
        ('dc_lady',     9, 2, 'down', 0, 'healer'),
        ('dcmart_lady', 3, 2, 'down', 0, 'shop'),   # adjust tile position as needed
    ],
    'RESEARCH_LAB.tmx': [
        ('amber', 10, 3, 'down', 0, 'story'),
    ],
    'GYM1.tmx': [
        ('gym_trainer_a', 6, 8,  'down', 5, 'trainer'),
        ('gym_trainer_b', 13, 8, 'left', 5, 'trainer'),
    ],
    'GYM2.tmx': [
        ('log', 10, 2, 'down', 0, 'trainer'),
        ('gym2_trainer_a', 1, 6,   'right', 5, 'trainer'),
        ('gym2_trainer_b', 1, 3,   'right', 5, 'trainer'),
        ('gym2_trainer_c', 18, 11, 'left',  5, 'trainer'),
        ('gym2_trainer_d', 15, 4,  'up',    5, 'trainer'),
    ],
    # Silverleaf homes — present only early on (see Game._spawn_world_npcs)
    'GRAY_HOUSE.tmx': [
        ('gray_home', 4, 7, 'up', 0, 'story'),   # gone once encounters_unlocked
    ],
    'ABBY_HOUSE.tmx': [
        ('abby_home', 6, 5, 'down', 0, 'story'),   # gone once gym1_leader_defeated
    ],
    'MAZE_HOUSE.tmx': [
        ('carrie', 8, 9, 'down', 0, 'story'),   # warns about the maze at night, gives 5 Repels once
    ],
    'ELDER_HOUSE.tmx': [
        ('farmer', 8, 8, 'down', 0, 'story'),   # Hollis — "Lanterns in the Corn" side quest
    ],
    # Celestial planets — Lv 50 legendaries (Game.LEGENDS); gone once beaten/caught
    'LUNAR_PLANET.tmx': [
        ('deimo', 17, 4, 'down', 0, 'story'),
    ],
    'SOLAR_PLANET.tmx': [
        ('vy', 25, 7, 'down', 0, 'story'),
    ],
    'HORIZON_CAVE.world': [
        ('celestreeyl', 40, -31, 'down', 0, 'story'),   # top of HORIZON_CAVE8 — light-flash legendary battle
    ],
    'HORIZON_CAVE1.tmx': [
        ('josh', 9, 3, 'down', 0, 'story'),   # Horizon Cave guardian — gone once josh_defeated
    ],
    'ROUGE_CAVE.world': [
        ('sammy',  3,  4,   'right', 5, 'trainer'),
        ('kendal', 12, -14, 'down',  5, 'trainer'),
    ],
    'COBALT_CAVE.world': [
        ('jt', -14, 38, 'down', 5, 'trainer'),
        ('ty', -9, 25, 'down', 5, 'trainer'),
        # Shadow Group grunts guarding the way to Shadow HQ (see Game._spawn_world_npcs)
        ('cc_grunt_a', -16, 7,  'right', 12, 'trainer'),
        ('cc_grunt_b', -4,  9,  'left',  12, 'trainer'),
        ('cc_grunt_c', -16, 11, 'right', 12, 'trainer'),
    ],
    'SIERRA_HOUSE1.tmx': [
        ('keller', 13, 9, 'down', 0, 'story'),   # Lore NPC — praises Xander's solar energy
    ],
    'SIERRA_HOUSE2.tmx': [
        ('collector', 13, 8, 'down', 0, 'story'),   # Skelig Town visitor — Pectura -> Rhysnow trade
    ],
    'SIERRA_HOUSE3.tmx': [
        ('debby', 8, 7, 'down', 0, 'story'),    # Mom's sister — "Deliver Package to Mom" side quest
    ],
    'HOME_JET.tmx': [
        ('mom',    6, 9, 'down', 0, 'story'),
        ('barley', 4, 9, 'down', 0, 'story'),   # the family Volkit
    ],
    'GYM3.tmx': [
        ('sam', 9, 2, 'down', 0, 'trainer'),
        ('gym3_trainer_a', 16, 6, 'left',  5, 'trainer'),
        ('gym3_trainer_b', 4, 8,  'right', 5, 'trainer'),
    ],
    'POWERPLANT.world': [
        ('pp_grunt_c', 14, 4, 'down', 5, 'trainer'),
        ('pp_grunt_d', 33, 6, 'left', 5, 'trainer'),
    ],
}

ENCOUNTER_BASE_SIZE = 150
ENCOUNTER_DINO_SIZES = {
    # Scale multipliers relative to ENCOUNTER_BASE_SIZE (1.0 = 150x150)
    'Creuw':    0.70,
    'Luna':     1.35,
    'Ghoslink': 1.3,
    'Rhinecicle': 1.2,

}
# Enemy-side (front) single-battle sprite nudge: name -> dy in pixels
# (+ = down, - = up). Move animations and the catch throw aim at the moved spot.
FRONT_SPRITE_DY = {
    'Vusion': -20,
}

# Player-side (back) battle sprite tweaks: name -> (scale, dy).
# scale multiplies the normal sprite box; dy shifts it in pixels at the
# single-battle size (+ = down, - = up). The sprite stays centered and
# bottom-anchored on the text box, so scaling grows/shrinks it upward.
BACK_SPRITE_TWEAKS = {
    'Rhysnow':    (0.82, 0),
    'Tygraflare': (1.3, 8),
    'Prowscar':   (1.0, 14),
    'Vusion':     (1.25, 15),
    'Rhinecicle': (1.15, 14),
    'Sortle': (1.15, 12),

}


ICON_DINOS_PATH = {
    'Vusion':    os.path.join(DINOS_PATH, 'Vusion_Icon.png'),
}

MAP_ENTITY_PATH = {
    'dinocenter': os.path.join(ASSETS_PATH, 'dc.png'),
}

ITEMS = {
    "DinoPod": {
        "name": "DinoPod",
        "icon": os.path.join(ITEMS_PATH, "dinopod.png"),
        "description": "A basic device used to capture wild Dinos",
        "catch_rate": 0.4,
        "catch_floor": 0.15,   # never drops below this after HP/level/stat penalties
        "catch_cap": 0.75,     # never rises above this after HP/level bonuses
    },
    "DinoCapsule": {
        "name": "DinoCapsule",
        "icon": os.path.join(ITEMS_PATH, "dinopod+.png"),
        "description": "A powerful device used to capture wild Dinos",
    },
    "Whitepod": {
        "name": "Whitepod",
        "icon": os.path.join(ITEMS_PATH, "ballwhite.png"),
        "description": "Premium pod with a higher catch rate",
        "catch_rate": 0.95,
    },
    "Repel": {
        "name": "Repel",
        "icon": os.path.join(ITEMS_PATH, "repel.png"),
        "description": "Wards off lower-level dinos for 250 steps",
    },
    "Revival Gem": {
        "name": "Revival Gem",
        "icon": os.path.join(ITEMS_PATH, "revival_gem.png"),
        "description": "Revives a fainted Dino with half its max HP back",
    },
    "Mega Spray": {
        "name": "Mega Spray",
        "icon": os.path.join(ITEMS_PATH, "mega_heal.png"),
        "description": "Heals a chosen Dino for 50 HP",
    },
    "Twilight Lunar Shard": {
        "name": "Twilight Lunar Shard",
        "icon": os.path.join(ITEMS_PATH, "twilight_lunar_shard.png"),
        "description": "A lunar shard left behind by Cobaltion, humming with twilight energy",
        "special": True,   # story/quest item: goes in the bag's Special tab
    },
    "Celestial Solar Shard": {
        "name": "Celestial Solar Shard",
        "icon": os.path.join(ITEMS_PATH, "celestial_solar_shard.png"),
        "description": "A solar shard left behind by Celestreeyl, shimmering with every color of light",
        "special": True,
    },
    # From Xander on the Palm Port pier (hatches into Drafy in the Rouge Volcano)
    "Iridescent Egg": {
        "name": "Iridescent Egg",
        "icon": os.path.join(ITEMS_PATH, "iridescent_egg.png"),
        "description": "A cracked egg that shimmers like crystal. Something is stirring inside",
        "special": True,
    },
    # In the bag only while the delivery quest is active (Game._sync_quest_items)
    "Debby's Package": {
        "name": "Debby's Package",
        "icon": os.path.join(ITEMS_PATH, "package.png"),
        "description": "A gift from Debby. Bring it to Mom in Silverleaf Town",
        "special": True,
    },
    # TMs: one-time use, teach `tm_move` to a Dino that shares the move's type
    # (see Game.use_tm). Any item with a 'tm_move' key is treated as a TM.
    "TM Solar Flare": {
        "name": "TM Solar Flare",
        "icon": os.path.join(ITEMS_PATH, "tm_magma.png"),
        "description": "Teaches Solar Flare to a Magma-type Dino. Single use.",
        "tm_move": "Solar Flare",
    },
    "TM Leaf Ultima": {
        "name": "TM Leaf Ultima",
        "icon": os.path.join(ITEMS_PATH, "tm_earth.png"),
        "description": "Teaches Leaf Ultima to an Earth-type Dino. Single use.",
        "tm_move": "Leaf Ultima",
    },
    "TM Tree Spin": {
        "name": "TM Tree Spin",
        "icon": os.path.join(ITEMS_PATH, "tm_earth.png"),
        "description": "Teaches Tree Spin to an Earth-type Dino. Single use.",
        "tm_move": "Tree Spin",
    },
    "TM Eternal Blue": {
        "name": "TM Eternal Blue",
        "icon": os.path.join(ITEMS_PATH, "tm_aqua.png"),
        "description": "Teaches Eternal Blue to an Aqua-type Dino. Single use.",
        "tm_move": "Eternal Blue",
    },
    "TM Shadow Veil": {
        "name": "TM Shadow Veil",
        "icon": os.path.join(ITEMS_PATH, "tm_dark.png"),
        "description": "Teaches Shadow Veil to a Dark-type Dino. Single use.",
        "tm_move": "Shadow Veil",
    },
}

# Items placed in a world from code rather than from the map's TMX objects.
# world file -> [(tile_x, tile_y, item name)]. Once picked up they stay gone
# (Game.picked_up_world_items), same as TMX items.
SCRIPTED_WORLD_ITEMS = {
    'LOST_REGION.world': [
        (2, -104, "TM Eternal Blue"),
        (-30, 10, "TM Leaf Ultima"),
        (96, -75, "TM Shadow Veil"),
        (16, -33, "DinoPod"),
        (53, -42, "DinoPod"),
        (93, -32, "DinoPod"),
        (58, -52, "DinoPod"),
        (91, -72, "Whitepod"),
        (1, -48, "Whitepod"),
        (47, -85, "DinoPod"),
        (32, -115, "DinoPod"),
        (42, -69, "Repel"),
        (-105, -139, "Whitepod"),   # Rouge Town 1
    ],
    'COBALT_CAVE.world': [
        (17, 26, "Whitepod"),
        (-21, 18, "Whitepod"),
        (3, 5, "Repel"),
    ],
    'ROUGE_CAVE.world': [
        (16, -8, "Repel"),
        (57, 11, "Revival Gem"),
    ],
}

# Ball type -> icon path (used for heal animation and party display)
BALL_ICONS = {
    'DinoPod':     os.path.join(ITEMS_PATH, 'dinopod.png'),
    'DinoCapsule': os.path.join(ITEMS_PATH, 'dinopod+.png'),
    'Whitepod':    os.path.join(ITEMS_PATH, 'ballwhite.png'),
    'ballwhite':   os.path.join(ITEMS_PATH, 'ballwhite.png'),
}

# Items available in the DinoMart shop
SHOP_ITEMS = [
    {'name': 'DinoPod',      'price': 300},
    {'name': 'Whitepod',     'price': 1500},
    {'name': 'Repel',        'price': 500},
    {'name': 'Mega Spray',   'price': 1000},
    {'name': 'Revival Gem',  'price': 2000},
]

# Ball pickups on map — Tiled object property "item" -> dino name
DINO_BALL_MAP = {
    'dino1': 'Floravel',
    'dino2': 'Volkit',
    'dino3': 'Corlave',
}
DINO_BALL_LEVEL = 5

SPAWN_POINTS = {
    # 'home':      (352, 1392),   # START_TOWN tile (10,7) in world pixels 32 per tile
    'home':  (608, -672),   # TOWN_1.3 tile (25, -21) in world pixels
}


class MapEntity(pygame.sprite.Sprite):
    def __init__(self, image, tile_x, tile_y, tile_size, solid=True):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.topleft = (tile_x * tile_size, tile_y * tile_size)
        self.solid = solid
