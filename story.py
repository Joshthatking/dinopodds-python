# Story events are executed in sequence during a new game run.
# Each event fires once and is remembered via story_flags in the save file.
#
# Trigger types:
#   "new_game"  - fires immediately when starting a new game (use next_event to chain)
#   dict        - fires when location and/or required flags are all satisfied
#                 {"requires_flags": ["flag_a"], "location": "zone_name"}
#
# Award fields are all optional. Omit or leave empty if unused.
#
# ══════════════════════════════════════════════════════════════════
# CODED STORY SEQUENCE  (flag set → what happens next)
# ══════════════════════════════════════════════════════════════════
#
# 1. NEW GAME  →  game_intro_done
#       Intro text plays immediately on new game.
#
# 2. LEAVE HOME (first time on overworld)  →  amber_intro_done
#       Professor Amber walks up, gives eclipse warning dialogue,
#       teleports to tile (7,34) as a guard blocking the grass.
#       Eclipse overlay activates. Day/night cycle paused in eclipse.
#
# 3. CATCH THE 3 MISSING DINOS  →  encounters_unlocked
#       While Amber guards the grass entrance the player must first
#       collect dinos already visible nearby. Once the guard NPC is
#       removed (cleared by Amber lab event) encounters are unlocked.
#
# 4. RETURN TO RESEARCH LAB, TALK TO AMBER  →  amber_lab_done
#       Amber receives the dinos, rewards the player.
#       Skyy NPC is now spawned on the overworld (Route 1).
#
# 5. TALK TO SKYY ON OVERWORLD  →  (no flag yet — triggers gym sequence)
#       Skyy walks away south, gym guard is removed.
#       Eclipse ends, day/night resets.  →  gym1_accessible
#
# 6. SKYY GUARD LEAVES  →  gym1_accessible
#       Gym 1 entrance is now open.
#       Gray (rival) spawns on Route 1 for a mandatory battle.
#
# 7. DEFEAT GRAY ON ROUTE 1  →  gray_route1_done
#       Gray walks away via cutscene.
#       Skyy now appears inside Gym 1 as the gym leader.
#
# 8. ENTER GYM 1, DEFEAT SKYY  →  gym1_leader_defeated
#       Sierra Badge awarded.
#
# 9. REACH TILE X=88 IN ROUTE2.6 (CORN MAZE)  →  gym2_corn_maze_reveal_done
#       Log and Curfeu cutscene: folklore about the scarecrow/Luna, the
#       Creuws dance and flee, the scarecrow briefly glows. Log and Curfeu
#       walk off afterward.
#
# 10. REACH TILE X=88 IN ROUTE2.6  →  route26_abby_escort_done
#       Abby approaches, explains the solar panel mission, guides the
#       player from ROUTE2.6 through 2.5/2.2/2.3 to (66,-25), then joins
#       as a following ally.
#
# 11. DEFEAT THE GRUNT DOUBLE BATTLE  →  vanessa_shadow_event_done
#       Abby heals the party, Vanessa (Shadow Team Leader) confronts the
#       player, a rotating 4-dino double battle follows (Abby fights
#       alongside the player). Win or lose, Vanessa taunts and leaves;
#       Abby heals again, says her goodbyes, and departs. Night falls.
#
# 12. ENTER GYM 2, DEFEAT LOG  →  gym2_leader_defeated
#       Earth Badge awarded. (Gym 2's guard only clears once
#       vanessa_shadow_event_done is set — see _maybe_add_gym2_blocker.)
#
# 12b. EXIT GYM 2, SAM GIVES SURF  →  sam_surf_intro_done
#       Sam (Gym 3 leader) waits at (63, -65) beside the Gym 2 exit,
#       introduces himself, unlocks Surf (surf_unlocked), then walks to
#       (55, -69) and disappears (see Game._check_sam_surf_intro).
#
# 13. BEAT GYM 2, CROSS INTO ROUTE 3 AT (33, -65)..(33, -59)  →  gray_route3_done
#       Rival Gray's rematch. Input pauses, Gray walks in from 7 tiles to
#       the player's left, dialogue plays, then a battle: Chomper (18),
#       Prowscar (19), Sortle (20), leading up to the evolved form of the
#       starter that counters the player's — same counter-type trick as
#       Gray's first battle (see Game._maybe_add_gray_rival /
#       _start_gray2_route3_cutscene), just level 21 and evolved this time.
#       Win or lose, Gray walks off 7 tiles to the left.
#
# 14. POWER PLANT TAKEDOWN  →  pp_eclipse_reveal_done
#       Skyy pulls the player into the Power Plant to investigate the
#       disruptions: a scripted grunt1/grunt2 double battle alongside Skyy,
#       then inside POWER_PLANT_IN3 the elite pp_grunt_a/pp_grunt_b pair
#       (sequential single battles) — only that inner pair is required to
#       finish the quest (see Game._pp_all_battles_done). Winning both
#       makes them teleport away in a black flash. Exiting the Power Plant
#       afterward, Skyy and Abby are already waiting together outside (the
#       Power Plant's own guard grunt is gone by then); one more step
#       triggers their dialogue — Amber's warning, Skyy's "I should have
#       known this was a trick," three yellow solar flares, eclipse mode
#       forcibly activating, and Skyy's closing line sending the player to
#       the Cave Jet — after which both walk off toward Cobalt Cave for
#       good (see Game._start_pp_exit_reveal_cutscene onward).
#
# 15. SHADOW GROUP CONFRONTATION  →  shadow_confrontation_done
#       The moment the player next enters Cobalt Cave, Abby, Skyy and Gray
#       are already standing in COBALT_CAVE1 — crossing either of two tiles
#       just inside the room force-walks the player up to the group (input
#       blocked) for a scripted talk: Gray explains Curfeu went alone into
#       the Shadow Group's makeshift base, Skyy worries the leaders are
#       tough, Abby volunteers to hold the cave's entrance and sends Gray to
#       watch the other one while Skyy and the player go back Curfeu up.
#       Gray and Abby then walk off and take up permanent guard posts —
#       Gray teleports to the Route 4 side of the cave, Abby stays within
#       COBALT_CAVE1 — while Skyy is left standing by, since where he/the
#       player go to find Curfeu next isn't built yet (see
#       Game._check_shadow_confrontation_trigger onward).
#
# 16. SHADOW HQ (Skyy + Curfeu vs. Vanessa/Emerson, Cobaltion)  →  shadowhq_event_done
#       See the step-by-step flag chain above Game._advance_shadowhq_event.
#       Ends with the Twilight Lunar Shard left where Cobaltion stood.
#
# 17. SURF SHACK PREPARATION  →  surf_shack_prep_done
#       Cade, Curfeu, Skyy and Abby wait in SURF_SHACK.tmx (Palm Port).
#       Walking in, Cade greets the player, who is force-walked to (10,6)
#       for a locked talk about the lunar shard and the lunar dino Deimo.
#       Curfeu, Abby and Skyy walk out one by one, Cade says he'll be
#       waiting at the Rouge gym, then leaves too (see
#       Game._check_surf_shack_prep onward).
#
# 17a. ROUGE CAVE BOULDER  →  rouge_boulder_fallen
#       Crossing y=-6 (x 32..38) in ROUGE_CAVE.world, or x=39 (y -5..-1)
#       when coming up from the lower cave, brings a giant boulder
#       down on (43,-5)-(45,-2). Two loose rocks plug the ways around it, so
#       the only way on is the ladder down to Xander Cave. It all stays put
#       until rouge_boulder_cleared is set (17c). Skipped if Xander was
#       already met (see Game._check_rouge_boulder onward).
#
# 17b. CHAMPION XANDER (Xander Cave, under Rouge Cave)  →  xander_cave_done
#       Walking up the corridor (y=-3) pans to Xander, surrounded by
#       Malmallows; two of them jump the player (double battle, Lv 20).
#       Winning puts malmallow_a/b in defeated_trainers and they run off;
#       then the two attacking Xander run down for a second double battle
#       (Lv 22, malmallow_c/d). After that the last four close in on Xander,
#       his Drafyton scares them off with Dragon Zenith and the player walks
#       up to meet him (see Game._check_xander_scene onward). Losing a battle
#       resets only that battle.
#
# 17c. XANDER CLEARS THE PATH  →  rouge_boulder_cleared
#       Back in Rouge Cave after 17b, stepping on (37..39, -1) has Xander and
#       Drafyton walk up behind the player, crush the boulder and leave for
#       Palm Port. They're gone from Xander Cave from then on (see
#       Game._check_rouge_clearing onward).
#
# 17d. XANDER'S FAREWELL  →  xander_egg_given
#       From 17c on Xander stands on the Palm Port pier (-112,-36).
#       Talking to him gives the Iridescent Egg, then he walks to the boat and
#       is gone for good (see Game._maybe_add_xander_pier onward).
#
# 17e. DRAFY HATCHES  →  drafy_hatched
#       At the top of the Rouge Volcano (ROUGE_VOLCANO.tmx, entered from
#       ROUGE_TOWN4) the Iridescent Egg can be dropped into the lava. Drafy
#       flies out and joins the party (see Game._interact_volcano onward).
#
# 18. HORIZON CAVE GUARDIAN (Josh)  →  josh_defeated
#       Josh stands at (9,3) in HORIZON_CAVE1, blocking the "cele" entrance
#       to HORIZON_CAVE.world for the whole game. Before Game.JOSH_UNLOCK_FLAG
#       (gym3_rematch_defeated — all 3 gym rematches done) he just turns the
#       player away; after
#       it he battles (Skolt/Ghoslink/Scarlust/Drafyton/Vusion, Lv 38-41). Winning makes
#       him walk out of the cave and disappear (see Game._interact_josh).
#
# ══════════════════════════════════════════════════════════════════

