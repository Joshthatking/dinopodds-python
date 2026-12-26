import config
import random

STAT_STAGE_MULT = {
    -6: 0.25, -5: 0.28, -4: 0.33, -3: 0.40,
    -2: 0.50, -1: 0.67,  0: 1.0,
     1: 1.25,  2: 1.50,  3: 2.0,
     4: 2.5,   5: 3.0,   6: 3.5,
}

# XP split between the active dino and its bench, by number of dinos alive.
# Single source of truth — used for both the XP actually granted and the
# on-screen "gained X XP" messages, so the two can't drift apart again.
ACTIVE_XP_MULT_SOLO  = 2.0   # active dino's multiplier when it's the only one alive
ACTIVE_XP_MULT_PARTY = 1.5   # active dino's multiplier when others are alive too
BENCH_XP_MULT = {2: 1.0, 3: 0.9, 4: 0.7, 5: 0.5, 6: 0.4}

# Objectives notepad (i menu -> Objectives). Each row is
# (id, label before completion, label once completed, story flags).
# The first frame any of its flags is True, Game._record_objective_times
# stamps the current play time into Game.objective_times[id].
# The rematch flags aren't set anywhere yet — set them when those battles
# are won and their times will record on their own.
OBJECTIVES = [
    ('gym1',         'Gym 1', 'Gym 1',         ('gym1_leader_defeated',)),
    ('gym2',         'Gym 2', 'Gym 2',         ('gym2_leader_defeated',)),
    ('gym3',         'Gym 3', 'Gym 3',         ('gym3_leader_defeated',)),
    ('gym1_rematch', 'Gym ?', 'Gym 1 Rematch', ('gym1_rematch_defeated',)),
    ('gym2_rematch', 'Gym ?', 'Gym 2 Rematch', ('gym2_rematch_defeated',)),
    ('gym3_rematch', 'Gym ?', 'Gym 3 Rematch', ('gym3_rematch_defeated',)),
    ('josh',         '???',   'Josh',          ('josh_battle_won', 'josh_defeated')),
]