STORY_EVENTS = [
    {
        "id": "game_intro",
        "trigger": "new_game",
        "messages": [
            "Welcome to the world of DinoPodds!",
            "Ancient creatures unlike anything you've seen roam this land.",
            "As a trainer, you'll explore, battle, and catch DinoPodds.",
            "Good luck out there. Your adventure begins now!",
        ],
        "award_items": {},
        "award_coins": 0,
        "award_dinos": [],
        "sets_flags": ["game_intro_done"],
        "next_event": None,
    },

    # ── Future events ──────────────────────────────────────────────────────────
    # Uncomment and fill in as the story develops.
    #
    # {
    #     "id": "first_town",
    #     "trigger": {"requires_flags": ["game_intro_done"], "location": "town_zone"},
    #     "messages": ["You've reached the first town!", "..."],
    #     "award_items": {}, "award_coins": 0, "award_dinos": [],
    #     "sets_flags": ["first_town_visited"],
    #     "next_event": None,
    # },
]


# ══════════════════════════════════════════════════════════════════
# QUEST_LOG — the player-facing quest list (i menu -> Objectives ->
# Quests tab). Each entry is (label shown once done, story flags); a
# quest counts as complete when any of its flags is True. Unfinished
# quests show as "???", so labels only appear after they're earned.
# ══════════════════════════════════════════════════════════════════
QUEST_LOG = {
    'main': [
        ("Begin your journey",                 ('amber_intro_done',)),
        ("Find the 3 missing dinos",           ('encounters_unlocked',)),
        ("Return the dinos to Amber",          ('amber_lab_done',)),
        ("Battle Gray on Route 1",             ('gray_route1_done',)),
        ("Defeat Gym Leader Skyy",             ('gym1_leader_defeated',)),
        ("Uncover the Corn Maze secret",       ('gym2_corn_maze_reveal_done',)),
        ("Escort Abby through Route 2",        ('route26_abby_escort_done',)),
        ("Investigate the solar panels",       ('vanessa_shadow_event_done',)),
        ("Defeat Gym Leader Log",              ('gym2_leader_defeated',)),
        ("Learn to Surf from Sam",             ('sam_surf_intro_done',)),
        ("Battle Gray on Route 3",             ('gray_route3_done',)),
        ("Take down the Power Plant",          ('pp_eclipse_reveal_done',)),
        ("Confront the Shadow Group",          ('shadow_confrontation_done',)),
        ("Raid the Shadow HQ",                 ('shadowhq_event_done',)),
        ("Prepare at the Surf Shack",          ('surf_shack_prep_done',)),
        ("Defeat Gym Leader Sam",              ('gym3_leader_defeated',)),
        ("Rescue Champion Xander",             ('xander_cave_done',)),
        ("Win the Skyy rematch",               ('gym1_rematch_defeated',)),
        ("Win the Log rematch",                ('gym2_rematch_defeated',)),
        ("Win the Sam rematch",                ('gym3_rematch_defeated',)),
        ("Defeat Horizon Cave's guardian",     ('josh_battle_won', 'josh_defeated')),
        ("Claim the Celestial Solar Shard",    ('celestreeyl_done',)),
    ],
    'side': [
        ("Get Repels from Carrie",             ('carrie_repels_given',)),
        ("Wake the Corn Maze scarecrow",       ('scarecrux_awakened',)),
        ("The Lanterns in the Corn",           ('lanterns_rewarded',)),
        ("Deliver Debby's package to Mom",     ('package_delivered',)),
        ("Trade with the Collector",           ('collector_traded',)),
        ("Trade Luka a Ghoulflame",            ('luka_traded',)),
        ("Face Deimo on the Lunar Planet",     ('deimo_done',)),
        ("Face VY on the Solar Planet",        ('vy_done',)),
    ],
}


# ══════════════════════════════════════════════════════════════════
# QUEST_STEPS — ordered milestones for the Sandbox quest-debug menu
# (Ctrl+Q). Selecting a step sets its flag (and every earlier step's
# flag) True and every later step's flag False, so it can jump either
# direction. "defeated_trainers"/"badges"/"extra_flags" are applied
# cumulatively the same way. See the CODED STORY SEQUENCE comment above for context.
# ══════════════════════════════════════════════════════════════════
QUEST_STEPS = [
    {
        "id": "game_intro_done",
        "label": "1. New Game Intro",
        "flag": "game_intro_done",
    },
    {
        "id": "amber_intro_done",
        "label": "2. Left Home - Amber Intro",
        "flag": "amber_intro_done",
    },
    {
        "id": "encounters_unlocked",
        "label": "3. Collected 3 Dinos - Encounters Unlocked",
        "flag": "encounters_unlocked",
    },
    {
        "id": "amber_lab_done",
        "label": "4. Returned Dinos to Amber",
        "flag": "amber_lab_done",
    },
    {
        "id": "gym1_accessible",
        "label": "5. Talked to Skyy - Gym 1 Accessible",
        "flag": "gym1_accessible",
    },
    {
        "id": "gray_route1_done",
        "label": "6. Defeated Gray (Route 1 Rival)",
        "flag": "gray_route1_done",
        "defeated_trainers": ["gray"],
    },
    {
        "id": "gym1_leader_defeated",
        "label": "7. Defeated Gym 1 Leader (Skyy)",
        "flag": "gym1_leader_defeated",
        "defeated_trainers": ["skyy"],
        "badges": ["sierra"],
    },
    {
        "id": "gym2_corn_maze_reveal_done",
        "label": "8. Corn Maze Reveal (Log & Curfeu)",
        "flag": "gym2_corn_maze_reveal_done",
    },
    {
        "id": "route26_abby_escort_done",
        "label": "9. Abby Joins - Route 2.6 Escort",
        "flag": "route26_abby_escort_done",
    },
    {
        "id": "vanessa_shadow_event_done",
        "label": "10. Solar Panel Investigation - Defeated Vanessa",
        "flag": "vanessa_shadow_event_done",
        "defeated_trainers": ["grunt1", "grunt2", "vanessa"],
    },
    {
        "id": "gym2_leader_defeated",
        "label": "11. Defeated Gym 2 Leader (Log)",
        "flag": "gym2_leader_defeated",
        "defeated_trainers": ["log"],
        "badges": ["earth"],
    },
    {
        "id": "sam_surf_intro_done",
        "label": "11b. Sam Gives Surf (Outside Gym 2)",
        "flag": "sam_surf_intro_done",
    },
    {
        "id": "gray_route3_done",
        "label": "12. Defeated Gray (Route 3 Rematch)",
        "flag": "gray_route3_done",
        "defeated_trainers": ["gray2"],
    },
    {
        "id": "pp_eclipse_reveal_done",
        "label": "13. Power Plant Takedown",
        "flag": "pp_eclipse_reveal_done",
        "defeated_trainers": ["grunt1", "grunt2", "pp_grunt_a", "pp_grunt_b", "pp_grunt_c", "pp_grunt_d"],
    },
    {
        "id": "shadow_confrontation_done",
        "label": "14. Shadow Group Confrontation",
        "flag": "shadow_confrontation_done",
    },
    {
        "id": "shadowhq_event_done",
        "label": "14b. Shadow HQ - Cobaltion & Lunar Shard",
        "flag": "shadowhq_event_done",
        "defeated_trainers": ["hq_grunt_b", "vanessa_hq"],
    },
    {
        "id": "surf_shack_prep_done",
        "label": "14c. Surf Shack Preparation",
        "flag": "surf_shack_prep_done",
    },
    {
        "id": "gym3_leader_defeated",
        "label": "15. Defeated Gym 3 Leader (Sam)",
        "flag": "gym3_leader_defeated",
        "defeated_trainers": ["sam"],
        "badges": ["aqua"],
        "extra_flags": ["gym_rematches_unlocked"],
    },
    {
        "id": "xander_cave_done",
        "label": "15a. Met Champion Xander (Xander Cave)",
        "flag": "xander_cave_done",
        "extra_flags": ["rouge_boulder_fallen"],
        "defeated_trainers": ["malmallow_a", "malmallow_b", "malmallow_c", "malmallow_d"],
    },
    {
        "id": "rouge_boulder_cleared",
        "label": "15a2. Xander cleared the path to Rouge Town",
        "flag": "rouge_boulder_cleared",
    },
    {
        "id": "xander_egg_given",
        "label": "15a3. Xander gave you the Iridescent Egg (Palm Port)",
        "flag": "xander_egg_given",
    },
    {
        "id": "drafy_hatched",
        "label": "15a4. Hatched Drafy in the Rouge Volcano",
        "flag": "drafy_hatched",
    },
    {
        "id": "gym1_rematch_defeated",
        "label": "15b. Gym 1 Rematch - Defeated Skyy",
        "flag": "gym1_rematch_defeated",
        "defeated_trainers": ["skyy_rematch", "gym_trainer_a_rematch", "gym_trainer_b_rematch"],
    },
    {
        "id": "gym2_rematch_defeated",
        "label": "15c. Gym 2 Rematch - Defeated Log",
        "flag": "gym2_rematch_defeated",
        "defeated_trainers": ["log_rematch", "gym2_trainer_a_rematch", "gym2_trainer_b_rematch",
                              "gym2_trainer_c_rematch", "gym2_trainer_d_rematch"],
    },
    {
        "id": "gym3_rematch_defeated",
        "label": "15d. Gym 3 Rematch - Defeated Sam",
        "flag": "gym3_rematch_defeated",
        "defeated_trainers": ["sam_rematch", "gym3_trainer_a_rematch", "gym3_trainer_b_rematch"],
    },
    {
        "id": "josh_defeated",
        "label": "16. Defeated Josh (Horizon Cave Guardian)",
        "flag": "josh_defeated",
        "defeated_trainers": ["josh"],
    },
    {
        "id": "celestreeyl_done",
        "label": "17. Celestreeyl - Celestial Solar Shard",
        "flag": "celestreeyl_done",
    },
    {
        # Picking up the shard rolls the credits; jumping here also marks the
        # shard collected (see Game.apply_quest_step). Turns on the
        # post-credits celestial portals.
        "id": "credits_done",
        "label": "18. End Credits - Celestial Portals",
        "flag": "credits_done",
        "extra_flags": ["credits_wakeup_done", "mom_ending_done"],
    },
]