TRAINER_DATA = {
    # Xander Cave event: the pair that jumps the player, then the pair that was
    # attacking Xander (a double battle each, see Game._check_xander_scene).
    # No coins, they're wild dinos.
    'malmallow_a': {
        'name': 'The swarm',
        'dinos': {0: ('Malmallow', 21)},
        'defeated': False,
        'biome': 'cave',
        'rank': 'medium',
    },
    'malmallow_b': {
        'name': 'The swarm',
        'dinos': {0: ('Malmallow', 21)},
        'defeated': False,
        'biome': 'cave',
        'rank': 'medium',
    },
    'malmallow_c': {
        'name': 'The swarm',
        'dinos': {0: ('Malmallow', 23)},
        'defeated': False,
        'biome': 'cave',
        'rank': 'medium',
    },
    'malmallow_d': {
        'name': 'The swarm',
        'dinos': {0: ('Malmallow', 23)},
        'defeated': False,
        'biome': 'cave',
        'rank': 'medium',
    },
    'amber': {
        'name': 'Amber',
        'dinos': {0: ('Anemamace', 7), 1: ('Vusion', 8)},
        'dialog': {
            'default': ['Hey Trainer!', 'Lets Battle!'],
            'defeated': ['You are very strong!', "Let's fight again sometime?"]},
        'directions': ['down'],
        'look_around': True,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 150,
        'rank': 'medium',
    },
    'grunt1': {
        'name': 'Grunt',
        'partner': 'grunt2',
        'dinos': {0: ('Ghoulflame', 16)},
        'dialog': {'default': ["You shouldn't be here!"],
                            'defeated': ["... If the boss knew you were here... stay out of our business"]},
        'directions': ['down'],
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 400,
        'rank': 'lowest',
    },
    'grunt2': {
        'name': 'Grunt',
        'partner': 'grunt1',
        'dinos': {0: ('Ghoslink', 15)},
        'dialog': {'default': ["You shouldn't be here!"],
                    'defeated': ["... If the boss knew you were here... stay out of our business"]},
        'directions': ['down'],
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 400,
        'rank': 'lowest',
    },
    'basic_trainer': {
        'name': 'Rex',
        'partner': 'basic_trainer2',
        'dinos': {0: ('Bullu', 4)},
        'dialog': {'default': ["Two against two!", "Double battle, go!"]},
        'directions': ['down'],
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 250,
        'rank': 'lowest',
    },
    'basic_trainer2': {
        'name': 'Luke',
        'partner': 'basic_trainer',
        'dinos': {0: ('Voltzbee', 4)},
        'dialog': {'default': ["We fight as one!"]},
        'directions': ['down'],
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 250,
        'rank': 'lowest',
    },
    'basic_trainer_girl': {
        'name': 'Lila',
        'dinos': {0: ('Bullu', 3), 1: ('Teamtwood', 3)},
        'dialog': {
            'default':  ["Hi do you want to battle with me?", "Get ready!"],
            'defeated': ["Yay thanks for the battle"]
        },
        'directions': ['left'],
        'look_around': True,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 150,
        'rank': 'lowest',
    },
    'route2_girl': {
        'name': 'Cleo',
        'dinos': {0: ('Teamtwood', 12), 1: ('Pectura',13)},
        'dialog': {
            'default':  ["Hey! You look like a good trainer.", "Let's battle!"],
            'defeated': ["Wow, you're really strong!"]
        },
        'directions': ['down'],
        'look_around': True,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 300,
        'rank': 'lowest',
    },
    'route2_boy': {
        'name': 'Will',
        'dinos': {0: ('Prickly', 15)},
        'dialog': {
            'default':  ["Hold up, you're not passing without a battle!", "Let's go!"],
            'defeated': ["Alright, you can head on through."]
        },
        'directions': ['up'],
        'look_around': True,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 250,
        'rank': 'lowest',
    },
    'dylan': {
        'name': 'Dylan',
        'dinos': {0: ('Sortle', 12), 1: ('Bullicorn', 14)},
        'dialog': {
            'default':  ["You've got some nerve coming through here.", "Let's battle!"],
            'defeated': ["Not bad at all."]
        },
        'directions': ['down'],
        'look_around': True,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 300,
        'rank': 'lowest',
    },
    'rocko': {
        'name': 'Rocko',
        'dinos': {0: ('Pectura', 9), 1: ('Tsunami', 9)},
        'dialog': {
            'default':  ["Hah, new guy on Route 2!", "Let's see what you've got!"],
            'defeated': ["Guess I've still got some toughening up to do."]
        },
        'directions': ['down'],
        'look_around': True,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 300,
        'rank': 'lowest',
    },
    'ethan': {
        'name': 'Ethan',
        'dinos': {0: ('Netaslam', 5)},
        'dialog': {
            'default':  ["I never lose...", "Get ready!"],
            'defeated': ["Dang I gotta do better"]
        },
        'directions': ['up'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 200,
        'rank': 'lowest',
    },
    'nora': {
        'name': 'Nora',
        'dinos': {0: ('Tsunami', 5), 1: ('Pectura', 6)},
        'dialog': {
            'default':  ["Hey, wait up! I just caught a new dino.", "Let's battle!"],
            'defeated': ["Aww, I'll train harder next time!"]
        },
        'directions': ['up'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 200,
        'rank': 'lowest',
    },

    'shinji': {
        'name': 'Shinji',
        'dinos': {0: ('Creuw', 4), 1: ('Bullu', 6)},
        'dialog': {
            'default':  ["Been waiting all day", "Let's Battle!"],
            'defeated': ["Good job, almost at the city!"]
        },
        'directions': ['down'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 250,
        'rank': 'lowest',
    },
    'gray': {
        'name': 'Gray',
        'dinos': {0: ('Skolt', 5), 1: ('Netaslam', 6)},   # + his counter-starter Lv 8 last (game._maybe_add_gray_rival)
        'dialog': {
            'default':  [
                "It's been awhile Jet, I am ready to start this journey and get stronger,",
                "therefore lets have a battle and test out strength"
            ],
            'defeated': [
                "I like a challenge, next time I'll be more prepared.",
                "Keep at it, and I will too.."
            ]
        },
        'directions': ['up'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 500,
        'rank': 'lowest',   # eased for the first rival fight (was 'rival')
    },
    'gray2': {
        # Gray's rematch on Route 3, right after the Gym 2 badge. Same
        # counter-starter trick as his first battle (see _maybe_add_gray_rival
        # / override_first_dino), just the evolved form at level 21 this time.
        'name': 'Gray',
        'dinos': {0: ('Skolt', 18), 1: ('Rhysnow', 19), 2: ('Netyrant', 22)},
        'dialog': {
            'default':  [
                "Jet! Wait up!",
                "Heh, heard you already took down the second gym leader.",
                "I've been training hard since our last match, my team's grown a lot stronger.",
                "Let's see if you can keep up. Ready?"
            ],
            'defeated': [
                "Ha... you're really something else.",
                "Alright, I've got more work to do. But I'm not done yet, next time I'll be ready."
                "Lets keep pushing it, we will be stronger than all the gym leaders in time, see you soon..."

            ]
        },
        'directions': ['right'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 1000,
        'rank': 'rival',
    },
    # Power Plant grunts — the scripted double battle alongside Skyy.
    'pp_grunt1': {
        'name': 'Grunt',
        'dinos': {0: ('Ghoulflame', 19)},
        'dialog': {
            'default':  ["You're not getting past us!"],
            'defeated': ["Don't worry about us.", "Get out of here, kid."]
        },
        'directions': ['down'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 350,
        'rank': 'lowest',
    },
    'pp_grunt2': {
        'name': 'Grunt',
        'dinos': {0: ('Ghoslink', 19)},
        'dialog': {
            'default':  ["You're not getting past us!"],
            'defeated': ["Don't worry about us.", "Get out of here, kid."]
        },
        'directions': ['down'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 350,
        'rank': 'lowest',
    },
    # Power Plant interior — the "elite" grunt pair, sequential single battles.
    'pp_grunt_a': {
        'name': 'Grunt',
        'dinos': {0: ('Prowscar', 21), 1: ('Bouldava', 21)},
        'dialog': {
            'default':  ["Don't bother, I am one of the highest ranked grunts here."],
            'defeated': ["Tch... not bad."]
        },
        'directions': ['right'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 500,
        'rank': 'medium',
    },
    'pp_grunt_b': {
        'name': 'Grunt',
        'dinos': {0: ('Ghoulflame', 22), 1: ('Sortle', 21)},
        'dialog': {
            'default':  ["Let me handle this."],
            'defeated': ["Well... our job here is done."]
        },
        'directions': ['left'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 550,
        'rank': 'medium',
    },
    # Shadow HQ — the grunt at (9,10) who walks up once the intro scene ends.
    'hq_grunt_b': {
        'name': 'Grunt',
        'dinos': {0: ('Ghoslink', 22), 1: ('Lavaleo', 22)},
        'dialog': {
            'default':  ["You're not getting anywhere near our leaders! Your solar power is usless if we can block the sun"],
            'defeated': ["No... the plan can't be stopped now."]
        },
        'directions': ['down'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 600,
        'rank': 'medium',
    },
    # Shadow HQ — Vanessa rematch, after Skyy heals the party.
    'vanessa_hq': {
        'name': 'Vanessa',
        'dinos': {0: ('Lavaleo', 23), 1: ('Rockull', 25), 2: ('Sharktastrophe', 24), 3: ('Gourdecrux', 25)},
        'dialog': {
            'default':  ["You again...", "This time I said I wouldn't go easy"],
            'defeated': ["This is not the last time you will see me, there is much more that you do not know..."]
        },
        'directions': ['down'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 1500,
        'rank': 'boss',
    },
    # Power Plant interior — plain standing guards (sight-triggered).
    'pp_grunt_c': {
        'name': 'Grunt',
        'dinos': {0: ('Netaslam', 18),1: ('Prowscar', 19)},
        'dialog': {
            'default':  ["You shouldn't be here!"],
            'defeated': ["Ugh... fine, go on."]
        },
        'directions': ['down'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 350,
        'rank': 'lowest',
    },
    'pp_grunt_d': {
        'name': 'Grunt',
        'dinos': {0: ('Stormulus', 19)},
        'dialog': {
            'default':  ["You shouldn't be here!"],
            'defeated': ["Ugh... fine, go on."]
        },
        'directions': ['left'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 380,
        'rank': 'lowest',
    },
    'skyy': {
        'name': 'Skyy',
        'dinos': {0: ('Creuw', 12), 1: ('Netaslam', 13), 2: ('Luna', 15)},
        'dialog': {
            'default':  [
                "Welcome to the Sierra Flying Gym. I am Gym Leader Skyy.",
                "My dinos are built to endure — I hope you're ready for a real fight!"
            ],
            'defeated': [
                "Well done... you've earned the Sierra Badge.",
                "The road ahead will challenge you even more. Good luck."
            ]
        },
        'directions': ['down'],
        'look_around': False,
        'defeated': False,
        'biome': 'gym',
        'reward_coins': 1000,
        'rank': 'lowest',   # eased for the first gym (was 'medium')
    },
    'gym_trainer_a': {
        'name': 'Mike',
        'dinos': {0: ('Creuw', 10), 1: ('Netaslam', 11)},
        'dialog': {
            'default':  ["You won't reach Skyy without going through me!", "Let's go!"],
            'defeated': ["Strong... keep pushing."]
        },
        'directions': ['up'],
        'look_around': True,
        'defeated': False,
        'biome': 'gym',
        'reward_coins': 200,
        'rank': 'lowest',
    },
    'gym_trainer_b': {
        'name': 'Connor',
        'dinos': {0: ('Creuw', 9), 1: ('Pectura', 10)},
        'dialog': {
            'default':  ["Skyy trained us well. Don't underestimate the gym!", "Battle!"],
            'defeated': ["You're tougher than I expected!"]
        },
        'directions': ['left'],
        'look_around': True,
        'defeated': False,
        'biome': 'gym',
        'reward_coins': 200,
        'rank': 'lowest',
    },
    'log': {
        'name': 'Log',
        'dinos': {0: ('Prickly', 17), 1: ('Scarecrux', 18), 2: ('Cyflactus', 21)},
        'dialog': {
            'default':  [
                "Jet! Good to see you made it to the Earth Gym.",
                "I've been itching for that good challenge I mentioned back at the corn maze.",
                "Let's see if you can handle the toughness of the earth itself!"
            ],
            'defeated': [
                "Ha! I knew you had it in you.",
                "You've earned the Earth Badge, fair and square.",
                "Keep pushing forward, Jet — there's more waiting for you out there."
            ]
        },
        'directions': ['down'],
        'look_around': False,
        'defeated': False,
        'biome': 'gym',
        'reward_coins': 1200,
        'rank': 'medium',
    },
    # Horizon Cave guardian — HORIZON_CAVE1, blocks the "cele" entrance until
    # beaten. Battle only starts once Gym 3 is cleared (see Game._interact_josh).
    'josh': {
        'name': 'Josh',
        'dinos': {0: ('Skolt', 38), 1: ('Ghoslink', 39), 2: ('Scarlust', 40), 3: ('Drafyton', 40), 4: ('Vusion', 41)},
        'dialog': {
            'locked':   ["... You are not strong enough to enter, I alone am the honored one"],
            'default':  [
                "Beyond this entry in Horizon Cave lies a time-warp caused by the celestial intrusions",
                "I alone guard this preventing any one from entering, unless they can handle what lies ahead...",
            ],
            'defeated': [
                "You have what it takes...",
                "Do what you must...",
            ]
        },
        'directions': ['down'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 5000,
        'rank': 'boss',
    },
    # Gym 3 — Palm Port (aqua)
    'sam': {
        'name': 'Sam',
        'dinos': {0: ('Magnecrab', 24),1: ('Sharktastrophe', 24), 2: ('Seasoo', 25), 3: ('Typhantom', 27)},
        'dialog': {
            'default':  [
                "Welcome to the Aqua Gym!",
                "The tides here have tested every trainer who walked these sands.",
                "Let's see if you can ride the wave!"
            ],
            'defeated': [
                "Wow, what a battle! You rode those waves like you were born on them.",
                "That Aqua Badge is yours, you've more than earned it.",
                "I knew you'd make it here. Palm Port will always have a spot for you, come back and visit anytime!"
            ]
        },
        'directions': ['down'],
        'look_around': False,
        'defeated': False,
        'biome': 'gym',
        'reward_coins': 1500,
        'rank': 'medium',
    },
    'gym3_trainer_a': {
        'name': 'Marina',
        'dinos': {0: ('Magnecrab', 23)},
        'dialog': {
            'default':  ["The current's strong in here!", "Let's battle!"],
            'defeated': ["Washed right out..."]
        },
        'directions': ['left'],
        'look_around': False,
        'defeated': False,
        'biome': 'gym',
        'reward_coins': 450,
        'rank': 'lowest',
    },
    'gym3_trainer_b': {
        'name': 'Wade',
        'dinos': {0: ('Anemamace', 23)},
        'dialog': {
            'default':  ["You'll have to get past me before you see Sam!"],
            'defeated': ["Sam's going to be a lot tougher than me."]
        },
        'directions': ['right'],
        'look_around': False,
        'defeated': False,
        'biome': 'gym',
        'reward_coins': 450,
        'rank': 'lowest',
    },
    'gym2_trainer_a': {
        'name': 'Rocco',
        'dinos': {0: ('Teamtwood', 15), 1: ('Prickly', 16)},
        'dialog': {
            'default':  ["You won't get past me without a fight!", "Let's see what you've got!"],
            'defeated': ["Guess I need to toughen up more."]
        },
        'directions': ['right'],
        'look_around': True,
        'defeated': False,
        'biome': 'gym',
        'reward_coins': 350,
        'rank': 'lowest',
    },
    'gym2_trainer_b': {
        'name': 'Sage',
        'dinos': {0: ('Floravel', 17)},
        'dialog': {
            'default':  ["This gym tests more than just strength.", "Let's battle!"],
            'defeated': ["Well fought, trainer."]
        },
        'directions': ['right'],
        'look_around': True,
        'defeated': False,
        'biome': 'gym',
        'reward_coins': 350,
        'rank': 'lowest',
    },
    'gym2_trainer_c': {
        'name': 'Clay',
        'dinos': {0: ('Forestwood', 17)},
        'dialog': {
            'default':  ["Log trained us well for moments like this.", "Get ready!"],
            'defeated': ["Not bad at all!"]
        },
        'directions': ['left'],
        'look_around': True,
        'defeated': False,
        'biome': 'gym',
        'reward_coins': 350,
        'rank': 'lowest',
    },
    'gym2_trainer_d': {
        'name': 'Moss',
        'dinos': {0: ('Prickly', 18)},
        'dialog': {
            'default':  ["The earth doesn't yield easily, and neither do I!"],
            'defeated': ["Impressive... Log will want to hear about this."]
        },
        'directions': ['up'],
        'look_around': True,
        'defeated': False,
        'biome': 'gym',
        'reward_coins': 350,
        'rank': 'lowest',
    },
    'vanessa': {
        'name': 'Vanessa',
        'dinos': {0: ('Roxer', 16), 1: ('Lavaleo', 15), 2: ('Sharka', 16), 3: ('Gourdecrux', 17)},
        'dialog': {
            'default':  ["You fools, in time you will understand the harm you are causing"],
            'defeated': ["Next time I won't be as easy on you..."]
        },
        'directions': ['down'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 1200,
        'rank': 'boss',
    },
    'john': {
        'name': 'John',
        'dinos': {0: ('Bullu', 12), 1: ('Bullu', 13), 2: ('Bullicorn', 14)},
        'dialog': {
            'default':  ["These horns aren't just for show, kid.", "Let's battle!"],
            'defeated': ["Ha! You handled my herd well."]
        },
        'directions': ['up'],
        'look_around': True,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 450,
        'rank': 'lowest',
    },
    # Corn Maze trainers
    'cornmaze1': {
        'name': 'Wendy',
        'dinos': {0: ('Teamtwood', 13), 1: ('Voltzbee', 14)},
        'dialog': {
            'default':  ["Ugh, I've been wandering this maze for ages!", "Let's battle to pass the time!"],
            'defeated': ["Ha, guess I needed the distraction anyway."]
        },
        'directions': ['right'],
        'look_around': True,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 320,
        'rank': 'lowest',
    },
    'cornmaze2': {
        'name': 'Milo',
        'dinos': {0: ('Sortle', 14)},
        'dialog': {
            'default':  ["Bet you can't find your way through here without a fight!", "Let's go!"],
            'defeated': ["Aw man... guess the maze wins again."]
        },
        'directions': ['down'],
        'look_around': True,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 260,
        'rank': 'lowest',
    },
    'cornmaze3': {
        'name': 'Hank',
        'dinos': {0: ('Ghoulflame', 15), 1: ('Chomper', 13)},
        'dialog': {
            'default':  ["This corn maze has seen better trainers than you.", "Prove yourself!"],
            'defeated': ["Heh, not bad, kid."]
        },
        'directions': ['down'],
        'look_around': True,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 340,
        'rank': 'lowest',
    },
    'cornmaze4': {
        'name': 'Piper',
        'dinos': {0: ('Prickly', 12), 1: ('Pectura', 14)},
        'dialog': {
            'default':  ["Lost? Me too! Let's battle while we figure it out.", "Ready?"],
            'defeated': ["Still lost, but that was fun!"]
        },
        'directions': ['up'],
        'look_around': True,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 310,
        'rank': 'lowest',
    },
    # ROUTE4_2
    'jill': {
        'name': 'Jill',
        'dinos': {0: ('Seasoo', 23), 1: ('Auraliz', 24)},
        'dialog': {
            'default':  ["The cold air out here keeps my dinos sharp!", "Let's battle!"],
            'defeated': ["Brr... you sure warmed things up."]
        },
        'directions': ['down'],
        'look_around': True,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 500,
        'rank': 'lowest',
    },
    # PALM_PORT9
    'becca': {
        'name': 'Becca',
        'dinos': {0: ('Sharktastrophe', 24), 1: ('Skolt', 24)},
        'dialog': {
            'default':  ["You're in Palm Port waters now!", "Let's see what you've got!"],
            'defeated': ["Washed up... nice battle."]
        },
        'directions': ['right'],
        'look_around': True,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 500,
        'rank': 'lowest',
    },
    'kylie': {
        'name': 'Kylie',
        'dinos': {0: ('Auralizer', 28), 1: ('Bullicorn', 29), 2: ('Netyrant', 30)},
        'dialog': {
            'default':  ["The sea breeze always gets my dinos fired up!", "Ready for a battle?"],
            'defeated': ["Wow, you're strong! The waves weren't on my side today."]
        },
        'directions': ['left'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 800,
        'rank': 'lowest',
    },
    'tucker': {
        'name': 'Tucker',
        'dinos': {0: ('Rockull', 28), 1: ('Rhinecicle', 29), 2: ('Chomper', 30)},
        'dialog': {
            'default':  ["Hey! My team's tough as rock.", "Think you can crack us?"],
            'defeated': ["Cracked wide open... nice job."]
        },
        'directions': ['up'],
        'look_around': False,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 850,
        'rank': 'lowest',
    },
    # COBALT_CAVE.world
    'jt': {
        'name': 'JT',
        'dinos': {0: ('Lavaleo', 23), 1: ('Ghoulflame', 23)},
        'dialog': {
            'default':  ["It's pitch black in here, but my dinos light the way!", "Let's battle!"],
            'defeated': ["Guess my flames burned out..."]
        },
        'directions': ['down'],
        'look_around': False,
        'defeated': False,
        'biome': 'cave',
        'reward_coins': 750,
        'rank': 'lowest',
    },
    'ty': {
        'name': 'Ty',
        'dinos': {0: ('Rockull', 25)},
        'dialog': {
            'default':  ["Rockull and I have been training deep in this cave.", "You won't crack us!"],
            'defeated': ["Not even a dent... that's tough to take."]
        },
        'directions': ['down'],
        'look_around': False,
        'defeated': False,
        'biome': 'cave',
        'reward_coins': 700,
        'rank': 'lowest',
    },
    # Cobalt Cave Shadow Group grunts on the way to Shadow HQ. Present from
    # pp_eclipse_reveal_done until Vanessa is beaten in Shadow HQ
    # (Game._spawn_world_npcs).
    'cc_grunt_a': {
        'name': 'Grunt',
        'dinos': {0: ('Ghoulflame', 20), 1: ('Roxer', 21)},
        'dialog': {
            'default':  ["We cannot let you disrupt our plans!"],
            'defeated': ["Our plans won't stop for one loss..."]
        },
        'directions': ['right'],
        'look_around': False,
        'defeated': False,
        'biome': 'cave',
        'reward_coins': 500,
        'rank': 'medium',
    },
    'cc_grunt_b': {
        'name': 'Grunt',
        'dinos': {0: ('Lavaleo', 20), 1: ('Frostle', 20)},
        'dialog': {
            'default':  ["We won't let you get to our leaders!"],
            'defeated': ["The leaders will deal with you..."]
        },
        'directions': ['left'],
        'look_around': False,
        'defeated': False,
        'biome': 'cave',
        'reward_coins': 500,
        'rank': 'medium',
    },
    'cc_grunt_c': {
        'name': 'Grunt',
        'dinos': {0: ('Ghoslink', 20), 1: ('Cyflactus', 22)},
        'dialog': {
            'default':  ["We aren't scared of you!"],
            'defeated': ["Okay... maybe a little scared."]
        },
        'directions': ['right'],
        'look_around': False,
        'defeated': False,
        'biome': 'cave',
        'reward_coins': 500,
        'rank': 'medium',
    },
    # ROUGE_CAVE
    'sammy': {
        'name': 'Sammy',
        'dinos': {0: ('Rockull', 26), 1: ('Bullicorn', 27)},
        'dialog': {
            'default':  ["This cave is hotter than it looks!", "Let's see if your dinos can take the heat!"],
            'defeated': ["Phew... you cooled us right off."]
        },
        'directions': ['right'],
        'look_around': False,
        'defeated': False,
        'biome': 'cave',
        'reward_coins': 800,
        'rank': 'lowest',
    },
    'kendal': {
        'name': 'Kendal',
        'dinos': {0: ('Browler', 26), 1: ('Luna', 27)},
        'dialog': {
            'default':  ["My dinos know every ledge in this cave.", "Try and keep up!"],
            'defeated': ["You kept up just fine... nicely done."]
        },
        'directions': ['down'],
        'look_around': False,
        'defeated': False,
        'biome': 'cave',
        'reward_coins': 800,
        'rank': 'lowest',
    },
    # ROUTE3_4 (west, toward Cobalt Cave)
    'kate': {
        'name': 'Kate',
        'dinos': {0: ('Sharka', 19), 1: ('Rhysnow', 20)},
        'dialog': {
            'default':  ["The cold air off Lake Meridian keeps my dinos sharp!", "Let's battle!"],
            'defeated': ["Brr... I guess I need to toughen them up some more."]
        },
        'directions': ['down'],
        'look_around': True,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 450,
        'rank': 'lowest',
    },
    # ROUTE3_2
    'grayson': {
        'name': 'Grayson',
        'dinos': {0: ('Roxer', 19), 1: ('Frostle', 20)},
        'dialog': {
            'default':  ["My dinos are as tough as the rocks on this route!", "Think you can crack them?"],
            'defeated': ["Cracked... you hit harder than you look."]
        },
        'directions': ['left'],
        'look_around': True,
        'defeated': False,
        'biome': 'forest',
        'reward_coins': 450,
        'rank': 'lowest',
    },
}



DINODEX_DATA = {
    'Floravel':  {'number': 1,  'desc': "A plant-armored earth-type that's primary purpose is to help those around it. An aspiring warrior at heart."},
    'Palidian':   {'number': 2, 'desc': "A noble knight who guards the forest, known to be a defender of sacred land and be courageous in battle. A true guardian of the Lost Region, fabled in the towns mythology as a subservant palidan only to the ancients or the region."},
    'Volkit':     {'number': 3, 'desc': "A fierce cat with a molten core. Volkit is a fast and agile attacker who blazes in battle."},
    'Tygraflare':  {'number': 4, 'desc': "With heat equal to stars emitting from its giant paws, Tygraflare is sure to fire up the its opponents. Known to be fast in battle and apply pressure immediately to surprise the foe."},
    'Corlave':   {'number': 5,  'desc': "A small aquatic dino that dwells in shallow coastal waters. Its compact shell deflects glancing blows, making it tougher than it looks."},
    'Anemamace': {'number': 6,  'desc': "The oceans sturdiest protector. It wields spiked appendages that can pierce rock. Feared by the celestials that once attacked both land,sky and sea."},
    'Bullu':      {'number': 7, 'desc': "Its horn is still a soft nub, but it headbutts anything that moves to practice for the day it grows in."},
    'Bullicorn': {'number': 8,  'desc': "A bullish yet gentle creature with a unique horn on its head, loved by many in the farm areas."},
    'Voltzbee':   {'number': 9, 'desc': "This electric bee helps polinate the region lightning fast, locals say the charge it produces synthesizes with the solar panels nearby."},
    'Voltzqueen': {'number': 10, 'desc': "Ruler of the hive. A single buzz of its wings sends a surge through every Voltzbee for miles."},
    'Tsunami':    {'number': 11, 'desc': "A squishy little water blob that bounces along the shoreline. It soaks up so much water that it jiggles with every step."},
    'Tsukito':    {'number': 12, 'desc': "The water in its body has hardened into light crystals. Who would have ever expected it to be so rare."},
    'Teamtwood':  {'number': 13, 'desc': "A worker at heart, Teamtwood provides assitance to locals all year round with its love for the Earth."},
    'Forestwood': {'number': 14, 'desc': "After years of tending the land, moss and saplings have taken root across its sturdy bark."},
    'Creuw':     {'number': 15,  'desc': "A lightweight flier with hollow bones built for bursts of speed. Often sited in the plains of the region"},
    'Luna':      {'number': 16,  'desc': "Fused flying and dark energy grant it near-invisibility at night. Rarely seen twice by the same trainer."},
    'Pectura':    {'number': 17, 'desc': "A fiery owl that hunts by night, its ember-tipped wings leaving trails of sparks across the sky. Its blazing eyes can spot prey from miles away, and its cry is said to rekindle dying campfires."},
    'Browler':    {'number': 18, 'desc': "Its feathers burn like a living sunrise. It is rumored to be a long descendant of the solar celestial."},
    'Netaslam':  {'number': 19,  'desc': "The net dino, Netaslam yields a net while jumping and flying around with its net wings to catch prey in the open grass."},
    'Netyrant':  {'number': 20, 'desc': "Netyrant's wings have fully developed allowing it to soar the skies while hunting, becoming an apex predator."},
    'Chomper':    {'number': 21, 'desc': "An ancient platypus who still wanders the Lost Region, one of the original inhabitors to the land"},
    'Sortle':  {'number': 22, 'desc': "This turtle has a shell made of sand actively swirling like a tornado, similar to its counterpart Frostle."},
    'Frostle':    {'number': 23, 'desc': "This turtle's shell is crowned with jagged ice crystals, the frozen counterpart to Sortle's swirling sand shell."},
    'Prickly':    {'number': 24, 'desc': "A cheerful cactus dino covered in spines that are sharper than they look. Prickly thrives in dry, sun-baked soil."},
    'Cyflactus':  {'number': 25, 'desc': "A result of extensive solar panels surrounding the Region. This mutation turned its prickly spikes into scorching spikes made of flames."},
    'Ghoslink':   {'number': 26, 'desc': "A restless spirit that drifts through the Corn Maze after dark, dragging a rattling chain behind it and a vacuum. Farmers say the clinking of its links is the first sign a ghost is near."},
    'Prowscar':  {'number': 27,  'desc': "A scrappy dark-type that roams the regions corn fields. A bloodthirsty beast who is known to get stronger with each battle."},
    'Scarlust':   {'number': 28, 'desc': "Wreathed in violet flames that burn cold to the touch. It stalks its prey from the shadows, and its scars glow brighter with every battle it survives."},
    'Ghoulflame': {'number': 29, 'desc': "This Ghoul resides in the Episc Chateau in Elder Town, it's spirit likes to lurk around the area and play pranks. With fire and dark energy to use on foes."},
    'Ghoulmage':  {'number': 30, 'desc': "Its flames have burned cold and blue, and it pores over a spellbook of curses stolen from the Episc Chateau's library."},
    'Typhoonray': {'number': 31, 'desc': "A massive stingray that creates powerful winds with its torando like tail."},
    'Typhantom':  {'number': 32, 'desc': "Drifts through the ocean floor and glides inside a whirling column of sand like a phantom."},
    'Stormulus':  {'number': 33, 'desc': "A brooding thundercloud that drifts toward anything that hums with power. It feeds on static in the air and lashes out with forked lightning when disturbed."},
    'Tempestulos': {'number': 34, 'desc': "Its cloud has twisted into a howling funnel laced with lightning, and the sky darkens for miles wherever it touches down."},
    'Skolt':      {'number': 35, 'desc': "A quick, dual-tailed electric dino with a bold black-and-yellow coat that crackles with static voltages, its speed and power is formidable."},
    'Roxer':      {'number': 36, 'desc': "A sleek dino carved from stone, said to spar with boulders to keep its fists sharp."},
    'Rockull':    {'number': 37, 'desc': "A hulking rock golem that packs its boulder-like fists with crushing force. Rockull is slow to move but nearly impossible to knock down."},
    'Gartunis':   {'number': 38, 'desc': "It hides in murky shallows, its still-growing spines bristling at any shadow that passes overhead."},
    'Relucturen': {'number': 39, 'desc': "A spined serpent that coils through dark waters and caverns. Its jagged back can shred anything that tries to swallow it."},
    'Magnecrab':  {'number': 40, 'desc': "An underwater abomination, this crab has magnetic trident like claws which surge with electricity all while being native to the ocean."},
    'Tridacian':  {'number': 41, 'desc': "Its claws have fused into a crackling trident that it drives into the seabed to call down storms."},
    'Seasoo':     {'number': 42, 'desc': "A sea turtle dino with a small island of palms, sand, and coral thriving on its shell."},
    'Sharka':     {'number': 43, 'desc': "A young shark dino that patrols the shallows in small packs. Its teeth regrow constantly, and its fins will one day harden into the spikes of Sharktastrophe."},
    'Sharktastrophe':  {'number': 44, 'desc': "A vicious oceanic beast, with sharp spikes protruding as its main source of weaponry."},
    'Draxolotyl': {'number': 45, 'desc': "A dragon-like axolotl from the deepest lakes of the Lost Region. Its frilled gills glow as it regrows whatever it loses."},
    'Bouldava':   {'number': 46, 'desc': "The Molten Lava Rock dino, known to bathe in the magma at the base of the Megi Volcano."},
    'Volem':  {'number': 47, 'desc': "Its shell burst into a golem like body of boulders held together by flowing lava, and the smoke from its crown can be seen from across the region."},
    'Malmallow':  {'number': 48, 'desc': "A little marshmallow dino with a flame forever burning on its head. It carries a roasting stick everywhere it goes."},
    'Mallowking': {'number': 49, 'desc': "Crowned in fire. It wields a blazing staff and rules over every campfire in the region."},
    'Lavaleo':    {'number': 50, 'desc': "A magma frog who seeks to be ablazed. It lives in caves where the rock it walks on glows for hours after it passes."},
    'Laviathan':  {'number': 51, 'desc': "Its hide has cooled into jagged volcanic plates, and the twin vents on its shoulders erupt whenever it is angered."},
    'Rhysnow':    {'number': 52, 'desc': "A small rhino dino covered in snow, common in the mountainous winter terrain."},
    'Rhinecicle': {'number': 53, 'desc': "An ice and rock plated rhino dino that charges with a frozen horn. One of the oldest dinos in the region"},
    'Auraliz':    {'number': 54, 'desc': "A majestic aura surrounds this cold blooded lizard, it is said to freeze the water of any nearby source when it is near. "},
    'Auralizer':  {'number': 55, 'desc': "Its body has frozen into a mass of jagged ice spikes, and the air around it glitters with frost."},
    'Frynx':      {'number': 56, 'desc': "A shaggy lynx cub whose fur is tipped with frost. It pounces on prey from snowbanks without a sound."},
    'Crystalynx': {'number': 57, 'desc': "Ice crystals have grown through its mane like armor, and its breath freezes the air around it."},
    'Yetiwoo':    {'number': 58, 'desc': "A shaggy yeti that roams the snowy peaks. It packs snowballs in its huge fists and hurls them at anything that wanders into its territory."},
    'Scarecrux':  {'number': 59, 'desc': "At first just folk lore to the residents of Elder Town, this odd scarecrow has been scaring Creuws for years only to be put to rest by the great Luna watching over, it is said to only come alive at night..."},
    'Gourdecrux': {'number': 60, 'desc': "A fiery transformation of Scarecrux, its head consumed by a burning jack-o'-lantern. Legend says only a trainer who has proven themselves at the Region's gyms can awaken this form once known as the gatekeeper of the Elder Town Mansion."},
    'Vusion':    {'number': 61,  'desc': "A relentless dark-type predator that hunts in the shadows. Rare to find in the wild, its flickering energy aura can destabilize opponents before they even strike."},
    'Drafy':      {'number': 62, 'desc': "A little fossil dragon whose bones grew iridescent crystals while it slept underground. It has no wings yet, but it never stops leaping off ledges to try."},
    'Drafyton':   {'number': 63, 'desc': "A mysterious creature who once roamed and conquered both land and sky in the Lost Region, now a shell remains... This fossilized dragon was the ulitmate protector of the Lost Region when the celesetial conquest began eons ago."},
    'Cobaltion':  {'number': 64, 'desc': "A dino formed from crystallized cobalt ore, said to be found deep within Cobalt Cave where it rests in the darkness."},
    'Celestreeyl': {'number': 65, 'desc': "One of the celestials, holder of the Celestial Solar Shard. It is a guardian of light and life and its mission is to preserve both."},
    'Deimo':      {'number': 66, 'desc': "The lunar celestial, known in legend as the marionette of darkness. Eons ago it conquered the land by pulling every living thing on unseen strings."},
    'VY':         {'number': 67, 'desc': "The solar celestial, whose wings burn with the light of the sun itself. Legend says its flares grow fiercer whenever the balance of the region is threatened."},
    'Mayvoid':    {'number': 68, 'desc': "A raven of the void whose feathers swirl with starlight. Its call is said to be heard just before the lights go out."},
}

DINO_DATA = {
    'Floravel': {
        'stats': {'type': ['earth'], 'health': 70, 'attack': 90, 'defense': 100, 'speed': 60},
        'moves': {0: 'Vine Snare+', 1: 'Arise', 8: 'Boulder Smash', 13: 'Primal Rage', 17: 'Dread Thorn', 22: 'Synthesis', 27: 'Crusher', 31: 'Terraform', 35: 'Raging Pursuit', 39: 'Tree Spin', 44:'Crash Impact', 49: 'Leaf Ultima'},
        'evolve': {19: 'Palidian'}},
    'Palidian': {
        'stats': {'type': ['earth', 'rock'], 'health': 90, 'attack': 120, 'defense': 140, 'speed': 105},
        'moves': {0: 'Vine Snare+', 1: 'Arise', 8: 'Boulder Smash', 13: 'Primal Rage', 17: 'Dread Thorn', 22: 'Synthesis', 27: 'Crusher', 31: 'Terraform', 35: 'Raging Pursuit', 39: 'Tree Spin', 44:'Crash Impact', 49: 'Leaf Ultima'},
        'evolve': None},
    'Volkit': {
        'stats': {'type': ['magma'], 'health': 67, 'attack': 95, 'defense': 78, 'speed': 80},
        'moves': {0: 'Fireball+', 1: 'Arise', 6: 'Flash', 8: 'Rushdown', 13: 'Bitemark', 17: 'Flame Shatter', 22: 'Fear', 27: 'Scorched', 31: 'Raging Pursuit', 35: 'Lava Burst', 39: 'Magma Boost' , 44: 'Solar Flare', 49: 'Supernova'},
        'evolve': {19: 'Tygraflare'}},
    'Tygraflare': {
        'stats': {'type': ['magma'], 'health': 95, 'attack': 137, 'defense': 95, 'speed': 128},
        'moves': {0: 'Fireball+', 1: 'Arise', 6: 'Flash', 8: 'Rushdown', 13: 'Bitemark', 17: 'Flame Shatter', 22: 'Fear', 27: 'Scorched', 31: 'Raging Pursuit', 35: 'Lava Burst', 39: 'Magma Boost' , 44: 'Solar Flare', 49: 'Supernova'},
        'evolve': None},
    'Corlave': {
        'stats': {'type': ['aqua'], 'health': 100, 'attack': 80, 'defense': 90, 'speed':50},
        'moves': {0: 'Whirlpool+', 1: 'Arise', 8: 'Quick Slash', 13: 'Wave Dash',17: 'Venom Decay',  22: 'Hydro Enhancer', 27: 'Hurricane', 31: 'Ripping Impact', 35:'Rip Current', 39: 'Sword Slash', 44: 'Eternal Blue', 49: 'Spike Storm'},
        'evolve': {19: 'Anemamace'}},
    'Anemamace': {
        'stats': {'type': ['aqua','spike'], 'health': 140, 'attack': 115, 'defense': 120, 'speed':80},
        'moves': {0: 'Whirlpool+', 1: 'Arise', 8: 'Quick Slash', 13: 'Wave Dash',17: 'Venom Decay',  22: 'Hydro Enhancer', 27: 'Hurricane', 31: 'Ripping Impact', 35:'Rip Current', 39: 'Sword Slash', 44: 'Eternal Blue', 49: 'Spike Storm'},
        'evolve': None},
    'Bullu': {   # PLACEHOLDER stats/moves/evolve level
        'stats': {'type': ['spike'], 'health': 115, 'attack': 70, 'defense': 75, 'speed': 55},
        'moves': {0: 'Arise', 4: 'Horn Tackle', 8: 'Sand Kick', 11: 'Synthesis', 14: 'Boulder Smash', 18: 'Double Jab', 22: 'Iron Core', 28:'Momentum', 33: 'Tree Spin', 36: 'Ripping Impact', 40:'Crusher', 45:'Spike Storm'},
        'evolve': {14: 'Bullicorn'}},
    'Bullicorn': {
        'stats': {'type': ['spike'], 'health': 145, 'attack': 105, 'defense': 105, 'speed': 85},
        'moves': {0: 'Arise', 4: 'Horn Tackle', 8: 'Sand Kick', 11: 'Synthesis', 14: 'Boulder Smash', 18: 'Double Jab', 22: 'Iron Core', 28:'Momentum', 33: 'Tree Spin', 36: 'Ripping Impact', 40:'Crusher', 45:'Spike Storm'},
        'evolve': None},
    'Voltzbee': {
        'stats': {'type': ['lightning'], 'health': 77, 'attack': 84, 'defense': 55, 'speed': 101},
        'moves': {0: 'Shock', 4: 'Stinger Shock', 8: 'Air Strike', 14: 'Thunder Blitz',20: 'Prism Glare', 25: 'Conduit Surge', 28: 'Honey Z Launcher', 34: 'Lightning Bolt', 39:'Quantum Flux', 45: 'Volt Storm'},
        'evolve': {19: 'Voltzqueen'}},
    'Voltzqueen': {   # PLACEHOLDER stats/moves/evolve level
        'stats': {'type': ['lightning', 'ancient'], 'health': 96, 'attack': 118, 'defense': 94, 'speed': 142},
        'moves': {0: 'Shock', 4: 'Stinger Shock', 8: 'Air Strike', 14: 'Thunder Blitz',20: 'Prism Glare', 25: 'Conduit Surge', 28: 'Honey Z Launcher', 34: 'Lightning Bolt', 39:'Quantum Flux', 45: 'Volt Storm'},
        'evolve': None},
    'Tsunami': {   # PLACEHOLDER stats/moves/evolve level
        'stats': {'type': ['aqua'], 'health': 80, 'attack': 80, 'defense': 90, 'speed': 80},
        'moves': {0: 'Whirlpool', 1: 'Arise', 10: 'Wave Dash', 16: 'Hydro Enhancer', 21: 'Prism Glare', 26: 'Rip Current', 30: 'Aura Seize', 34: 'Hurricane',37:'Refraction', 41: 'Eternal Blue', 45: 'Spectral Overload', 49:'Hyperfrost'},
        'evolve': {19: 'Tsukito'}},
    'Tsukito': {   # PLACEHOLDER stats/moves
        'stats': {'type': ['aqua', 'light'], 'health': 100, 'attack': 111, 'defense': 131, 'speed': 107},
        'moves': {0: 'Whirlpool', 1: 'Arise', 10: 'Wave Dash', 16: 'Hydro Enhancer', 21: 'Prism Glare', 26: 'Rip Current', 30: 'Aura Seize', 34: 'Hurricane',37:'Refraction', 41: 'Eternal Blue', 45: 'Spectral Overload',49:'Hyperfrost'},
        'evolve': None},
    'Teamtwood': {
        'stats': {'type': ['earth'], 'health': 65, 'attack': 72, 'defense': 97, 'speed': 78},
        'moves': {0: 'Sand Kick', 4: 'Log Roll', 9: 'Synthesis', 14: 'Piercing Light', 18: 'Dread Thorn', 24: 'Floral Resonance', 29: 'Tree Spin', 35: 'Terraform', 40: 'Leaf Ultima'},
        'evolve': {16: 'Forestwood'}},
    'Forestwood': {   # PLACEHOLDER stats/moves/evolve level
        'stats': {'type': ['earth'], 'health': 94, 'attack': 98, 'defense': 144, 'speed': 107},
        'moves': {0: 'Sand Kick', 4: 'Log Roll', 9: 'Synthesis', 14: 'Piercing Light', 18: 'Dread Thorn', 24: 'Floral Resonance', 29: 'Tree Spin', 35: 'Terraform', 40: 'Leaf Ultima'},
        'evolve': None},
    'Creuw': {
        'stats': {'type': ['flying'], 'health': 80, 'attack': 75, 'defense': 60, 'speed':75},
        'moves': {0: 'Air Strike', 1: 'Arise', 5: 'Sand Kick', 10: 'Dark Energy', 14: 'Swift Sneak', 18: 'Fear', 22: 'Force Shift', 27: 'Velo Induction', 31: 'Turbo Booster', 35: 'Conduit Surge', 39: 'Wind Fracture', 44: 'Void Collapse', 49: 'Sky Scorch' },
        'evolve': {15: 'Luna'}},
    'Luna': {
        'stats': {'type': ['flying', 'dark'], 'health': 100, 'attack': 130, 'defense': 93, 'speed':127},
        'moves': {0: 'Air Strike', 1: 'Arise', 5: 'Sand Kick', 10: 'Dark Energy', 14: 'Swift Sneak', 18: 'Fear', 22: 'Force Shift', 27: 'Velo Induction', 31: 'Turbo Booster', 35: 'Conduit Surge', 39: 'Wind Fracture', 44: 'Void Collapse', 49: 'Sky Scorch' },
        'evolve': None},
    'Pectura': {
        'stats': {'type': ['magma', 'flying'], 'health': 70, 'attack': 80, 'defense': 75, 'speed': 65},
        'moves': {0: 'Fireball', 1: 'Air Strike', 5: 'Flash', 10: 'Swift Sneak', 14: 'Prism Glare', 18: 'Scorched', 22:'Flame Shatter', 27: 'Mach Speed', 31: 'Magma Boost', 35: 'Lava Burst' , 39: 'Wind Fracture', 44: 'Solar Flare', 49: 'Sky Scorch'},
        'evolve': {15: 'Browler'}},
    'Browler': {
        'stats': {'type': ['magma', 'flying'], 'health': 98, 'attack': 114, 'defense': 121, 'speed': 117},
        'moves': {0: 'Fireball', 1: 'Air Strike', 5: 'Flash', 10: 'Swift Sneak', 14: 'Prism Glare', 18: 'Scorched', 22:'Flame Shatter', 27: 'Mach Speed', 31: 'Magma Boost', 35: 'Lava Burst' , 39: 'Wind Fracture', 44: 'Solar Flare', 49: 'Sky Scorch'},
        'evolve': None},
    'Netaslam': {
        'stats': {'type': ['flying'], 'health': 100, 'attack': 90, 'defense': 70, 'speed': 80},
        'moves': {0: 'Air Strike', 1: 'Arise', 5: 'Fear', 10: 'Bitemark', 15: 'Lock Jaw', 20:'Velo Induction', 25: 'Soul Slash', 30: 'Ripping Impact', 34: 'Wind Fracture', 40:'Spike Storm', 47:'Sky Scorch'},
        'evolve': {22: 'Netyrant'}},
    'Netyrant': {
        'stats': {'type': ['flying', 'spike'], 'health': 112, 'attack': 139, 'defense': 83, 'speed': 122},
        'moves': {0: 'Air Strike', 1: 'Arise', 5: 'Fear', 10: 'Bitemark', 15: 'Lock Jaw', 20:'Velo Induction', 25: 'Soul Slash', 30: 'Ripping Impact', 34: 'Wind Fracture', 40:'Spike Storm', 47:'Sky Scorch'},
        'evolve': None},
    'Chomper': {
        'stats': {'type': ['ancient'], 'health': 125, 'attack': 119, 'defense': 112, 'speed': 92},
        'moves': {0: 'Bitemark', 1: 'Fear', 6: 'Fossil Break', 10: 'Synthesis', 15: 'Whirlpool', 20: 'Rushdown', 25: 'Power Fang', 29: 'Ancient Mend', 35: 'Dread Thorn', 41: 'Raging Pursuit', 46: 'Archaic Aura'},
        'evolve': None},
    'Sortle': {
        'stats': {'type': ['rock'], 'health': 120, 'attack': 110, 'defense': 140, 'speed': 60},
        'moves': {0: 'Dust Beam', 1: 'Arise', 8: 'Sand Kick', 13: 'Iron Core', 18: 'Venom Decay', 23: 'Boulder Smash', 28:'Sand Storm', 32: 'Hurricane', 36: 'Dust Devil', 42: 'Crusher', 48:'Crash Impact'},
        'evolve': None},
    'Frostle': {
        'stats': {'type': ['ice'], 'health': 121, 'attack': 118, 'defense': 97, 'speed': 94},
        'moves': {0: 'Snowfall', 1: 'Arise', 8: 'Sand Kick', 13: 'Frozen Aura', 18: 'Venom Decay', 23: 'Snowfall', 28: 'Hail Storm', 32: 'Piercing Light', 36: 'Freeze Blast', 42: 'Deep Freeze', 48: 'Hyperfrost'},
        'evolve': None},
    'Prickly': {
        'stats': {'type': ['earth','spike'], 'health': 91, 'attack': 99, 'defense': 89, 'speed': 60},
        'moves': {0: 'Arise', 1: 'Vine Snare', 7: 'Quick Slash', 13:'Poison Ivy', 17: 'Dread Thorn', 21:'Flame Shatter', 27: 'Tree Spin', 32: 'Synthesis', 38: 'Spike Storm', 44:'Solar Flare', 50: 'Leaf Ultima' },
        'evolve': {21: 'Cyflactus'}},
    'Cyflactus': {
        'stats': {'type': ['earth', 'magma'], 'health': 120, 'attack': 131, 'defense': 119, 'speed': 85},
        'moves': {0: 'Arise', 1: 'Vine Snare', 7: 'Quick Slash', 13:'Poison Ivy', 17: 'Dread Thorn', 21:'Flame Shatter', 27: 'Tree Spin', 32: 'Synthesis', 38: 'Spike Storm', 44:'Solar Flare', 50: 'Leaf Ultima' },
        'evolve': None},
    'Ghoslink': {
        'stats': {'type': ['dark'], 'health': 106, 'attack': 117, 'defense': 142, 'speed': 88},
        'moves': {0: 'Dark Energy', 1: 'Haunt', 9: 'Force Shift', 15: 'Chain Rip', 20: 'Binding Curse', 26: 'Velo Induction', 29: 'Distortion', 35: 'Soul Slash', 41: 'Void Collapse', 46: 'Leaf Ultima'},
        'evolve': None},
    'Prowscar': {
        'stats': {'type': ['dark'], 'health': 77, 'attack': 107, 'defense': 80, 'speed': 95},
        'moves': {0: 'Bitemark', 1: 'Fear', 7: 'Dark Energy', 13: 'Double Jab', 17: 'Rushdown', 22: 'Power Fang', 28: 'Shadow Veil', 32: 'Flame Shatter', 37: 'Soul Slash', 42: 'Ripping Impact', 46: 'Void Collapse', 50: 'Spike Storm'},
        'evolve': {25: 'Scarlust'}},
    'Scarlust': {
        'stats': {'type': ['dark', 'spike'], 'health': 97, 'attack': 140, 'defense': 108, 'speed': 115},
        'moves': {0: 'Bitemark', 1: 'Fear', 7: 'Dark Energy', 13: 'Double Jab', 17: 'Rushdown', 22: 'Power Fang', 28: 'Shadow Veil', 32: 'Flame Shatter', 37: 'Soul Slash', 42: 'Ripping Impact', 46: 'Void Collapse', 50: 'Spike Storm'},
        'evolve': None},
    'Ghoulflame': {
        'stats': {'type': ['dark', 'magma'], 'health': 96, 'attack': 83, 'defense': 76, 'speed': 102},
        'moves': {0: 'Fireball', 1: 'Fear', 9: 'Dark Energy', 13: 'Prism Glare', 18: 'Binding Curse', 22: 'Flame Shatter', 27: 'Shadow Veil', 30: 'Distortion', 35: 'Magma Boost', 38:'Haunt', 43: 'Meteor Fall', 47: 'Void Collapse', 50: 'Singularity', 54:'Supernova'},
        'evolve': {24: 'Ghoulmage'}},
    'Ghoulmage': {   # PLACEHOLDER stats/moves
        'stats': {'type': ['dark', 'magma'], 'health': 121, 'attack': 116, 'defense': 96, 'speed': 118},
        'moves': {0: 'Fireball', 1: 'Fear', 9: 'Dark Energy', 13: 'Prism Glare', 18: 'Binding Curse', 22: 'Flame Shatter', 27: 'Shadow Veil', 30: 'Distortion', 35: 'Magma Boost', 38:'Haunt', 43: 'Meteor Fall', 47: 'Void Collapse', 50: 'Singularity', 54:'Supernova'},
        'evolve': None},
    'Typhoonray': {
        'stats': {'type': ['aqua', 'flying'], 'health': 82, 'attack': 88, 'defense': 111, 'speed': 117},
        'moves': {0: 'Whirlpool', 1: 'Air Strike', 8: 'Swift Sneak', 13: 'Wave Dash', 17: 'Mach Speed', 20: 'Turbo Booster',23:'Sand Storm', 27: 'Hydro Enhancer', 30: 'Hurricane', 35:'Dust Devil', 40: 'Sky Scorch', 45: 'Eternal Blue'},
        'evolve': {27: 'Typhantom'}},
    'Typhantom': {   # PLACEHOLDER stats/moves/evolve level
        'stats': {'type': ['aqua', 'flying'], 'health': 93, 'attack': 112, 'defense': 123, 'speed': 129},
        'moves': {0: 'Whirlpool', 1: 'Air Strike', 8: 'Swift Sneak', 13: 'Wave Dash', 17: 'Mach Speed', 20: 'Turbo Booster',23:'Sand Storm', 27: 'Hydro Enhancer', 30: 'Hurricane', 35:'Dust Devil', 40: 'Sky Scorch', 45: 'Eternal Blue'},
        'evolve': None},
    'Stormulus': {
        'stats': {'type': ['lightning', 'flying'], 'health': 72, 'attack': 95, 'defense': 107, 'speed': 96},
        'moves': {0: 'Static Graze', 1: 'Air Strike', 5: 'Shock', 9: 'Thunder Blitz', 15: 'Swift Sneak', 21: 'Lightning Bolt', 26: 'Velo Induction', 31: 'Hurricane',35:'Hail Storm',  39: 'Wind Fracture', 44: 'Quantum Flux', 48: 'Volt Storm', 54: 'Sky Scorch'},
        'evolve': {32: 'Tempestulos'}},
    'Tempestulos': {   # PLACEHOLDER stats/moves/evolve level
        'stats': {'type': ['lightning', 'flying'], 'health': 95, 'attack': 115, 'defense': 127, 'speed': 115},
        'moves': {0: 'Static Graze', 1: 'Air Strike', 5: 'Shock', 9: 'Thunder Blitz', 15: 'Swift Sneak', 21: 'Lightning Bolt', 26: 'Velo Induction', 31: 'Hurricane',35:'Hail Storm',  39: 'Wind Fracture', 44: 'Quantum Flux', 48: 'Volt Storm', 54: 'Sky Scorch'},
        'evolve': None},
    'Skolt': {
        'stats': {'type': ['lightning'], 'health': 97, 'attack': 124, 'defense': 99, 'speed': 137},
        'moves': {0: 'Shock', 3: 'Bitemark', 7: 'Static Graze', 11: 'Fear', 16: 'Thunder Blitz', 22: 'Quick Slash', 27: 'Lightning Bolt', 32: 'Piercing Light', 36:'Quantum Flux', 40:'Spectral Overload', 46: 'Volt Storm'},
        'evolve': None},
    'Roxer': {
        'stats': {'type': ['rock'], 'health': 100, 'attack': 90, 'defense': 90, 'speed': 90},
        'moves': {0: 'Dust Beam', 4: 'Sand Kick', 8: 'Double Jab', 13: 'Boulder Smash', 19: 'Force Shift', 24: 'Momentum', 30: 'Iron Core', 34: 'Crusher',39: 'Sand Storm', 45:'Meteor Fall',50: 'Crash Impact'},
        'evolve': {25: 'Rockull'}},
    'Rockull': {
        'stats': {'type': ['rock'], 'health': 160, 'attack': 100, 'defense': 150, 'speed': 50},
        'moves': {0: 'Dust Beam', 4: 'Sand Kick', 8: 'Double Jab', 13: 'Boulder Smash', 19: 'Force Shift', 24: 'Momentum', 30: 'Iron Core', 34: 'Crusher',39: 'Sand Storm', 45:'Meteor Fall',50: 'Crash Impact'},
        'evolve': None},
    'Gartunis': {   # PLACEHOLDER stats/moves/evolve level
        'stats': {'type': ['aqua', 'dark'], 'health': 105, 'attack': 93, 'defense': 110, 'speed': 88},
        'moves': {0: 'Bitemark', 1: 'Fear', 6: 'Whirlpool', 12: 'Dark Energy',17: 'Venom Decay', 22: 'Shadow Veil', 28: 'Rip Current', 32:'Soul Slash', 37: 'Ripping Impact',43:'Hurricane',47:'Void Collapse',52:'Eternal Blue'},
        'evolve': {27: 'Relucturen'}},
    'Relucturen': {
        'stats': {'type': ['aqua', 'dark'], 'health': 98, 'attack': 121, 'defense': 128, 'speed': 110},
        'moves': {0: 'Bitemark', 1: 'Fear', 6: 'Whirlpool', 12: 'Dark Energy',17: 'Venom Decay', 22: 'Shadow Veil', 28: 'Rip Current', 32:'Soul Slash', 37: 'Ripping Impact',43:'Hurricane',47:'Void Collapse',52:'Eternal Blue'},
        'evolve': None},
    'Magnecrab': {
        'stats': {'type': ['aqua', 'lightning'], 'health': 120, 'attack': 75, 'defense': 102, 'speed': 85},
        'moves': {0: 'Whirlpool', 1: 'Arise', 8: 'Static Graze', 14: 'Shock',  20:'Lightning Bolt', 25: 'Hurricane', 31: 'Ripping Impact', 34: 'Conduit Surge', 37: 'Quantum Flux', 43: 'Eternal Blue', 47: 'Volt Storm'},
        'evolve': {28: 'Tridacian'}},
    'Tridacian': {   # PLACEHOLDER stats/moves/evolve level
        'stats': {'type': ['aqua', 'lightning'], 'health': 140, 'attack': 89, 'defense': 110, 'speed': 105},
        'moves': {0: 'Whirlpool', 1: 'Arise', 8: 'Static Graze', 14: 'Shock',  20:'Lightning Bolt', 25: 'Hurricane', 31: 'Ripping Impact', 34: 'Conduit Surge', 37: 'Quantum Flux', 43: 'Eternal Blue', 47: 'Volt Storm'},
        'evolve': None},
    'Seasoo': {
        'stats': {'type': ['aqua', 'earth'], 'health': 138, 'attack': 88, 'defense': 114, 'speed': 110},
        'moves': {0: 'Arise', 3: 'Whirlpool', 7: 'Vine Snare', 13: 'Synthesis', 19: 'Wave Dash', 25: 'Dread Thorn', 29: 'Deep Freeze', 34: 'Hurricane', 38:'Rip Current', 41: 'Hydro Enhancer', 46: 'Tree Spin', 51: 'Eternal Blue'},
        'evolve': None},
    'Sharka': {
        'stats': {'type': ['aqua'], 'health': 75, 'attack': 98, 'defense': 75, 'speed': 90},
        'moves': {0: 'Whirlpool', 1: 'Arise', 8: 'Bitemark', 15: 'Wave Dash', 18: 'Double Jab', 22:'Haunt', 28: 'Rip Current', 33: 'Ripping Impact', 37: 'Hurricane', 41: 'Soul Slash', 46: 'Eternal Blue', 50: 'Spike Storm'},
        'evolve': {21: 'Sharktastrophe'}},
    'Sharktastrophe': {
        'stats': {'type': ['aqua', 'spike'], 'health': 91, 'attack': 122, 'defense': 117, 'speed': 122},
        'moves': {0: 'Whirlpool', 1: 'Arise', 8: 'Bitemark', 15: 'Wave Dash', 18: 'Double Jab', 22:'Haunt', 28: 'Rip Current', 33: 'Ripping Impact', 37: 'Hurricane', 41: 'Soul Slash', 46: 'Eternal Blue', 50: 'Spike Storm'},
        'evolve': None},
    'Draxolotyl': {   # PLACEHOLDER stats/moves/evolve level
        'stats': {'type': ['aqua', 'ancient'], 'health': 150, 'attack': 95, 'defense': 92, 'speed': 123},
        'moves': {0: 'Whirlpool', 1: 'Ancient Zen', 6: 'Fossil Break', 12: 'Wave Dash', 18: 'Rushdown', 22: 'Ancient Mend', 27: 'Rip Current', 33: 'Primal Rage', 38: 'Raging Pursuit', 42:'Hydro Enhancer', 47: 'Eternal Blue', 55: 'Dragon Zenith'},
        'evolve': None},
    'Bouldava': {
        'stats': {'type': ['rock', 'magma'], 'health': 94, 'attack': 102, 'defense': 134, 'speed': 52},
        'moves': {0: "Fireball", 1: 'Sand Kick', 12: 'Boulder Smash', 17: 'Prism Glare',22: 'Scorched', 27: 'Crusher', 31: 'Iron Core' ,36: 'Lava Burst', 41: 'Meteor Fall', 44: 'Magma Boost', 49:'Crash Impact', 53: 'Solar Flare', 57: 'Supernova' },
        'evolve': {30: 'Volem'}},
    'Volem': {   # PLACEHOLDER stats/moves/evolve level
        'stats': {'type': ['rock', 'magma'], 'health': 104, 'attack': 125, 'defense': 165, 'speed': 62},
        'moves': {0: "Fireball", 1: 'Sand Kick', 12: 'Boulder Smash', 17: 'Prism Glare',22: 'Scorched', 27: 'Crusher', 31: 'Iron Core' ,36: 'Lava Burst', 41: 'Meteor Fall', 44: 'Magma Boost', 49:'Crash Impact', 53: 'Solar Flare', 57: 'Supernova' },
        'evolve': None},
    'Malmallow': {
        'stats': {'type': ['magma', 'spike'], 'health': 100, 'attack': 105, 'defense': 115, 'speed': 85},
        'moves': {0: 'Fireball', 1: 'Arise', 5: 'Flash', 9: 'Quick Slash', 13: 'Flame Shatter', 18: 'Double Jab', 24: 'Rushdown', 31:'Sword Slash', 35: 'Raging Pursuit', 38: 'Magma Boost', 42: 'Solar Flare', 47:'Spike Storm'},
        'evolve': {31: 'Mallowking'}},
    'Mallowking': {
        'stats': {'type': ['magma', 'spike'], 'health': 110, 'attack': 117, 'defense': 133, 'speed': 100},
        'moves': {0: 'Fireball', 1: 'Arise', 5: 'Flash', 9: 'Quick Slash', 13: 'Flame Shatter', 18: 'Double Jab', 24: 'Rushdown', 31:'Sword Slash', 35: 'Raging Pursuit', 38: 'Magma Boost', 42: 'Solar Flare', 47:'Spike Storm'},
        'evolve': None},
    'Lavaleo': {
        'stats': {'type': ['magma'], 'health': 81, 'attack': 110, 'defense': 94, 'speed': 102},
        'moves': {0: 'Fireball', 1: 'Dust Beam', 5: 'Sand Kick', 13: 'Prism Glare', 17: 'Flame Shatter', 21: 'Venom Decay', 25:'Scorched', 30: 'Lava Burst', 35: 'Iron Core', 38: 'Crusher', 43: 'Solar Flare', 47: 'Magma Boost', 53: 'Spectral Overload'},
        'evolve': {29: 'Laviathan'}},
    'Laviathan': {   # PLACEHOLDER stats/moves
        'stats': {'type': ['magma'], 'health': 98, 'attack': 128, 'defense': 116, 'speed': 112},
        'moves': {0: 'Fireball', 1: 'Dust Beam', 5: 'Sand Kick', 13: 'Prism Glare', 17: 'Flame Shatter', 21: 'Venom Decay', 25:'Scorched', 30: 'Lava Burst', 35: 'Iron Core', 38: 'Crusher', 43: 'Solar Flare', 47: 'Magma Boost', 53: 'Spectral Overload'},
        'evolve': None},
    'Rhysnow': {
        'stats': {'type': ['ice'], 'health': 90, 'attack': 98, 'defense': 112, 'speed': 55},
        'moves': {0: 'Arise', 4: 'Fossil Break', 10: 'Snowfall', 15: 'Boulder Smash',  19: 'Hail Storm', 24: 'Primal Rage', 28: 'Deep Freeze', 33: 'Frozen Aura',37: 'Momentum', 42: 'Hyperfrost', 46:'Archaic Aura', 51: 'Crash Impact'},
        'evolve': {25: 'Rhinecicle'}},
    'Rhinecicle': {
        'stats': {'type': ['ice', 'rock'], 'health': 110, 'attack': 120, 'defense': 145, 'speed': 80},
        'moves': {0: 'Arise', 4: 'Fossil Break', 10: 'Snowfall', 15: 'Boulder Smash',  19: 'Hail Storm', 24: 'Primal Rage', 28: 'Deep Freeze', 33: 'Frozen Aura',37: 'Momentum', 42: 'Hyperfrost', 46:'Archaic Aura', 51: 'Crash Impact'},
        'evolve': None},
    'Auraliz': {
        'stats': {'type': ['ice', 'aqua'], 'health': 83, 'attack': 109, 'defense': 97, 'speed': 103},
        'moves': {0: 'Whirlpool', 1: 'Arise', 8: 'Snowfall', 15: 'Venom Decay', 18: 'Frozen Aura', 23: 'Freeze Blast', 27: 'Power Fang',32: 'Hail Storm',37: 'Deep Freeze', 41: 'Hyperfrost', 46:'Eternal Blue'},
        'evolve': {29: 'Auralizer'}},
    'Auralizer': {   # PLACEHOLDER stats/moves/evolve level
        'stats': {'type': ['ice', 'aqua'], 'health': 92, 'attack': 126, 'defense': 117, 'speed': 118},
        'moves': {0: 'Whirlpool', 1: 'Arise', 8: 'Snowfall', 15: 'Venom Decay', 18: 'Frozen Aura', 23: 'Freeze Blast', 27: 'Power Fang',32: 'Hail Storm',37: 'Deep Freeze', 41: 'Hyperfrost', 46:'Eternal Blue'},
        'evolve': None},
    'Frynx': {
        'stats': {'type': ['ice'], 'health': 88, 'attack': 111, 'defense': 107, 'speed': 101},
        'moves': {0: 'Bitemark', 1: 'Arise', 9: 'Snowfall', 15: 'Quick Slash', 19: 'Hail Storm', 24: 'Power Fang', 28: 'Deep Freeze', 33: 'Ripping Impact', 37: 'Frozen Aura', 42:'Raging Pursuit', 47: 'Hyperfrost', 53: 'Spike Storm'},
        'evolve': {32: 'Crystalynx'}},
    'Crystalynx': {
        'stats': {'type': ['ice', 'spike'], 'health': 90, 'attack': 134, 'defense': 125, 'speed': 110},
        'moves': {0: 'Bitemark', 1: 'Arise', 9: 'Snowfall', 15: 'Quick Slash', 19: 'Hail Storm', 24: 'Power Fang', 28: 'Deep Freeze', 33: 'Ripping Impact', 37: 'Frozen Aura', 42:'Raging Pursuit', 47: 'Hyperfrost', 53: 'Spike Storm'},
        'evolve': None},
    'Yetiwoo': {   # PLACEHOLDER stats/moves
        'stats': {'type': ['ice'], 'health': 160, 'attack': 105, 'defense': 120, 'speed': 70},
        'moves': {0: 'Snowfall', 1: 'Ancient Zen', 14: 'Force Shift', 20: 'Hail Storm', 23:'Primal Rage', 27: 'Freeze Blast', 32: 'Raging Pursuit', 38: 'Deep Freeze',43:'Frozen Aura', 48: 'Hyperfrost'},
        'evolve': None},
    'Scarecrux': {
        'stats': {'type': ['dark', 'earth'], 'health': 115, 'attack': 131, 'defense': 124, 'speed': 88},
        'moves': {0: 'Dark Energy', 1: 'Fear', 9: 'Vine Snare', 15: 'Thunder Blitz', 19: 'Force Shift',21:'Haunt', 25: 'Dread Thorn', 28: 'Distortion', 33: 'Soul Slash', 38: 'Void Collapse', 45: 'Leaf Ultima'},
        'evolve': None},
    'Gourdecrux': {
        'stats': {'type': ['dark', 'magma'], 'health': 106, 'attack': 141, 'defense': 98, 'speed': 113},
        'moves': {0: 'Dark Energy', 1: 'Fear', 9: 'Fireball', 15: 'Thunder Blitz', 19: 'Force Shift',21:'Binding Curse', 25: 'Lava Burst', 28: 'Distortion', 33: 'Chain Rip', 38: 'Void Collapse', 45: 'Solar Flare'},
        'evolve': None},
    'Vusion': {
        'stats': {'type': ['dark'], 'health': 100, 'attack': 155, 'defense': 90, 'speed': 125},
        'moves': {0: 'Dark Energy', 1: 'Flash', 9: 'Fireball', 14: 'Force Shift', 18: 'Thunder Blitz', 21: 'Binding Curse', 26:'Flame Shatter',  30: 'Shadow Veil', 34: 'Distortion', 38: 'Temporal Pincer', 41: 'Void Collapse', 44: 'Spectral Overload', 48: 'Ultra Violet', 53:'Singularity'},
        'evolve': None},
    'Drafy': {   # PLACEHOLDER stats/moves/evolve level
        'stats': {'type': ['ancient'], 'health': 85, 'attack': 125, 'defense': 100, 'speed': 95},
        'moves': {0: 'Fossil Break', 1: 'Ancient Zen', 8: 'Quick Slash', 12: 'Fireball', 15: 'Rushdown', 20: 'Mach Speed', 24: 'Primal Rage', 27: 'Velo Induction', 32: 'Flame Shatter', 37: 'Raging Pursuit', 40: 'Crusher', 44: 'Archaic Aura', 48: 'Meteor Fall', 52: 'Sky Scorch', 55: 'Dragon Zenith'},
        'evolve': {36: 'Drafyton'}},
    'Drafyton': {
        'stats': {'type': ['ancient', 'flying'], 'health': 100, 'attack': 155, 'defense': 125, 'speed': 120},
        'moves': {0: 'Fossil Break', 1: 'Ancient Zen', 8: 'Quick Slash', 12: 'Fireball', 15: 'Rushdown', 20: 'Mach Speed', 24: 'Primal Rage', 27: 'Velo Induction', 32: 'Flame Shatter', 37: 'Raging Pursuit', 40: 'Crusher', 44: 'Archaic Aura', 48: 'Meteor Fall', 52: 'Sky Scorch', 55: 'Dragon Zenith'},
        'evolve': None},
    'Cobaltion': {
        'stats': {'type': ['rock', 'spike'], 'health': 140, 'attack': 130, 'defense': 140, 'speed': 80},
        'moves': {0: 'Arise', 4: 'Dust Beam',13:'Double Jab', 18: 'Boulder Smash', 24: 'Sand Storm', 30: 'Sword Slash', 34: 'Iron Core', 38: 'Crusher',  42: 'Meteor Fall', 46: 'Spike Storm'},
        'evolve': None},
    'Celestreeyl': {
        'stats': {'type': ['earth', 'light'], 'health': 109, 'attack': 139, 'defense': 109, 'speed': 129},
        'moves': {0: 'Arise', 4: 'Vine Snare', 9: 'Prism Glare', 15: 'Dread Thorn', 18: 'Terraform', 22: 'Piercing Light', 27: 'Synthesis', 32:'Aura Seize', 35: 'Refraction', 39: 'Tree Spin', 44: 'Temporal Pincer',48: 'Spectral Overload', 51: 'Gamma Wave', 55: 'Leaf Ultima'},
        'evolve': None},
    'Deimo': {
        'stats': {'type': ['dark', 'ancient'], 'health': 115, 'attack': 130, 'defense': 140, 'speed': 135},
        'moves': {0: 'Dark Energy', 1: 'Fossil Break', 8: 'Fear', 17: 'Shadow Veil', 20: 'Haunt', 24: 'Binding Curse', 27: 'Primal Rage', 31: 'Wind Fracture', 35: 'Ancient Mend', 39: 'Void Collapse',45:'Singularity', 50: 'Dragon Zenith', 55: 'Eternal Darkness'},
        'evolve': None},
    'VY': {
        'stats': {'type': ['light', 'magma'], 'health': 110, 'attack': 155, 'defense': 105, 'speed': 150},
        'moves': {0: 'Prism Glare', 1: 'Air Strike', 8: 'Fireball', 17: 'Piercing Light', 20: 'Refraction', 24: 'Mach Speed', 27: 'Flame Shatter', 31: 'Solar Flare', 35:'Aura Seize', 39: 'Spectral Overload', 41: 'Gamma Wave',45:'Supernova', 50: 'Ultra Violet', 52: 'Sky Scorch', 55: 'Infinite Light'},
        'evolve': None},
    'Mayvoid': {
        'stats': {'type': ['light', 'dark'], 'health': 125, 'attack': 140, 'defense': 132, 'speed': 123},
        'moves': {0: 'Air Strike', 1: 'Dark Energy', 5: 'Fear', 9: 'Swift Sneak', 17: 'Prism Glare', 22: 'Wind Fracture',26:'Shadow Veil', 30: 'Piercing Light', 35: 'Void Collapse', 38: 'Spectral Overload', 42: 'Ultra Violet', 50:'Singularity', 55: 'Sky Scorch'},
        'evolve': None},
}


# ── Gym rematches ───────────────────────────────────────────────────────
# Unlocked by beating Sam (story flag 'gym_rematches_unlocked'), and must be
# done in order: Skyy -> Log -> Sam. While a gym's rematch is active its
# leader and trainers battle as TRAINER_DATA['<id>_rematch'] (see
# Game._trainer_key); beating the leader sets that gym's 'flag'.
GYM_REMATCHES = [
    {'world': 'GYM1.tmx', 'leader': 'skyy', 'guards': ('gym_trainer_a', 'gym_trainer_b'),
     'flag': 'gym1_rematch_defeated'},
    {'world': 'GYM2.tmx', 'leader': 'log',
     'guards': ('gym2_trainer_a', 'gym2_trainer_b', 'gym2_trainer_c', 'gym2_trainer_d'),
     'flag': 'gym2_rematch_defeated'},
    {'world': 'GYM3.tmx', 'leader': 'sam', 'guards': ('gym3_trainer_a', 'gym3_trainer_b'),
     'flag': 'gym3_rematch_defeated'},
]
GYM_GUARD_REMATCH_GAP = 4   # gym trainers rematch this many levels below the leader's ace

TRAINER_DATA['skyy_rematch'] = {
    **TRAINER_DATA['skyy'],
    'dinos': {0: ('Typhantom', 29), 1: ('Browler', 30), 2: ('Netyrant', 31), 3: ('Luna', 32)},    'dialog': {
        'default': ["Jet! Sam told me you'd be coming back around.",
                    "My team has grown a lot since our last battle. Let's see how far you've flown!"],
        'defeated': ["You've soared even higher than I imagined...",
                     "Log's been training hard too. Go show him what you've got!"],
    },
    'reward_coins': 2500,
    'rank': 'medium',   # the first Skyy fight is 'lowest'; the rematch stays a real gym fight
}
TRAINER_DATA['log_rematch'] = {
    **TRAINER_DATA['log'],
    'dinos': {0: ('Palidian', 33), 1: ('Forestwood', 33), 2: ('Scarecrux', 34), 3: ('Cyflactus', 34)},
    'dialog': {
        'default': ["Heard you already took down Skyy again!",
                    "The earth has been shifting, Jet. My dinos are stronger than ever. Let's go!"],
        'defeated': ["Hah! Solid as bedrock, you are.",
                     "Sam's waiting for you at the Aqua Gym. Don't keep the tides waiting!"],
    },
    'reward_coins': 2800,
}
TRAINER_DATA['sam_rematch'] = {
    **TRAINER_DATA['sam'],
    'dinos': {0: ('Anemamace', 35), 1: ('Sharktastrophe', 35), 2: ('Tridacian', 36),
              3: ('Seasoo', 36), 4: ('Typhantom', 37)},
    'dialog': {
        'default': ["You made it through Skyy and Log again? I knew it!",
                    "No holding back this time. Let's make some waves!"],
        'defeated': ["What a ride... you're the real deal, Jet.",
                     "All three of us, twice over. Nobody's done that before!"],
    },
    'reward_coins': 3200,
}


def evolve_for_level(name, level):
    """The furthest form of `name` a dino at `level` would have evolved into."""
    for _ in range(5):   # guard against a bad (cyclic) evolve table
        evo = DINO_DATA.get(name, {}).get('evolve') or {}
        reached = [(lv, nxt) for lv, nxt in evo.items() if lv <= level]
        if not reached:
            break
        name = min(reached)[1]
    return name


# Gym trainers rematch with their same dinos, evolved where they can,
# GYM_GUARD_REMATCH_GAP levels below the leader's ace (highest level).
for _g in GYM_REMATCHES:
    _ace = max(lv for _, lv in TRAINER_DATA[_g['leader'] + '_rematch']['dinos'].values())
    _lvl = _ace - GYM_GUARD_REMATCH_GAP
    for _gid in _g['guards']:
        _base = TRAINER_DATA[_gid]
        TRAINER_DATA[_gid + '_rematch'] = {
            **_base,
            'dinos': {k: (evolve_for_level(n, _lvl), _lvl) for k, (n, _) in _base['dinos'].items()},
            'reward_coins': _base.get('reward_coins', 0) * 2,
        }


TYPE_DATA = {
    'aqua': {
        'super_eff': ['magma', 'rock'],
        'weak_eff': ['aqua', 'earth', 'ice', 'ancient'],
        'resist': ['aqua', 'magma'],
        'weak_to': ['earth', 'lightning'],
        'color': config.AQUA
    },
    'magma': {
        'super_eff': ['earth', 'ice'],
        'weak_eff': ['aqua', 'magma', 'rock', 'ancient'],
        'resist': ['magma', 'earth', 'dark', 'ice'],
        'weak_to': ['aqua', 'rock'],
        'color': config.MAGMA
    },
    'earth': {
        'super_eff': ['aqua', 'rock', 'lightning'],
        'weak_eff': ['magma', 'earth', 'flying', 'ancient'],
        'resist': ['aqua', 'earth', 'light', 'lightning'],
        'weak_to': ['magma', 'spike', 'flying', 'ice'],
        'color': config.EARTH
    },
    'dark': {
        'super_eff': ['light', 'spike'],
        'weak_eff': ['magma', 'dark'],
        'resist': ['dark', 'spike', 'lightning'],
        'weak_to': ['light', 'ancient'],
        'color': config.DARK
    },
    'light': {
        'super_eff': ['dark', 'spike'],
        'weak_eff': ['earth', 'light'],
        'resist': ['light', 'spike', 'lightning'],
        'weak_to': ['dark', 'ancient'],
        'color': config.SOFT_WHITE
    },
    'spike': {
        'super_eff': ['earth', 'rock', 'ancient'],
        'weak_eff': ['dark', 'light', 'flying'],
        'resist': ['rock', 'ancient'],
        'weak_to': ['dark', 'light', 'flying'],
        'color': config.SPIKE
    },
    'flying': {
        'super_eff': ['earth', 'spike'],
        'weak_eff': ['rock', 'lightning'],
        'resist': ['earth', 'spike'],
        'weak_to': ['rock', 'lightning', 'ice'],
        'color': config.FLYING
    },
    'rock': {
        'super_eff': ['magma', 'flying', 'ice'],
        'weak_eff': ['spike'],
        'resist': ['magma', 'flying', 'ancient'],
        'weak_to': ['aqua', 'earth', 'spike'],
        'color': config.ROCK
    },
    'lightning': {
        'super_eff': ['aqua', 'flying'],
        'weak_eff': ['dark', 'light', 'earth', 'lightning', 'ancient'],
        'resist': ['flying', 'lightning'],
        'weak_to': ['earth'],
        'color': config.LIGHTNING
    },
    'ice': {
        'super_eff': ['earth', 'flying', 'ancient'],
        'weak_eff': ['magma', 'ice'],
        'resist': ['aqua', 'ice'],
        'weak_to': ['magma', 'rock'],
        'color': config.ICE
    },
    'ancient': {
        'super_eff': ['dark', 'light', 'ancient'],
        'weak_eff': ['spike', 'rock'],
        'resist': ['aqua', 'magma', 'earth', 'lightning'],
        'weak_to': ['spike', 'ice', 'ancient'],
        'color': config.ANCIENT
    }
}

#electric,rock,flying,ancient,ice


TYPE_CHART_VAL = {
    'aqua': {'aqua': 5, 'magma': 20, 'earth': 5, 'flying': 10, 'dark': 10 , 'light': 10, 'spike': 10, 'rock': 20, 'lightning': 10, 'ice': 5  , 'ancient': 5},
    'magma': {'aqua': 5, 'magma': 5, 'earth': 20, 'flying': 10, 'dark': 10 , 'light': 10, 'spike': 10, 'rock': 5, 'lightning': 10, 'ice': 20, 'ancient': 5},
    'earth': {'aqua': 20, 'magma': 5, 'earth': 5, 'flying': 5, 'dark': 10 , 'light': 10, 'spike': 10, 'rock': 20, 'lightning': 20, 'ice': 10,'ancient': 5},
    'flying': {'aqua': 10, 'magma': 10, 'earth': 20, 'flying': 10, 'dark': 10 , 'light': 10, 'spike': 20, 'rock': 5, 'lightning': 5, 'ice': 10,'ancient': 10},
    'dark': {'aqua': 10, 'magma': 5, 'earth': 10, 'flying': 10, 'dark': 5 , 'light': 20, 'spike': 20, 'rock': 10, 'lightning': 10, 'ice': 10,'ancient': 10},
    'light': {'aqua': 10, 'magma': 10, 'earth': 5, 'flying': 10, 'dark': 20 , 'light': 5, 'spike': 20, 'rock': 10, 'lightning': 10, 'ice': 10,'ancient': 10},
    'spike': {'aqua': 10, 'magma': 10, 'earth': 20, 'flying': 5, 'dark': 5 , 'light': 5, 'spike': 10, 'rock': 20, 'lightning': 10, 'ice': 10,'ancient': 20},
    'rock': {'aqua': 10, 'magma': 20, 'earth': 10, 'flying': 20, 'dark': 10 , 'light': 10, 'spike': 5, 'rock': 10, 'lightning': 10, 'ice': 20,'ancient': 10},
    'lightning': {'aqua': 20, 'magma': 10, 'earth': 5, 'flying': 20, 'dark': 10 , 'light': 5, 'spike': 10, 'rock': 10, 'lightning': 5, 'ice': 10,'ancient': 5},
    'ice': {'aqua': 10, 'magma': 5, 'earth': 20, 'flying': 20, 'dark': 10 , 'light': 10, 'spike': 10, 'rock': 10, 'lightning': 10, 'ice': 5,'ancient': 20},
    'ancient': {'aqua': 10, 'magma': 10, 'earth': 10, 'flying': 10, 'dark': 20 , 'light': 20, 'spike': 5, 'rock': 5, 'lightning': 10, 'ice': 10,'ancient': 20},

}





MOVE_DATA = {
    #AQUA MOVES
    'Whirlpool': {'target': 'opponent', 'damage': 30, 'accuracy': 100, 'ability': None, 'type': 'aqua'},
    'Whirlpool+': {'target': 'opponent', 'damage': 40, 'accuracy': 100, 'ability': None, 'type': 'aqua'},

    'Hurricane': {'target': 'opponent', 'damage': 65, 'accuracy': 100, 'ability': None, 'type': 'aqua'},
    'Hydro Enhancer': {'target': 'self', 'damage': 0, 'accuracy': 100, 'type': 'aqua', 'priority': 1,
                       'ability': {'kind': 'field', 'effect': 'type_power', 'boost_type': 'aqua', 'multiplier': 1.5, 'duration': 4, 'chance': 100}},
    'Eternal Blue': {'target': 'opponent', 'damage': 80, 'accuracy': 100, 'ability': None, 'type': 'aqua'},

    'Wave Dash':   {'target': 'opponent', 'damage': 45, 'accuracy': 95, 'type': 'aqua', 'priority':1,
                    'ability': {'kind': 'stat_boost', 'stat': 'speed', 'stages': 1, 'target': 'self', 'chance': 80}},
    # Hits now, then the current surges back in at the end of the next turn for a second hit
    'Rip Current': {'target': 'opponent', 'damage': 50, 'accuracy': 95, 'type': 'aqua',
                    'ability': {'kind': 'return_hit', 'move': 'Rip Current', 'power': 50, 'chance': 100,
                                'apply_msg': "The Rip Current dragged {name} under... it'll surge back!",
                                'return_msg': "The Rip Current surged back in and crashed into {name}!",
                                'linger_msg': "The Rip Current is still circling... it's headed for {name}!",
                                'badge': 'CURRENT'}},
    #MAGMA MOVES
    'Fireball': {'target': 'opponent', 'damage': 30, 'accuracy': 100, 'ability': None, 'type': 'magma'},
    'Fireball+': {'target': 'opponent', 'damage': 40, 'accuracy': 100, 'ability': None, 'type': 'magma'},
    'Lava Burst': {'target': 'opponent', 'damage': 65, 'accuracy': 100, 'ability': None, 'type': 'magma'},
    'Solar Flare': {'target': 'opponent', 'damage': 80, 'accuracy': 100, 'ability': None, 'type': 'magma'},
    'Supernova': {'target': 'opponent', 'damage': 100, 'accuracy': 90, 'ability': None, 'type': 'magma','pierces_defend': True},

    'Flame Shatter':   {'target': 'opponent', 'damage': 55, 'accuracy': 95, 'type': 'magma',
                    'ability': {'kind': 'stat_boost', 'stat': 'attack', 'stages': -1, 'target': 'opponent', 'chance': 100}},
    'Magma Boost':  {'target': 'self',     'damage': 0,  'accuracy': 100, 'type': 'magma', 'priority':1,
                     'ability': {'kind': 'field', 'effect': 'type_power', 'boost_type': 'magma', 'multiplier': 1.5, 'duration': 4, 'chance': 100}},


    # Magma Hail
    'Scorched': {'target': 'opponent', 'damage': 25, 'accuracy': 95, 'type': 'magma',
                      'ability': {'kind': 'dot', 'damage_flat': 8, 'turns': 3, 'chance': 100,
                                  'tick_msg': 'scorched by the ashes',
                                  'apply_msg': 'Ashes have scorched {name}!',
                                  'clear_msg': 'The burn on {name} cooled off!',
                                  'linger_msg': 'The scorching ashes linger and settle on {name}!',
                                  'badge': 'SCORCH'}},
    #EARTH MOVES
    'Log Roll': {'target': 'opponent', 'damage': 20, 'accuracy': 100, 'ability': None, 'type': 'earth'},
    'Vine Snare': {'target': 'opponent', 'damage': 30, 'accuracy': 100, 'ability': None, 'type': 'earth'},
   'Vine Snare+': {'target': 'opponent', 'damage': 40, 'accuracy': 100, 'ability': None, 'type': 'earth'},
    'Dread Thorn': {'target': 'opponent', 'damage': 60, 'accuracy': 100, 'type': 'earth',
                    'ability': {'kind': 'drain', 'percent': 25, 'chance': 100}},   # lifesteal: heals 25% of the user's max HP on a hit
    'Tree Spin': {'target': 'opponent', 'damage': 70, 'accuracy': 100, 'ability': None, 'type': 'earth'},
    'Leaf Ultima': {'target': 'opponent', 'damage': 80, 'accuracy': 100, 'ability': None, 'type': 'earth'},


    
    'Poison Ivy':   {'target': 'opponent', 'damage': 45, 'accuracy': 100, 'type': 'earth',
                    'ability': {'kind': 'stat_boost', 'stat': 'defense', 'stages': -1, 'target': 'opponent', 'chance': 95}},
    'Synthesis':   {'target': 'self', 'damage': 0, 'accuracy': 100, 'type': 'earth',
                    'ability': {'kind': 'stat_boost', 'stat': 'defense', 'stages': 2, 'target': 'self', 'chance': 100}},
    'Terraform':  {'target': 'self',     'damage': 0,  'accuracy': 100, 'type': 'earth',
                     'ability': {'kind': 'field', 'effect': 'type_power', 'boost_type': 'earth', 'multiplier': 1.5, 'duration': 4, 'chance': 100}},
    'Floral Resonance': {'target': 'self', 'damage': 0, 'accuracy': 100, 'type': 'earth',
                     'ability': {'kind': 'heal', 'percent': 50, 'chance': 100}},
    #FLYING MOVES
    'Swift Sneak': {'target': 'opponent', 'damage': 40, 'accuracy': 95, 'ability': None, 'type': 'flying', 'priority': 1},
    'Air Strike': {'target': 'opponent', 'damage': 30, 'accuracy': 100, 'ability': None, 'type': 'flying'},
    'Mach Speed': {'target': 'opponent', 'damage': 65, 'accuracy': 100, 'ability': None, 'type': 'flying'},


    'Velo Induction':   {'target': 'opponent', 'damage': 65, 'accuracy': 95, 'type': 'flying',
                    'ability': {'kind': 'stat_boost', 'stat': 'defense', 'stages': 1, 'target': 'self', 'chance': 90}},

    'Wind Fracture': {'target': 'opponent', 'damage': 80, 'accuracy': 100, 'ability': None, 'type': 'flying','pierces_defend': True},

    'Turbo Booster':   {'target': 'self', 'damage': 0, 'accuracy': 95, 'type': 'flying', 'priority':1,
                    'ability': {'kind': 'stat_boost', 'stat': 'speed', 'stages': 2, 'target': 'self', 'chance': 100}},
    'Sky Scorch':   {'target': 'opponent', 'damage': 105, 'accuracy': 90, 'type': 'flying',
                    'ability': {'kind': 'stat_boost', 'stat': 'defense', 'stages': -2, 'target': 'self', 'chance': 100}},
    #SPIKE MOVES
    'Lock Jaw': {'target': 'opponent', 'damage': 45, 'accuracy': 90, 'type': 'spike', 'priority':1,
                 'ability': {'kind': 'stat_boost', 'stat': 'speed', 'stages': -2, 'target': 'opponent', 'chance': 100}},
    'Horn Tackle': {'target': 'opponent', 'damage': 20, 'accuracy': 100, 'ability': None, 'type': 'spike'},
    'Double Jab': {'target': 'opponent', 'damage': 45, 'accuracy': 100, 'ability': None, 'type': 'spike'},
    'Ripping Impact': {'target': 'opponent', 'damage': 60, 'accuracy': 95, 'ability': None, 'type': 'spike', 'pierces_defend': True},
    'Power Fang': {'target': 'opponent', 'damage': 50, 'accuracy': 100, 'ability': None, 'type': 'spike'},
    'Sword Slash': {'target': 'opponent', 'damage': 70, 'accuracy': 100, 'ability': None, 'type': 'spike'},
    'Quick Slash': {'target': 'opponent', 'damage': 40, 'accuracy': 95, 'ability': None, 'type': 'spike', 'priority': 1},

    'Spike Storm': {'target': 'opponent', 'damage': 100, 'accuracy': 95, 'type': 'spike',
                    'ability': {'kind': 'recoil', 'damage_flat': 15, 'chance': 100}},

    #ROCK MOVES
    'Dust Beam': {'target': 'opponent', 'damage': 20, 'accuracy': 100, 'ability': None, 'type': 'rock'},
    'Chain Rip': {'target': 'opponent', 'damage': 50, 'accuracy': 100, 'ability': None, 'type': 'rock'},

    'Boulder Smash': {'target': 'opponent', 'damage': 40, 'accuracy': 100, 'ability': None, 'type': 'rock'},
    'Crusher': {'target': 'opponent', 'damage': 60, 'accuracy': 100, 'ability': None, 'type': 'rock'},
    'Meteor Fall': {'target': 'opponent', 'damage': 80, 'accuracy': 100, 'ability': None, 'type': 'rock'},

    'Sand Kick':   {'target': 'opponent', 'damage': 0, 'accuracy': 95, 'type': 'rock',
                    'ability': {'kind': 'stat_boost', 'stat': 'attack', 'stages': -1, 'target': 'opponent', 'chance': 100}},
    'Iron Core':   {'target': 'self', 'damage': 0, 'accuracy': 90, 'type': 'rock',
                    'ability': {'kind': 'stat_boost', 'stat': 'defense', 'stages': 2, 'target': 'self', 'chance': 100}},             
    'Momentum':   {'target': 'opponent', 'damage': 40, 'accuracy': 95, 'type': 'rock',
                    'ability': {'kind': 'stat_boost', 'stat': 'attack', 'stages': 1, 'target': 'self', 'chance': 100}},
    'Crash Impact': {'target': 'opponent', 'damage': 100, 'accuracy': 95, 'type': 'rock',
                     'ability': {'kind': 'recoil', 'damage_flat': 5, 'chance': 100}},
    'Sand Storm': {'target': 'opponent', 'damage': 20, 'accuracy': 95, 'type': 'rock',
                   'ability': {'kind': 'dot', 'damage_flat': 8, 'turns': 3,
                               'linger_msg': 'The sand storm is still raging around {name}!',
                               'tick_msg': 'hit by waves of sand', 'chance': 100}},
    # Hits now, then whirls back around at the end of the next turn for a second hit
    'Dust Devil': {'target': 'opponent', 'damage': 50, 'accuracy': 95, 'type': 'rock',
                   'ability': {'kind': 'return_hit', 'move': 'Dust Devil', 'power': 50, 'chance': 100,
                               'apply_msg': "The Dust Devil spun away from {name}... it'll be back!",
                               'return_msg': "The Dust Devil whirled back around into {name}!",
                               'linger_msg': "The Dust Devil is still spinning... it's headed for {name}!",
                               'badge': 'DUST'}},

    #LIGHTNING MOVES
    'Stinger Shock': {'target': 'opponent', 'damage': 20, 'accuracy': 100, 'ability': None, 'type': 'lightning'},
    'Static Graze': {'target': 'opponent', 'damage': 25, 'accuracy': 100, 'ability': None, 'type': 'lightning'},
    'Thunder Blitz': {'target': 'opponent', 'damage': 40, 'accuracy': 99, 'ability': None, 'type': 'lightning','priority': 1},
    'Lightning Bolt': {'target': 'opponent', 'damage': 55, 'accuracy': 95, 'ability': None, 'type': 'lightning',
                        'ability': {'kind': 'stat_boost', 'stat': 'attack', 'stages': 1, 'target': 'self', 'chance': 50},
},
    'Volt Storm': {'target': 'opponent', 'damage': 80, 'accuracy': 100, 'ability': None, 'type': 'lightning'},


    'Conduit Surge':  {'target': 'opponent', 'damage': 50, 'accuracy': 95,  'type': 'lightning',
                     'ability': {'kind': 'stat_boost', 'stat': 'attack', 'stages': 1, 'target': 'self', 'chance': 100}},
    'Quantum Flux':  {'target': 'opponent', 'damage': 70, 'accuracy': 90,  'type': 'lightning', 'priority': 1,
                     'ability': {'kind': 'stat_boost', 'stat': 'speed', 'stages': 1, 'target': 'self', 'chance': 100}},
    'Shock':   {'target': 'opponent', 'damage': 0, 'accuracy': 95, 'type': 'lightning', 'priority':1,
                    'ability': {'kind': 'stat_boost', 'stat': 'defense', 'stages': -1, 'target': 'opponent', 'chance': 100}},

    #DARK MOVES
    'Force Shift': {'target': 'opponent', 'damage': 45, 'accuracy': 100, 'ability': None,'type': 'dark'},
    'Dark Energy': {'target': 'opponent', 'damage': 35, 'accuracy': 100, 'ability': None, 'type': 'dark'},
    'Void Collapse': {'target': 'opponent', 'damage': 80, 'accuracy': 100, 'ability': None, 'type': 'dark', 'pierces_defend': True},
    'Singularity': {'target': 'opponent', 'damage': 100, 'accuracy': 90, 'ability': None, 'type': 'dark'},
    'Bitemark': {'target': 'opponent', 'damage': 30, 'accuracy': 100, 'ability': None, 'type': 'dark'},

    'Soul Slash': {'target': 'opponent', 'damage': 65, 'accuracy': 100, 'type': 'dark',
                'ability': {'kind': 'drain', 'percent': 25, 'chance': 100}},   # lifesteal: heals 25% of the user's max HP on a hit

    'Distortion':   {'target': 'opponent', 'damage': 25, 'accuracy': 100, 'type': 'dark', 'priority':1,
                     'ability': {'kind': 'field', 'effect': 'speed_swap', 'duration': 5, 'chance': 100}},
    'Fear':   {'target': 'opponent', 'damage': 0, 'accuracy': 100, 'type': 'dark', 'priority':1,
                    'ability': {'kind': 'stat_boost', 'stat': 'defense', 'stages': -1, 'target': 'opponent', 'chance': 100}},
    'Haunt':   {'target': 'opponent', 'damage': 0, 'accuracy': 95, 'type': 'dark', 'priority':1,
                    'ability': {'kind': 'stat_boost', 'stat': 'defense', 'stages': -2, 'target': 'opponent', 'chance': 100}},
    # Dark-type Hail Storm: same lingering end-of-turn damage, curse flavour
    'Binding Curse': {'target': 'opponent', 'damage': 25, 'accuracy': 90, 'type': 'dark',
                      'ability': {'kind': 'dot', 'damage_flat': 8, 'turns': 3, 'chance': 100,
                                  'tick_msg': 'wracked by the binding curse',
                                  'apply_msg': 'A binding curse takes hold of {name}!',
                                  'clear_msg': 'The curse on {name} faded!',
                                  'linger_msg': 'The binding curse lingers and takes hold of {name}!',
                                  'badge': 'CURSE'}},
    'Shadow Veil':   {'target': 'opponent', 'damage': 55, 'accuracy': 100, 'type': 'dark',
                    'ability': {'kind': 'stat_boost', 'stat': 'defense', 'stages': 1, 'target': 'self', 'chance': 100}},
    'Eternal Darkness': {'target': 'opponent', 'damage': 120, 'accuracy': 90, 'type': 'dark',
                         'ability': {'kind': 'recharge', 'chance': 100}},
    #LIGHT MOVES
    'Prism Glare': {'target': 'opponent', 'damage': 40, 'accuracy': 100, 'ability': None, 'type': 'light'},
    'Piercing Light': {'target': 'opponent', 'damage': 60, 'accuracy': 95, 'ability': None, 'type': 'light', 'pierces_defend': True},
    'Spectral Overload': {'target': 'opponent', 'damage': 80, 'accuracy': 100, 'ability': None, 'type': 'light'},

    'Aura Seize': {'target': 'opponent', 'damage': 65, 'accuracy': 100, 'type': 'light',
                    'ability': {'kind': 'drain', 'percent': 25, 'chance': 100}},   # lifesteal: heals 25% of the user's max HP on a hit

    'Flash':   {'target': 'opponent', 'damage': 0, 'accuracy': 95, 'type': 'light',
                    'ability': {'kind': 'stat_boost', 'stat': 'attack', 'stages': -1, 'target': 'opponent', 'chance': 100}},
    'Refraction':  {'target': 'self',     'damage': 0,  'accuracy': 100, 'type': 'light', 'priority':1,
                     'ability': {'kind': 'field', 'effect': 'type_power', 'boost_type': 'light', 'multiplier': 1.5, 'duration': 4, 'chance': 100}},
   'Gamma Wave':   {'target': 'opponent', 'damage': 70, 'accuracy': 90, 'type': 'light',
                    'ability': {'kind': 'stat_boost', 'stat': 'attack', 'stages': -2, 'target': 'opponent', 'chance': 100}},
    'Ultra Violet': {'target': 'opponent', 'damage': 100, 'accuracy': 95, 'type': 'light',
                     'ability': {'kind': 'stat_boost', 'stat': 'attack', 'stages': -2, 'target': 'self', 'chance': 100}},
    'Infinite Light': {'target': 'opponent', 'damage': 120, 'accuracy': 90, 'type': 'light',
                       'ability': {'kind': 'recharge', 'chance': 100}},
    #ICE MOVES
    'Snowfall': {'target': 'opponent', 'damage': 40, 'accuracy': 100, 'ability': None, 'type': 'ice'},
    'Hyperfrost': {'target': 'opponent', 'damage': 85, 'accuracy': 100, 'ability': None, 'type': 'ice'},
    'Freeze Blast': {'target': 'opponent', 'damage': 55, 'accuracy': 100, 'ability': None, 'type': 'ice', 'pierces_defend': True},

    'Hail Storm': {'target': 'opponent', 'damage': 25, 'accuracy': 95, 'type': 'ice',
                   'ability': {'kind': 'dot', 'damage_flat': 8, 'turns': 3,
                               'linger_msg': 'The hail storm is still raging around {name}!',
                               'tick_msg': 'pelted by the raging hail', 'chance': 100}},
    'Frozen Aura': {'target': 'self', 'damage': 20, 'accuracy': 100, 'type': 'ice',
                     'ability': {'kind': 'heal', 'percent': 30, 'chance': 100}},
    'Deep Freeze':   {'target': 'opponent', 'damage': 70, 'accuracy': 90, 'type': 'ice',
                    'ability': {'kind': 'stat_boost', 'stat': 'defense', 'stages': -1, 'target': 'opponent', 'chance': 100}},
    # Hits now, then snaps back through time at the end of the next turn for a second hit
    'Temporal Pincer': {'target': 'opponent', 'damage': 50, 'accuracy': 95, 'type': 'ice',
                        'ability': {'kind': 'return_hit', 'move': 'Temporal Pincer', 'power': 50, 'chance': 100,
                                    'apply_msg': "Time froze around {name}... the pincer will return!",
                                    'return_msg': "The Temporal Pincer snapped back through time at {name}!",
                                    'linger_msg': "The Temporal Pincer is still coming... it's locked onto {name}!",
                                    'badge': 'PINCER'}},
    #ANCIENT MOVES
    'Fossil Break': {'target': 'opponent', 'damage': 35, 'accuracy': 100, 'ability': None, 'type': 'ancient'},

    'Raging Pursuit': {'target': 'opponent', 'damage': 60, 'accuracy': 95, 'ability': None, 'type': 'ancient', 'pierces_defend': True},
    'Dragon Zenith': {'target': 'opponent', 'damage': 100, 'accuracy': 95, 'ability': None, 'type': 'ancient', 'pierces_defend': True},
    'Archaic Aura': {'target': 'opponent', 'damage': 80, 'accuracy': 100, 'ability': None, 'type': 'ancient'},


    'Primal Rage':  {'target': 'opponent', 'damage': 45, 'accuracy': 100, 'type': 'ancient',
                     'ability': {'kind': 'stat_boost', 'stat': 'attack', 'stages': 1, 'target': 'self', 'chance': 100}},
    'Arise':  {'target': 'self', 'damage': 0, 'accuracy': 100, 'type': 'ancient',
                     'ability': {'kind': 'stat_boost', 'stat': 'attack', 'stages': 1, 'target': 'self', 'chance': 100}},
    # 'stat' can be a list: every stat in it moves by `stages`
    'Ancient Zen':  {'target': 'self', 'damage': 0, 'accuracy': 100, 'type': 'ancient', 'priority': 1,
                     'ability': {'kind': 'stat_boost', 'stat': ['attack', 'defense'], 'stages': 1, 'target': 'self', 'chance': 100}},

    'Venom Decay':   {'target': 'opponent', 'damage': 45, 'accuracy': 95, 'type': 'ancient',
                    'ability': {'kind': 'stat_boost', 'stat': 'defense', 'stages': -1, 'target': 'opponent', 'chance': 100}},
    'Rushdown': {'target': 'opponent', 'damage': 40, 'accuracy': 95, 'ability': None, 'type': 'ancient', 'priority':1},
    # hits 2 times in one animation; each hit rolls accuracy, crit and the speed drop
    'Honey Z Launcher': {'target': 'opponent', 'damage': 35, 'accuracy': 95, 'type': 'ancient', 'hits': 2,
                         'ability': {'kind': 'stat_boost', 'stat': 'defense', 'stages': -1, 'target': 'opponent', 'chance': 10}},

    #HEALING MOVES
    'Ancient Mend': {'target': 'self', 'damage': 0, 'accuracy': 100, 'type': 'ancient', 'priority':1,
                     'ability': {'kind': 'heal', 'percent': 40, 'chance': 100}},

    # --- Moves with abilities ---
    # 'Quick Slash':  {'target': 'opponent', 'damage': 35, 'accuracy': 100, 'type': 'dark',
    #                  'ability': {'kind': 'stat_boost', 'stat': 'speed', 'stages': 1, 'target': 'self', 'chance': 100}},
 
    }






################## ENTRANCE DATA ####################
# Map entrance_id (set as a Tiled string property "entrance_id" on each entrance tile)
# to the interior world file and spawn tile coords (tx, ty).
# Add an entry here for every building you create.
ENTRANCE_DATA = {
    'home':       {'world': 'HOME_JET.tmx',        'spawn': (9, 11)},
    'jet_room':   {'world': 'HOME_JET2.tmx',       'spawn': (9, 10)},
    # Silverleaf houses — tileset "entrance" door tiles, so ids are auto-generated
    # from the door's world tile (START_TOWN).
    '-2_36':      {'world': 'GRAY_HOUSE.tmx',      'spawn': (9, 13)},
    '10_36':      {'world': 'ABBY_HOUSE.tmx',      'spawn': (9, 13)},
    'dinocenter':   {'world': 'DINOCENTER.tmx',       'spawn': (9, 12)},
    'dinocenter_town2': {'world': 'DINOCENTER.tmx',   'spawn': (9, 12)},
    'dinocenter_palmport': {'world': 'DINOCENTER.tmx', 'spawn': (9, 12)},
    # 'exit_spawn': where the player stands after leaving (or blacking out);
    # without it, the tile right outside the door.
    'dinocenter_rouge': {'world': 'DINOCENTER.tmx',   'spawn': (9, 12), 'exit_spawn': (-86, -144)},
    'research':     {'world': 'RESEARCH_LAB.tmx',    'spawn': (10, 11)},
    'gym1':         {'world': 'GYM1.tmx',             'spawn': (9, 13)},
    'gym2':         {'world': 'GYM2.tmx',             'spawn': (9, 13)},
    'gym3':         {'world': 'GYM3.tmx',             'spawn': (9, 13)},
    # Palm Port surf shack — its door is a tileset "entrance" tile, so the
    # id is auto-generated from the door's world tile (-107, -53).
    '-107_-53':     {'world': 'SURF_SHACK.tmx',       'spawn': (9, 13)},
    # Elder Town house — door tile is (78, -64) in TOWN2_1, auto-id like the
    # surf shack. Exit tiles (9,14)/(10,14) pop the player back out to (78, -63).
    '78_-64':       {'world': 'ELDER_HOUSE.tmx',      'spawn': (9, 13)},
    # Sierra Town house — door tile is (21, 5) in TOWN_1.2, auto-id.
    '21_5':         {'world': 'SIERRA_HOUSE3.tmx',    'spawn': (9, 13)},
    # Sierra Town house — door tile is (30, -7) in TOWN_1, auto-id.
    '30_-7':        {'world': 'SIERRA_HOUSE2.tmx',    'spawn': (9, 13)},
    # Sierra Town house — door tile is (31, -18) in TOWN_1.3, auto-id.
    '31_-18':       {'world': 'SIERRA_HOUSE1.tmx',    'spawn': (9, 13)},
    # Corn Maze house — door tile is (107, -69) in CORN_MAZE4, auto-id.
    '107_-69':      {'world': 'MAZE_HOUSE.tmx',       'spawn': (10, 13)},

    # Cobalt Cave — ROUTE3_4 <-> COBALT_CAVE1 (mouth of the cave). Both ends
    # use a dedicated entrance_id pair rather than a plain 'exit' tile —
    # 'exit' just pops whatever was last pushed onto world_stack, which
    # breaks as soon as a player takes the COBALT_CAVE4 <-> SHADOWHQ1
    # side-trip before leaving: the stack's top is no longer ROUTE3_4, so a
    # plain exit at COBALT_CAVE1 would land them back at Shadow HQ instead.
    'Cobalt Cave':  {'world': 'COBALT_CAVE.world',    'spawn': (18, 6)},
    'route3_4':     {'world': 'LOST_REGION.world',    'spawn': (-23, -67)},
    # COBALT_CAVE6 <-> ROUTE4.1 (far side of the cave). Same reasoning.
    'route4_1':     {'world': 'LOST_REGION.world',    'spawn': (-58, -42)},
    'cobalt_cave6': {'world': 'COBALT_CAVE.world',    'spawn': (-33, 40)},
    # COBALT_CAVE4 <-> SHADOWHQ1
    'shadowhq1':    {'world': 'SHADOWHQ1.tmx',        'spawn': (9, 13)},
    'cobalt':       {'world': 'COBALT_CAVE.world',    'spawn': (-11, 5)},
    # POWER_PLANT2 -> POWERPLANT.world (POWER_PLANT_IN1/IN2/IN3 stitched into
    # one continuous interior, same as COBALT_CAVE.world). No exit back to
    # POWER_PLANT2 yet — one-way for now.
    'power':        {'world': 'POWERPLANT.world',  'spawn': (9, 13)},

    # LAKE_MERIDIAN8 cave mouth (object entrance_id "horizon") -> HORIZON_CAVE1.
    # Its exit tile (9,14) pops back out to Lake Meridian.
    'horizon':      {'world': 'HORIZON_CAVE1.tmx',    'spawn': (9, 13)},
    # Celestial planets (tools/make_planets.py) — reached by the sandbox
    # Ctrl+M / Ctrl+U warps for now; give a door/portal tile one of these ids
    # to link them into the story.
    'lunar_planet': {'world': 'LUNAR_PLANET.tmx',     'spawn': (16, 17)},
    'solar_planet': {'world': 'SOLAR_PLANET.tmx',     'spawn': (16, 17)},
    # HORIZON_CAVE1 (object entrance_id "cele") -> HORIZON_CAVE.world, landing
    # just above HORIZON_CAVE2's exit tile (world 39,41), which pops back to CAVE1.
    'cele':         {'world': 'HORIZON_CAVE.world',   'spawn': (39, 40)},

    # ROUTE5_7 cave mouth (object entrance_id "rouge_cave") -> ROUGE_CAVE.world,
    # landing just above ROUGE_CAVE1's exit tile (9,14), which pops back out
    # to Route 5. ROUGE_CAVE1 sits at the world origin, so world = local tiles.
    'rouge_cave':   {'world': 'ROUGE_CAVE.world',     'spawn': (9, 13)},
    # Far end: ROUGE_CAVE3 (object "rouge_town") <-> ROUGE_TOWN1 (object
    # "rouge_cave_town"). 'exit_to': the overworld door Rouge Cave's own 'exit'
    # tile leads out of after coming in this way: ROUTE5_7's cave mouth, not
    # back to Rouge Town.
    'rouge_town':   {'world': 'LOST_REGION.world',    'spawn': (-92, -135), 'back': True},
    'rouge_cave_town': {'world': 'ROUGE_CAVE.world',  'spawn': (50, -12),
                        'exit_to': {'entrance_id': 'rouge_cave', 'tile': (-95, -98), 'facing': 'up'}},
    # Japanese house in ROUGE_TOWN2; its sliding door is two tiles wide.
    'rouge_house1': {'world': 'ROUGE_HOUSE1.tmx',     'spawn': (9, 11), 'whole_object': True},
    # The volcano in ROUGE_TOWN4 -> the walk up it (ANIM/volcano_view.py).
    'rouge_volcano': {'world': 'ROUGE_VOLCANO.tmx',   'spawn': (20, 62)},
    # Ladders: ROUGE_CAVE5 (object "hq2") <-> Xander_Cave1 (object "rouge").
    # 'whole_object': every tile the Tiled object covers triggers it, not just
    # its top-left one. 'back': this returns to a map the player came from, so
    # Rouge Cave's own 'exit' tile still leads out to Route 5 afterwards.
    'hq2':          {'world': 'Xander_Cave.world',    'spawn': (8, 12), 'whole_object': True},
    'rouge':        {'world': 'ROUGE_CAVE.world',     'spawn': (22, 12), 'whole_object': True, 'back': True},

    # 'house_amber': {'world': 'HOUSE_AMBER.world',  'spawn': (3, 6)},
}

################## ENCOUNTER ZONES ####################
# encounter_data.py or near your config
#
# 'dinos' accepts either the plain old format:
#     "dinos": ["Bullicorn", "Voltzbee"]              # equal odds, available any time
# or a weighted/conditional format, per entry:
#     "dinos": [
#         {"name": "Prickly",  "weight": 0.7, "time": "night"},
#         {"name": "Prowscar", "weight": 0.2, "time": "night"},
#         {"name": "Vusion",   "weight": 0.1},          # "time" omitted -> any time
#     ]
# 'weight' defaults to 1 (equal odds) and doesn't need to sum to any total —
# it's just relative. 'time' is "day", "night", or omitted for always-available.
# The two formats can mix within the same list.
def pick_zone_dino(zone_data, is_night):
    """Weighted-random pick from a zone's 'dinos' list, honoring each entry's
    optional 'time' gate. Returns None if nothing qualifies right now (e.g.
    a night-only zone during the day) — callers should treat that as "no
    encounter this time", not an error."""
    names, weights = [], []
    for entry in zone_data['dinos']:
        if isinstance(entry, str):
            name, weight, time = entry, 1, None
        else:
            name, weight, time = entry['name'], entry.get('weight', 1), entry.get('time')
        if time == 'night' and not is_night:
            continue
        if time == 'day' and is_night:
            continue
        names.append(name)
        weights.append(weight)
    if not names:
        return None
    return random.choices(names, weights=weights, k=1)[0]



def base_form(name):
    """First stage of name's evolution family (itself if nothing evolves into it)."""
    prevo = {t: n for n, d in DINO_DATA.items() for t in (d.get('evolve') or {}).values()}
    seen = set()
    while name in prevo and name not in seen:
        seen.add(name)
        name = prevo[name]
    return name


def evolved_for_level(name, level):
    """The form `name` would be at `level`: follows its evolve table (all the
    way up a multi-stage line) while the level is at or past each step."""
    seen = set()
    while name not in seen:
        seen.add(name)
        evo = (DINO_DATA.get(name) or {}).get('evolve') or {}
        nxt = next((target for lvl, target in sorted(evo.items()) if level >= lvl), None)
        if not nxt:
            break
        name = nxt
    return name


ENCOUNTER_ZONES = {
    # "grass": {
    #     "dinos": ["Anemamace", "Corlave"],
    #     "level_range": (17, 18)
    # },

    "route1_grass": {
        "dinos": ["Bullu", "Voltzbee", "Teamtwood", "Tsunami"],
        "level_range": (2,4)
    },

            "route1+_grass": {
        "encounter_rate": 0.07,
        "dinos": [

            {"name": "Bullu",  "weight": 0.25, "time": "day"},
            {"name": "Bullu",  "weight": 0.15, "time": "night"},

            {"name": "Teamtwood",  "weight": 0.25, "time": "day"},
            {"name": "Teamtwood",  "weight": 0.20, "time": "night"},

            {"name": "Tsunami",  "weight": 0.25, "time": "day"},
            {"name": "Tsunami",  "weight": 0.20, "time": "night"},

            {"name": "Voltzbee",  "weight": 0.25, "time": "day"},

            {"name": "Chomper",  "weight": 0.05, "time": "day"},
            {"name": "Chomper",  "weight": 0.05, "time": "night"},

            {"name": "Ghoslink",  "weight": 0.4, "time": "night"},

        ],
        "level_range": (3, 6)

    },



    # "route1+_grass": {
    #     "dinos": ["Creuw", "Bullicorn", "Netaslam", "Voltzbee", "Teamtwood", "Pectura"],
    #     "level_range": (3, 6)
    # },

    "route1_special": {
        "dinos": [{"name": "Chomper", "weight": 0.05},"Pectura","Creuw"],
        "level_range": (7, 7)
    },

    "town1_grass": {
        "dinos": [ {"name": "Sortle", "weight": 0.1},"Voltzbee", "Creuw", "Pectura"],
        "level_range": (6, 8)
    },


    
    "route2_grass": {
        "dinos": ["Teamtwood", "Netaslam", "Bullu", "Sortle", "Pectura", "Creuw"],
        "level_range": (6, 8)

    },


            "route2_burnt_grass": {
        "encounter_rate": 0.07,
        "dinos": [
            {"name": "Creuw",  "weight": 0.5, "time": "night"},
            {"name": "Creuw",  "weight": 0.2, "time": "day"},

            {"name": "Prickly",  "weight": 0.3, "time": "day"},
            {"name": "Prickly",  "weight": 0.20, "time": "night"},

            {"name": "Teamtwood",  "weight": 0.25, "time": "day"},
            {"name": "Teamtwood",  "weight": 0.20, "time": "night"},

            {"name": "Sortle",  "weight": 0.20, "time": "day"},
            {"name": "Sortle",  "weight": 0.1, "time": "night"},

            {"name": "Typhoonray",  "weight": 0.03, "time": "day"},
            {"name": "Typhoonray",  "weight": 0.03, "time": "night"},

            {"name": "Pectura",  "weight": 0.15, "time": "day"},
            {"name": "Pectura",  "weight": 0.2, "time": "night"},

            {"name": "Ghoslink",  "weight": 0.2, "time": "night"},
            {"name": "Prowscar",  "weight": 0.1, "time": "night"},



        ],
        "level_range": (7, 10)

    },  

    # "route2_burnt_grass": {
    #     "dinos": ["Sortle", "Teamtwood", "Creuw", "Prickly", "Typhoonray"],
    #     "level_range": (7, 10)

    # },

        "route2_belowcorn": {
        "dinos": ["Sortle", "Prickly"],
        "level_range": (9, 10)

    },

        "corn_maze": {
        "encounter_rate": 0.04,
        "dinos": [
            {"name": "Ghoulflame",  "weight": 0.3, "time": "night"},
            {"name": "Ghoulflame",  "weight": 0.05, "time": "day"},

            {"name": "Ghoslink",  "weight": 0.35, "time": "night"},
            {"name": "Ghoslink",  "weight": 0.05, "time": "day"},

            {"name": "Prickly",  "weight": 0.35, "time": "day"},

            {"name": "Prowscar", "weight": 0.15, "time": "day"},
            {"name": "Prowscar", "weight": 0.3, "time": "night"},
            {"name": "Creuw", "weight": 0.6, "time": "day"},
            {"name": "Vusion",   "weight": 0.05, "time": "night"},
        ],
        "level_range": (8, 12)

    },


        "corn_water": {
        "encounter_rate": 0.05,
        "dinos": [
            {"name": "Gartunis",  "weight": 0.5, "time": "night"},
            {"name": "Gartunis",  "weight": 0.5, "time": "day"},

            {"name": "Typhoonray",  "weight": 0.35, "time": "night"},
            {"name": "Typhoonray",  "weight": 0.35, "time": "day"},

            {"name": "Vusion",   "weight": 0.01, "time": "night"},
        ],
        "level_range": (14, 18)

        },


            "route3": {
        "encounter_rate": 0.07,
        "dinos": [
            {"name": "Chomper",  "weight": 0.2, "time": "night"},
            {"name": "Chomper",  "weight": 0.2, "time": "day"},

            {"name": "Bullu",  "weight": 0.25, "time": "day"},
            {"name": "Bullicorn",  "weight": 0.025, "time": "day"},
            {"name": "Bullu",  "weight": 0.25, "time": "night"},
            {"name": "Bullicorn",  "weight": 0.025, "time": "night"},

            {"name": "Teamtwood",  "weight": 0.25, "time": "day"},
            {"name": "Forestwood",  "weight": 0.025, "time": "day"},
            {"name": "Teamtwood",  "weight": 0.25, "time": "night"},
            {"name": "Forestwood",  "weight": 0.025, "time": "night"},

            {"name": "Creuw",  "weight": 0.1, "time": "day"},
            {"name": "Creuw",  "weight": 0.25, "time": "night"},
            {"name": "Luna",  "weight": 0.025, "time": "day"},
            {"name": "Luna",  "weight": 0.025, "time": "night"},

            {"name": "Floravel",  "weight": 0.01, "time": "day"},
            {"name": "Floravel",  "weight": 0.01, "time": "night"},


            {"name": "Ghoslink",  "weight": 0.35, "time": "night"},

        ],
        "level_range": (11, 16)

    },

            "lakeM_snowL": {
        "dinos": ["Rhysnow", "Frostle", "Auraliz"],
        "level_range": (11, 16)

    },

            "lakeM_snowR": {
        "dinos": ["Rhysnow", "Frostle", "Auraliz"],
        "level_range": (11, 16)

    },

            "lake1L": {
        "dinos": ["Teamtwood", {"name": "Forestwood", "weight": 0.1}, "Chomper", "Bullu", {"name": "Bullicorn", "weight": 0.1}, "Netaslam", "Sortle"],
        "level_range": (11, 16)

    },

            "lake1R": {
        "dinos": ["Teamtwood", {"name": "Forestwood", "weight": 0.1}, "Chomper", "Bullu", {"name": "Bullicorn", "weight": 0.1}, "Netaslam", "Sortle"],
        "level_range": (11, 16)

    },

            "powerplant_outside": {
        "encounter_rate": 0.07,
        "dinos": [
            {"name": "Chomper",  "weight": 0.1, "time": "night"},
            {"name": "Chomper",  "weight": 0.1, "time": "day"},

            {"name": "Voltzbee",  "weight": 0.45, "time": "day"},
            {"name": "Voltzbee",  "weight": 0.25, "time": "night"},

            {"name": "Teamtwood",  "weight": 0.25, "time": "day"},
            {"name": "Forestwood",  "weight": 0.025, "time": "day"},
            {"name": "Teamtwood",  "weight": 0.2, "time": "night"},
            {"name": "Forestwood",  "weight": 0.02, "time": "night"},

            {"name": "Skolt",  "weight": 0.2, "time": "day"},
            {"name": "Skolt",  "weight": 0.2, "time": "night"},

            {"name": "Stormulus",  "weight": 0.15, "time": "day"},
            {"name": "Stormulus",  "weight": 0.15, "time": "night"},
        ],
        "level_range": (11, 16)

    },

            "cobalt_cave": {
        "encounter_rate": 0.03,
                "dinos": [
            {"name": "Roxer",  "weight": 0.25, "time": "night"},
            {"name": "Roxer",  "weight": 0.25, "time": "day"},

            {"name": "Sortle",  "weight": 0.25, "time": "day"},
            {"name": "Sortle",  "weight": 0.25, "time": "night"},

            {"name": "Bouldava",  "weight": 0.05, "time": "day"},
            {"name": "Bouldava",  "weight": 0.05, "time": "night"},

            {"name": "Ghoulflame",  "weight": 0.3, "time": "night"},

            {"name": "Ghoslink",  "weight": 0.25, "time": "night"},


            {"name": "Prowscar",  "weight": 0.3, "time": "night"},
            {"name": "Prowscar",  "weight": 0.15, "time": "day"},

            {"name": "Volkit",  "weight": 0.01, "time": "day"},
            {"name": "Volkit",  "weight": 0.01, "time": "night"},

        ],
        "level_range": (12, 16)

    },
            "rouge_cave": {   # PLACEHOLDER spawns: copied from cobalt_cave
        "encounter_rate": 0.05,
                "dinos": [
            {"name": "Roxer",  "weight": 0.2, "time": "night"},
            {"name": "Roxer",  "weight": 0.2, "time": "day"},

            {"name": "Sortle",  "weight": 0.2, "time": "day"},
            {"name": "Sortle",  "weight": 0.2, "time": "night"},

            {"name": "Bouldava",  "weight": 0.25, "time": "day"},
            {"name": "Bouldava",  "weight": 0.25, "time": "night"},

            {"name": "Ghoulflame",  "weight": 0.3, "time": "night"},

            {"name": "Ghoslink",  "weight": 0.25, "time": "night"},

            {"name": "Tygraflare",  "weight": 0.01, "time": "day"},
            {"name": "Tygraflare",  "weight": 0.01, "time": "night"},

            {"name": "Lavaleo",  "weight": 0.15, "time": "day"},
            {"name": "Lavaleo",  "weight": 0.15, "time": "night"},

            {"name": "Malmallow",  "weight": 0.3, "time": "day"},
            {"name": "Malmallow",  "weight": 0.3, "time": "night"},
        ],
        "level_range": (19, 22)

    },
    # Route 6 (ROUTE6_1, north of Rouge Town 5): sand and rock types.
    "route6": {
        "encounter_rate": 0.04,
        "dinos": [
            {"name": "Netyrant",      "weight": 0.22},
            {"name": "Sortle",     "weight": 0.18},
            {"name": "Cyflactus",  "weight": 0.14},
            {"name": "Rockull",    "weight": 0.03},
        ],
        "level_range": (22, 25)
    },
    # Lava Pools, round the Rouge Volcano (LAVA_POOLS1-4). Every walkable
    # tile has encounters, ash paths included.
    "lava_pools": {
        "encounter_rate": 0.07,
        "dinos": [
            {"name": "Lavaleo",    "weight": 0.4},
            {"name": "Malmallow",  "weight": 0.2},
            {"name": "Bouldava",   "weight": 0.4},
            {"name": "Browler", "weight": 0.2, "time": "day"},
            {"name": "Ghoulflame", "weight": 0.3, "time": "night"},
            {"name": "Tygraflare",     "weight": 0.01},
        ],
        "level_range": (21, 23)
    },
                "in_power": {
        "encounter_rate": 0.03,
        "dinos": ["Voltzbee", "Skolt", "Magnecrab", "Stormulus"],
        "level_range": (12, 16)

    },

            "spawn_water": {
        "encounter_rate": 0.03,
                "dinos": [
            {"name": "Corlave",  "weight": 0.05, "time": "night"},
            {"name": "Corlave",  "weight": 0.05, "time": "day"},

            {"name": "Sharka",  "weight": 0.25, "time": "day"},
            {"name": "Sharka",  "weight": 0.25, "time": "night"},

            {"name": "Tsunami",  "weight": 0.25, "time": "day"},
            {"name": "Tsunami",  "weight": 0.25, "time": "night"},
            {"name": "Typhoonray",  "weight": 0.20, "time": "day"},
            {"name": "Typhoonray",  "weight": 0.20, "time": "night"},

            {"name": "Draxolotyl",  "weight": 0.05, "time": "day"},
            {"name": "Draxolotyl",  "weight": 0.05, "time": "night"},
    


        ],
        "level_range": (12, 16)

    },

            "lake_water1": {
        "encounter_rate": 0.05,
                "dinos": [
            {"name": "Corlave",  "weight": 0.03, "time": "night"},
            {"name": "Corlave",  "weight": 0.03, "time": "day"},

            {"name": "Sharka",  "weight": 0.25, "time": "day"},
            {"name": "Sharka",  "weight": 0.25, "time": "night"},
            

            {"name": "Tsunami",  "weight": 0.25, "time": "day"},
            {"name": "Tsunami",  "weight": 0.25, "time": "night"},

            {"name": "Typhoonray",  "weight": 0.20, "time": "day"},
            {"name": "Typhoonray",  "weight": 0.20, "time": "night"},

            {"name": "Draxolotyl",  "weight": 0.05, "time": "day"},
            {"name": "Draxolotyl",  "weight": 0.05, "time": "night"},

        ],
        "level_range": (13, 16)

    },

            "palm_water": {
        "encounter_rate": 0.05,
                "dinos": [
            {"name": "Corlave",  "weight": 0.03, "time": "night"},
            {"name": "Corlave",  "weight": 0.03, "time": "day"},

            {"name": "Sharka",  "weight": 0.25, "time": "day"},
            {"name": "Sharka",  "weight": 0.25, "time": "night"},

            {"name": "Magnecrab",  "weight": 0.15, "time": "day"},
            {"name": "Magnecrab",  "weight": 0.15, "time": "night"},

            {"name": "Seasoo",  "weight": 0.25, "time": "day"},
            {"name": "Seasoo",  "weight": 0.25, "time": "night"},

            {"name": "Typhoonray",  "weight": 0.20, "time": "day"},
            {"name": "Typhoonray",  "weight": 0.20, "time": "night"},

            {"name": "Draxolotyl",  "weight": 0.05, "time": "day"},
            {"name": "Draxolotyl",  "weight": 0.05, "time": "night"},

        ],
        "level_range": (15, 18)

    },


            "route5": {
        "encounter_rate": 0.07,
                "dinos": [
            {"name": "Roxer",  "weight": 0.2, "time": "night"},
            {"name": "Roxer",  "weight": 0.2, "time": "day"},

            {"name": "Bouldava",  "weight": 0.1, "time": "day"},
            {"name": "Bouldava",  "weight": 0.1, "time": "night"},

            {"name": "Malmallow",  "weight": 0.1, "time": "day"},
            {"name": "Malmallow",  "weight": 0.1, "time": "night"},

            {"name": "Netaslam",  "weight": 0.35, "time": "day"},
            {"name": "Netaslam",  "weight": 0.35, "time": "night"},

        ],
        "level_range": (17, 21)

    },


            "route5_water": {
        "encounter_rate": 0.05,
                "dinos": [
            {"name": "Sharka",  "weight": 0.25, "time": "day"},
            {"name": "Sharka",  "weight": 0.25, "time": "night"},

            {"name": "Magnecrab",  "weight": 0.1, "time": "day"},
            {"name": "Magnecrab",  "weight": 0.1, "time": "night"},

            {"name": "Seasoo",  "weight": 0.25, "time": "day"},
            {"name": "Seasoo",  "weight": 0.25, "time": "night"},

            {"name": "Typhoonray",  "weight": 0.25, "time": "day"},
            {"name": "Typhoonray",  "weight": 0.25, "time": "night"},

            {"name": "Draxolotyl",  "weight": 0.05, "time": "day"},
            {"name": "Draxolotyl",  "weight": 0.05, "time": "night"},

        ],
        "level_range": (18, 20)

    },



                    "horizon_entrance": {
        "encounter_rate": 0.1,
        "dinos": ["Voltzqueen", "Skolt", "Magnecrab", {"name": "Tridacian", "weight": 0.1}, "Stormulus", "Bullicorn", "Forestwood", "Cyflactus", "Typhantom", "Chomper", "Auraliz", {"name": "Auralizer", "weight": 0.1}, "Frostle", "Browler", "Netyrant", "Drafy", "Seasoo", "Rhinecicle" , "Scarlust"],
        "level_range": (27, 32)

    },


    ############# HORIZON CAVE ###############
                    "HC_green": {
        "encounter_rate": 0.1,
        "dinos": ["Voltzqueen", "Skolt", "Tridacian", "Stormulus", "Bullicorn", "Forestwood", "Cyflactus", "Palidian"],
        "level_range": (34, 38)

    },

                        "HC_ice": {
        "encounter_rate": 0.1,
        "dinos": ["Rhinecicle", "Auralizer", "Frostle", "Drafyton", "Crystalynx"],
        "level_range": (34, 38)



    },

                        "HC_red": {
        "encounter_rate": 0.1,
        "dinos": ["Laviathan", "Volem", "Rockull", "Sortle", "Ghoulmage", "Ghoslink", "Browler", "Tygraflare", "Mallowking"],
        "level_range": (34, 38)

    },

                    "HC_water": {
        "encounter_rate": 0.1,
        "dinos": ["Typhantom", "Seasoo", "Sharktastrophe", "Anemamace", "Draxolotyl", "Relucturen"],
        "level_range": (34, 38)

    },

                    "HC_blue": {
        "encounter_rate": 0.1,
        "dinos": ["Luna", "Vusion", "Netyrant", "Chomper", "Scarecrux", "Scarlust"],
        "level_range": (34, 38)

    },



        ######## fill more


    "deep_jungle": {
        "dinos": ["Venoshade", "Terraptor", "Leafu"],
        "level_range": (5, 10)
    },
    "volcano_top": {
        "dinos": ["Magmara", "Ashfang", "Crateradon"],
        "level_range": (10, 15)
    }
}


# off from TILED WORLD by -5,26
x_offset = -5
y_offset = 32
ZONE_REGIONS = [
    # (x1, y1, x2, y2, zone_name) in tile coords
    (1+x_offset, -30+y_offset,  18+x_offset, 0+y_offset, "route1_grass"),
    (1+x_offset, -44+y_offset, 18+x_offset, -38+y_offset, "route1+_grass"),
    (1+x_offset, -35+y_offset, 13+x_offset, -31+y_offset, "route1+_grass"),
    (16+x_offset, -37+y_offset, 18+x_offset, -37+y_offset, "route1_special"),
    #just use "z" in game to find tile in print
    (29, -30, 33, -27, "town1_grass"),
    (16, -42, 37, -33, "route2_grass"),
    (38, -56, 78, -17, "route2_burnt_grass"),
    (86,-36,93,-30, 'route2_belowcorn'),
    (86,-73,150,-46, 'corn_maze'),
    (-20,-73,53,-59, 'route3'),
    (-2,-102,8,-89, 'lakeM_snowL'),
    (43,-115,51,-109, 'lakeM_snowR'),
    (0,-86,11,-75, 'lake1L'),
    (41,-102,46,-81, 'lake1R'),
    (-13,-57,11,-48, 'powerplant_outside'),
    (-45,32,15,60, 'spawn_water'),
    # Must stay above lake_water1, which fully contains them (first match wins).
    (2,-114,7,-105, 'lakeM_snowL'),        # snowy grass at the top-left of the lake
    (21,-113,30,-105, 'horizon_entrance'),
    (29,-115,30,-114, 'horizon_entrance'), # top tip of the Horizon Cave grass patch
    (-9,-118,31,-84, 'lake_water1'),
    (-155,-58,-35,31, 'palm_water'),
    (116,-86,133,-75, 'corn_water'),
    (-123,-103,-72,-64, 'route5'),
    (-125,-101,-118,-58, 'route5_water'),
    (-125,-178,-66,-164, 'lava_pools'),    # LAVA_POOLS1-3, north of Rouge Town 3/4
    (-125,-163,-106,-149, 'lava_pools'),   # LAVA_POOLS4, west of Rouge Town 4
    (-65,-163,-46,-149, 'route6'),         # ROUTE6_1, north of Rouge Town 5















]

def _map_rect(x, y, zone, w=20, h=15):
    """Region covering one whole map placed at tile (x, y) in its .world."""
    return (x, y, x + w - 1, y + h - 1, zone)


# Zone regions for every other .world, each in that world's own tile
# coordinates (Tiled's map x/y divided by 32). Kept apart from ZONE_REGIONS
# because the coordinate spaces overlap the overworld's.
WORLD_ZONE_REGIONS = {
    'LOST_REGION.world': ZONE_REGIONS,
    'HORIZON_CAVE.world': [
        _map_rect(31, 27, 'HC_ice'),     # HORIZON_CAVE2
        _map_rect(31, 12, 'HC_green'),   # HORIZON_CAVE3
        _map_rect(11, 12, 'HC_red'),     # HORIZON_CAVE4
        _map_rect(51, 12, 'HC_water'),   # HORIZON_CAVE5
        _map_rect(31, -3, 'HC_blue'),    # HORIZON_CAVE6
        _map_rect(31, -18, 'HC_blue'),   # HORIZON_CAVE7
    ],
    # every Rouge Cave map is one zone (see ALL_TILE_ENCOUNTER_WORLDS)
    'ROUGE_CAVE.world': [
        _map_rect(0, 0, 'rouge_cave'),      # ROUGE_CAVE1
        _map_rect(0, -15, 'rouge_cave'),    # ROUGE_CAVE2
        _map_rect(40, -15, 'rouge_cave'),   # ROUGE_CAVE3
        _map_rect(20, -15, 'rouge_cave'),   # ROUGE_CAVE4
        _map_rect(20, 0, 'rouge_cave'),     # ROUGE_CAVE5
        _map_rect(40, 0, 'rouge_cave'),     # ROUGE_CAVE6
    ],
}

# Worlds where EVERY walkable tile can start a wild encounter (no encounter
# tile property needed) — the zone comes from WORLD_ZONE_REGIONS and the
# rate from that zone's encounter_rate. Entrance/exit tiles never roll.
ALL_TILE_ENCOUNTER_WORLDS = {'ROUGE_CAVE.world'}


# Region Map (Menu > Map): display name -> the overworld encounter zones it
# covers. 'palm_water' is listed under both Route 4 and Palm Port and split
# by position — see screens.map_area_for_zone.
MAP_AREAS = {
    'Route 1':          ('route1_grass', 'route1+_grass', 'route1_special'),
    'Sierra Town':      ('town1_grass',),
    'Route 2':          ('route2_grass', 'route2_burnt_grass', 'route2_belowcorn'),
    'Corn Maze':        ('corn_maze',),
    'Route 3':          ('route3',),
    'Power Plant':      ('powerplant_outside',),
    'Lake Meridian':    ('lakeM_snowL', 'lakeM_snowR', 'lake1L', 'lake1R', 'lake_water1'),
    'Horizon Cave Grass': ('horizon_entrance',),
    'Silverleaf Coast': ('spawn_water',),
    'Route 4':          ('palm_water',),
    'Palm Port':        ('palm_water',),
}


def get_zone_for_tile(tx, ty, world='LOST_REGION.world'):
    for x1, y1, x2, y2, zone in WORLD_ZONE_REGIONS.get(world, ()):
        if x1 <= tx <= x2 and y1 <= ty <= y2:
            return zone
    return None


################## ROUTE/TOWN BANNER TRANSITIONS ####################
# Each entry is a short strip of world tiles (built from two endpoints
# that share either their x or their y) plus the name to show when the
# player steps onto any tile in that strip, keyed by the direction they
# were moving. Stepping onto the strip while moving a direction that
# isn't listed does nothing.
def _tile_strip(x1, y1, x2, y2):
    if y1 == y2:
        return [(x, y1) for x in range(min(x1, x2), max(x1, x2) + 1)]
    return [(x1, y) for y in range(min(y1, y2), max(y1, y2) + 1)]

ZONE_BANNER_TRANSITIONS = [
    {'tiles': _tile_strip(2, 32, 6, 32),     'up': 'Route 1',        'down': 'Silverleaf Town'},
    {'tiles': _tile_strip(15, -12, 15, -11), 'right': 'Sierra Town', 'left': 'Route 1'},
    {'tiles': _tile_strip(29, -27, 33, -27), 'up': 'Route 2',        'down': 'Sierra Town'},
    {'tiles': _tile_strip(89, -54, 89, -51), 'right': 'Corn Maze',   'left': 'Route 2'},
    {'tiles': _tile_strip(83, -59, 85, -59), 'up': 'Elder Town',     'down': 'Route 2'},
    {'tiles': _tile_strip(55, -68, 55, -70), 'left': 'Route 3',      'right': 'Elder Town'},
    {'tiles': _tile_strip(21, -75, 29, -75), 'up': 'Lake Meridian',  'down': 'Route 3'},
    {'tiles': _tile_strip(1, -58, 7, -58),   'down': 'Power Plant',  'up': 'Route 3'},
    {'tiles': _tile_strip(-85, -42, -85, -32), 'right': 'Route 4',   'left': 'Palm Port'},
    {'tiles': _tile_strip(95, -86, 95, -86),   'right': 'Episc Chateau', 'left': 'Elder Town'},
    {'tiles': _tile_strip(-88, -164, -79, -164), 'up': 'Lava Pools'},
    {'tiles': _tile_strip(-88, -163, -79, -163), 'down': 'Rouge Town'},
    {'tiles': _tile_strip(-106, -154, -106, -150), 'left': 'Lava Pools'},
    {'tiles': _tile_strip(-105, -154, -105, -150), 'right': 'Rouge Town'},
    {'tiles': _tile_strip(-57, -149, -54, -149), 'up': 'Route 6'},
    {'tiles': _tile_strip(-57, -148, -54, -148), 'down': 'Rouge Town'},
]

# (tile) -> transition dict, for O(1) lookup as the player steps tile by tile.
ZONE_BANNER_LOOKUP = {}
for _entry in ZONE_BANNER_TRANSITIONS:
    for _tile in _entry['tiles']:
        ZONE_BANNER_LOOKUP[_tile] = _entry

# ── Celestial portals (post-credits) ───────────────────────────────
# After the end credits a lunar and a solar portal appear at two of these
# spots, each moving to a new random spot every 60s (ANIM/celestial_portals.py).
# (world, tile_x, tile_y, area). Picked from the real map data: reachable,
# open ground, clear of doors / arrival points / area-crossing lines.
PORTAL_SPOTS = [
    ('LOST_REGION.world', 6, 27, 'route1'),
    ('LOST_REGION.world', -1, -10, 'route1'),
    ('LOST_REGION.world', -3, 10, 'route1'),
    ('LOST_REGION.world', -18, 43, 'start_coast'),
    ('LOST_REGION.world', 1, 41, 'start_coast'),
    ('LOST_REGION.world', -29, 30, 'start_coast'),
    ('LOST_REGION.world', 56, -41, 'route2'),
    ('LOST_REGION.world', 19, -34, 'route2'),
    ('LOST_REGION.world', 82, -53, 'route2'),
    ('LOST_REGION.world', 140, -54, 'corn_maze'),
    ('LOST_REGION.world', 100, -70, 'corn_maze'),
    ('LOST_REGION.world', 115, -49, 'corn_maze'),
    ('LOST_REGION.world', 97, -79, 'chateau'),      # Episc Chateau grounds
    ('LOST_REGION.world', 47, -91, 'lake_meridian'),
    ('LOST_REGION.world', 2, -86, 'lake_meridian'),
    ('LOST_REGION.world', 40, -115, 'lake_meridian'),
    ('LOST_REGION.world', 32, -69, 'route3'),
    ('LOST_REGION.world', -18, -61, 'route3'),
    ('LOST_REGION.world', 7, -64, 'route3'),
    ('COBALT_CAVE.world', 9, 30, 'cobalt_cave'),
    ('COBALT_CAVE.world', -36, 20, 'cobalt_cave'),
    ('COBALT_CAVE.world', -7, 4, 'cobalt_cave'),
]
# The way back: one fixed portal on each planet, just north of where you land.
PLANET_RETURN_PORTALS = {
    'LUNAR_PLANET.tmx': ('lunar', 16, 14),
    'SOLAR_PLANET.tmx': ('solar', 16, 14),
}


# ── Cave/HQ crossings ──────────────────────────────────────────────
# Entering/exiting a cave is a discrete entrance_id teleport (see
# ENTRANCE_DATA), not a walk across an adjacent tile the way the overworld
# crossings above are — so these are looked up by entrance_id instead of by
# tile, right when the teleport fires (see Game._do_entrance_teleport /
# _do_exit_teleport).
ENTRANCE_BANNER_NAMES = {
    'Cobalt Cave':  'Cobalt Cave',   # Route 3      -> Cobalt Cave (mouth)
    'route3_4':     'Route 3',      # Cobalt Cave  -> Route 3 (mouth)
    'route4_1':     'Route 4',      # Cobalt Cave  -> Route 4
    'cobalt_cave6': 'Cobalt Cave',  # Route 4      -> Cobalt Cave
    'shadowhq1':    'Shadow HQ',    # Cobalt Cave  -> Shadow HQ
    'cobalt':       'Cobalt Cave',  # Shadow HQ    -> Cobalt Cave
    'horizon':      'Horizon Cave', # Lake Meridian -> Horizon Cave
    'rouge_cave':   'Rouge Cave',   # Route 5      -> Rouge Cave
    'rouge':        'Rouge Cave',   # Xander Cave  -> Rouge Cave
    'rouge_town':   'Rouge Town',   # Rouge Cave   -> Rouge Town
    'rouge_cave_town': 'Rouge Cave',  # Rouge Town   -> Rouge Cave
    'rouge_volcano': 'Rouge Volcano',
    'lunar_planet': 'Lunar Planet',
    'solar_planet': 'Solar Planet',
}

# entrance_id used to get IN (world_stack[-1]['entrance_id']) -> banner name
# to show when a generic 'exit' tile pops back out. Keyed by entrance_id
# rather than destination file, since current_world_file for anywhere in
# the overworld is always 'LOST_REGION.world' regardless of which route/town
# sub-map the player is standing in. Only entrances that need a crossing
# banner on the way back out belong here — most exits (homes, gyms,
# DinoCenter, ...) intentionally show nothing. Currently empty: every
# Cobalt Cave connection now uses a dedicated entrance_id pair instead of a
# plain 'exit' tile (see ENTRANCE_DATA), so there's nothing left that needs
# this path — kept for the next building that does want an exit-side banner.
EXIT_BANNER_NAMES = {
    'horizon':      'Lake Meridian',  # Horizon Cave -> Lake Meridian
    'rouge_cave':   'Route 5',        # Rouge Cave   -> Route 5
    'rouge_volcano': 'Rouge Town',
}



def LevelXP(level):
    return (level*1.7)**2.4

def XPtoLevel(XP):
    return int((XP ** (1/2.4)) / 1.7)


# XP to level up scales with the species' base stat total (HP+Atk+Def+Spd):
# a dino at XP_BST_REF levels at the plain LevelXP rate, stronger ones need
# more, weaker ones less. XP_BST_EXP sets how strong the effect is
# (0 = off, 1 = proportional to the total).
XP_BST_REF = 450   # about the median total
XP_BST_EXP = 1.0

def base_stat_total(name):
    s = DINO_DATA[name]['stats']
    return s['health'] + s['attack'] + s['defense'] + s['speed']

def xp_to_next(name, level):
    """XP a `name` at `level` needs to reach level + 1."""
    mult = (base_stat_total(name) / XP_BST_REF) ** XP_BST_EXP if name in DINO_DATA else 1.0
    return (LevelXP(level + 1) - LevelXP(level)) * mult


def calculate_xp_gain(player_level, opponent_level, enemy_name=None, base_xp=7, state_multiplier=1.0):
    if enemy_name and enemy_name in DINO_DATA:
        s = DINO_DATA[enemy_name]['stats']
        base_xp = (s['health'] + s['attack'] + s['defense'] + s['speed']) / 50

    ratio = opponent_level / player_level
    level_factor = max(0.3, min(1.3, ratio ** 0.35))

    xp = base_xp * opponent_level * level_factor * state_multiplier

    return max(5, int(xp))

### 0.5  catching
### 0.8  wild encounters
### 0.9  trainer battles
### 1.0  rivals, gym leaders, elite 4, bosses

def is_boss_tier_trainer(trainer_data):
    """Rivals, gym leaders, and story bosses share the top (1.0) XP
    multiplier tier — everyone else (including the rank-and-file trainers
    guarding a gym) battles at 0.9. A gym leader is any 'gym' biome trainer
    that isn't ranked 'lowest' (the gym's regular trainers)."""
    if trainer_data.get('rank') in ('rival', 'boss'):
        return True
    return trainer_data.get('biome') == 'gym' and trainer_data.get('rank') != 'lowest'

##################### NATURES ##################

NATURE_BOOSTS = {
    "Hardy":    {"hp": 0.10},
    "Bulky":    {"defense": 0.10},
    "Speedy":   {"speed": 0.10},
    "Power":    {"attack": 0.10},
    "Tank":     {"hp": 0.05, "defense": 0.05},
    "Rush":     {"attack": 0.05, "speed": 0.05},
    "Balanced": {"attack": 0.05, "defense": 0.05},
}

##################### BASE STATS ##################

def HP_Base(base_hp,level, p=1.2):   # lower = more HP below Lv50 (same at 50)
    return round(base_hp * (level / 50) ** p + 10)

def Base_Stats(base, level, p=0.75):
    return round(base * (level / 50) ** p)

# Defense's level-growth exponent. Stats scale as base * (level/50)^p, and
# level/50 < 1 below Lv50, so a BIGGER p means LESS defense there (0.88 left
# defense behind attack until Lv50, ahead after). Attack/speed use 0.75.
# Every defense calc uses this — change it here only.
DEFENSE_EXP = 0.87


################## BATTLE MATHEMATICS #################

# How much each point of defense counts in Damage(). Higher = tankier dinos
# (was 0.95, then 1.0; 1.15 takes ~13% off every hit vs 1.0).
DEFENSE_WEIGHT = 1.15

def Damage(level, attack, power, defender_defense, STAB, effectiveness, random): #randoom 217-255 , STAB (1,1.5), Type Modifier (40,20,10,5,2.5)
    return ((((((((2*level / 5 + 2) * attack * power)/(defender_defense * DEFENSE_WEIGHT))/50)+2)*STAB)*effectiveness/10)*random)/255

# tesing = Damage(16,18,30,17,1.5,10,220)
# print(tesing) -----> 6.34



def type_effectiveness_value(move_type: str, defender_types):
    """
    Returns effectiveness on the same 10-based scale:
      10 -> 1.0x (neutral)
      20 -> 2.0x (super)
       5 -> 0.5x (not very)
       0 -> 0.0x (immune)
    Combine multipliers multiplicatively.
    """
    if isinstance(defender_types, str):
        defender_types = [defender_types]

    value = 10  # neutral
    for t in defender_types:
        v = TYPE_CHART_VAL.get(move_type, {}).get(t, 10)
        # Correct combination: multiply and keep result on 10 scale
        value = (value * v) // 10
    return int(value)


def stab_multiplier(move_type: str, attacker_types):
    if isinstance(attacker_types, str):
        attacker_types = [attacker_types]
    return 1.25 if move_type in attacker_types else 1.0

def random_damage_factor():
    return random.randint(217, 255)


# Critical hits: any damaging move hit (including returning hits like Rip
# Current) has a CRIT_CHANCE to deal CRIT_MULT damage. Recoil and storm/burn
# ticks (dot moves: Hail Storm, Sand Storm, Scorched, Binding Curse) never crit.
CRIT_CHANCE = 1 / 20
CRIT_MULT = 1.5


def roll_critical(power, effectiveness):
    """True if this hit is a critical. Only hits that actually do damage can crit."""
    return power > 0 and effectiveness > 0 and random.random() < CRIT_CHANCE
