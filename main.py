import os
import paths
os.chdir(paths.BASE_DIR)   # assets/ paths are relative — works from any launch folder and in the .exe

import pygame
import pytmx
import config
from game import Game


if __name__ == '__main__':
    game = Game()
    game.run()


## add symbols for stats!

#### make an active spot, different highlight in party preview, allow switching from party screen overworld, always comes out first, maybe add a 2nd active for doubles?


###  also a button to switch to active in party, also evolution logic

######  xp screen that shows stats boosted with current + and then new 
# then add attack and defense logic for moves,
# finally add sequential turns where the wild dino chooses random moves 

#after all of that we can add more art work for transitions maybe and idle animations in party / encounters
# then learn how to add new NPC's that have dialogue for battles
# also begin adding triggered events based on location and order of things

#### THINGS TO ADD FOR BATTLES
## 1) no xp if fainted at end of battle COMPLETE
## 2) make xp for leveling up more;; -- or award less xp! - COMPLETE for now
## 3) be able to swap and it count as a turn, same for a failed catch attempt  -- COMPLETE

## 4) Evolution logic after battles 
## 5) Moveset logic for when you have 4 and can learn a new one
## 6) Moveset randomness set for WILD encounters based on level (amount of moves + which moves)
## 7) Build DinoCenter for healing -- logic half done, design not
## 8) Add Trainer Sprites around map for battles - this includes LOS detection, facing when speaking, battle animation, trainer moveset, no dinopod during battles, currency system
## 9) Encounter Trainer Animation, ball thrown and catch animation
## 10) Build Assets for First and Second Gyms and Towns 

#8/22 - enemy turn after failed catch attempt
#8/23 - worked on adding idle animations to party preview and start of encounter -- fix encounter animation
#8/27 - Dinopodd throw and open animation for catching
#8/30 - Fixed Encounter Animation, added all colors and adjusted type effectiveness, Switch turn after swapping DINO
#8/31 - Evolution Logic - COMPLETE ----  also soon need logic for choosing moves when at 4 already 

################## April 2026 - Claude Assistance ##############
#4/28 - Rewrote code to clean up, fixed encounter messages in left box, fixed sizing, attempted to resolve sprite location in encounter
#5/3 - TILED CONVERSION - new map built in tiled with deviantart assets - Layers 4>= render above player, collision = FALSE
#5/4 - .WORLD and folder reorganization for TILED, GYM 1 almost - COMPLETE
#5/4 - Cont.
# battle mechanic dialogue = TYPED, health bar slide - COMPLETE
# Movement logic - stop moving after encounter / move only direction already facing - COMPLETE
# New map SPECIFIC ENCOUNTER LOGIC - COMPLETE in data.py
# Adjust CUSTOM Encounter size logic - COMPLETE in config.py
# NPC addition, Sprite sheet logic, npc interaction + walking up to battle logic - COMPLETE

#5/5
#NPC bug fix on dinos in battle, show icon of # of dinos now and when fainted
#DIALOGUE - adjust where it forces you to interact to go to next line, when you interact before done typing it goes to end of message then you must interact again
#fix xp gain until after dino is defeated to show and add to xp bar
#ENTRANCE metadata teleport to interior.world and have set place for each teleport
##### ENTRANCE - create Object layer, make rectangle over entrance, put string entrance_id = home 

#5/6
### FIX EXIT AND ENTRANCE on JET HOME - COMPLETE
#Dino center complete with teleport
#5/7
#Day/Night Cycle - COMPLETE

#5/8
#3 Starter spawns and pick up functions! - COMPLETE
#HEALING center and purchasing items center with NPC and dialogue logic - COMPLETE
#Sprite sheet with DC center assets and dinopod fixed for pick up and for DC animation - COMPLETE
#Eclipse mode BOOL - COMPLETE
# BATTLE Damage flashing indicator animation - COMPLETE

#5/9
#FIXEDBUG - spam j in battle no longer freezes game - COMPLETE
#Add speed in battle to determine order - COMPLETE
#PC system and swapping order - COMPLETE
#fix xp diminishing returns and overall state multipliers - COMPLETE
#fix battle perspectives - COMPLETE
#Added Trainer Card - COMPLETE
#Add number of items and confirmation at DC Mart- COMPLETE

#5/10
#MOVE ABILITIES and text/icons - COMPLETE
#Add a DEFEND button in battle separate from moves 3 total uses, can only use once every other turn - COMPLETE
#Block menu ability when challenged to battle  and items and running - COMPLETE
#Types of Ranks for trainer battles, set up moves when user defends 20-50% of the time to punish 15/25% for piercing defend - COMPLETE

#5/11
#NEED to fix index out of range - pc box storage when having one dino left, bug occurs during start menu party being opened after
#DOUBLE BATTLES - COMPLETE
#Add Sprinting - COMPLETE
#Add text of xp earned in doubles - COMPLETE
#adjust XP again to prevent 0 in large gaps of levels - COMPLETE* too much xp,

#5/12
#Fix double battle screen + add Floravel and Prowscar - COMPLETE
#FIX Defend order always being first and not carrying over to 2nd turn - COMPLETE
#add type chart to read in dinocenter by pc - COMPLETE

#5/13
#Add more trainers to route 1 - COMPLETE
#Adjust xp, make it less rewarding overall by a little-medium - COMPLETE
#Fix bug where dinos are spawning on the dotted grass - should only be encounter grass - COMPLETE

#5/17
#add natures just one per stat (increases by 10%) - COMPLETE
# how to start sequential story and with save and new adventure screen at start after intro
#Night mode and Eclipese mode overlay in battles - COMPLETE

#5/18
#add dinopods to route 1 and 1.2 for player to catch dinos - COMPLETE
# adjust darkness levels (-) for night and eclipse mode in battles, also fix bag - COMPLETE
# Research Lab + Event 2 Returning dinos to professor - COMPLETE

#5/20
# Move Menu for  more than 4 moves in party - COMPLETE
# Dinodex to menu - COMPLETE

#5/21
#Added Space background for event 0 introduction to story - COMPLETE
#Added gym block guy till after speaking with Skyy in Route 1.4 - COMPLETE
#Skyy in Route 1.4 big story dialogue and back to Daytime! - COMPLETE


#5/23 
#Double battle visual glitch fixed - COMPLETE
# Bullicorn added - COMPLETE
# Gray rival battle after speaking with skyy event - COMPLETE


#5/24
# Gym 1 battle sequence and Badge - COMPLETE
# FIX: saving saves dinos but offsets position and resets battles
# FIX: make sky force end battle dialogue after rewarding badge - COMPLETE
# Fix text coming off dialogue box screen sometimes - COMPLETE

#Fix double battles visual glitch still
#Fix Items respawning after teleporting - COMPLETE
#Fix order of dinos when selected in party, first alwasy goes first - COMPLETE

#5/25
# Fix spawns route2 - COMPLETE

#5/26
# added white box around ! in encounters - COMPLETE
# Adjust xp scaling for party size 2x - 1.5 active, 1.33,1.25,1.1,1.0 - COMPLETE
# When game is saved and continued from menu, current day/night/eclipse is saved - COMPLETE
# When walking into houses or Dinocenters or gym, trainer battles should always be false - COMPLETED
# skyy bump bug - COMPLETED
# gray facing - COMPLETED
# Added grunt battle to Route2 - COMPLETED
# Adjust size of text on moves in move box - COMPLETE

#5/27
# Fix glitch if dino faints but front of party wastes turn
# Fix visual glitch on gym trainer with wrong dino - same for rival make sure order of dinos and png is correct - COMPLETE
# Allow users to hit i in battle over move to see info - COMPLETED
# Fix glitch where moves and visual of move is saved after switching - COMPLETE
# Adjust xp gains again lower xp scaling with party, 1.5x active, 1.25, 1, .85. .75 also apply this logic if a dino faints
# Add swap training for xp gains 

#6/19!
# Add Drafyton to game! 

#6/22
# XP rework , more xp and less floor on lower level, higher level drop off

#6/24
# Auraliz/Voltzbee into game!

#6/25
# ADD a section in the dinodex of weaknesses, and resistances to each dino with colorful icons and text
# Added Teamtwood and Tygrafire
# Need to make the stats not be linear to level 50 base stats, let them be exponential and fade slower towards 50
# BUFF STARTERS

#6/26
# Fixed lightning in type val
# Bouldava
#  Nerf Luna - moved moves around

#6/28
# Added Ghoulflame
#lower xp gain a little for on level dinos or higher, lower multiplayer slightly on rival 
#DEFENDER DEFENSE *.95 to make attacks more effective ---**** CHANGE IF NEEDED
# Route 1.4 Lore added

#6/29
#Reduce xp share xp per size of party
#adjust moves early game (Teamtwood/Bullicorn/Voltzbee)
# TygraFlare - design and name change
# added Scarecrux
# ROUTE 2 expansion
# 15% -> 10% ENCOUNTER RATE

#6/30
#TOWN 2 - Elder Town 90% complete 
#CORN MAZE - 90% Complete

#7/20
#Move grunt battle to route2.4 - night time transition afterd
# SANDBOX mode - crtl + z = teleport coords
# All trainers in route2
# Block Gym 2
# Dinopods in wild route 2
# Rockull added
# Block route 2 before gym 1 completed
# SANDBOX MODE - ctrl + q - view quests and skip to them

#7/22
# NEW DINOs - Cyflactus/Prickly
# FIX route 2 blocker - make universal function

#7/23
# TYPE CHART CHANGES
# Defense slower than rest of stats on level up
# Attack stat is more impactful
# Finally fixed blocking logic
# Curfue, log, cafe sprites --. chibi scarecrux
# Adding overworld scarecrux event before gym2 
# Gourdecrux fusion --> later game

#7/24
#New battle route 2 before gym 1
# Crtl + n for night mode in sandbox mode
# Xp scaling to be slower at higher levels (xp to level up change not earned)
# Corn maze spawns, specific day and night and encounter rates

#7/25
# Scarecrux into Gourdecrux Transformation at night at 2nd obelisk in corn maze
# Corn Field Scarecrux cutscene 
# Abby event after corn field - guides down to the solar panels
# Grunt and Leader vanessa double battles - lore expanded
#switch night time force to be on when abby leaves

#7/26
#Added one  more trainer battle in end of route 2

#7/27
#FIX night mode after solar panel quest -- COMPLETE (already forced in _finish_vanessa_event)
# Force the grunts to only appear after corn maze quest -- COMPLETE
# FIX dialogue, make all dialogue smaller font and scrollable so it is cohesive
# add to bottom left of text above the name of speaker in dialogue small front image of the speaker  w
# Wire in Gym2 in Elder town! leader and gym trainers
# Add 5 second rectangle top left that introduces you to a new route/town

#8/12
# ROUTE 3 and LAKE MERIDIAN Added!


# ABBY Lizard did not spawn until 3 turns later
# GRAY picture frame did not pop up till after battle
# NEEDS - to design route 3 -> Gym 3 Coastal Town
# Add more solar panels south of route, lake front with some evidence of snow north of route(small section)
# Small Cave to traverse before reaching Coastal Town
# add battle transition animation and ball catching and move animations
# fix skyy not being at gym immediately after rival battle
# make rival disappear after battle, make trainers who move go to original location after entering building


# Need to edit gym badges, add all dinos to gym1
# Need to add teleport for each house then gym1 fin. #add traits one for each dino family
# event triggers, interactions (pick up, read, surf) , teleport on entrance, map for buildings
# battle animation for attacks
 
 #8/23
 # Power Plant
 # Cobalt Cave
 # Route 4.1
 # Connecting entrances and exits
 # ShadowHQ1  
 # Add map notations when crossing into cave and routes


#8/26
# PALM PORT COMPLETE
# MAP WAS LAGGING -> Added chunk loading

# NEED - fix entering cobalt cave from route 4 spawn
# NEED - add spawns and levels for all grass, figure out water surfing
# NEED - add events for part 3, add trainer battles in corn maze

#9/1
# 4 Trainers in Corn Maze
# Route 3 - Lake Meridian, Cave Spawns - Power Plant SPAWNS

#9/2
# Inside power plant
# Gray rival battle 2
# Skyy and Abby at Power plant
# no NIGHT mode during eclipse
# make player take one step forward after exiting power plant for abby and skyy dialogue

#9/8
# Bug fixes and optimizations

#9/9
#typhoonray and colbaltion/Volkit overworld sprites
# Begin Cave sequence  


#10/5
#Battle for the lunar shard COMPLETE
#GYM 3 complete
# SURF LOGIC AND ABILITY POST GYM 3 active -- update, after gym 2
# ANIMATIONS COMPLETE - moves.py and surf.py
# mom and barley in home, heals whenever home

#10/7
#Ball catch animations and rates dependent on health%, level and stats
#Grass animations + water movement when nearby

#10/8
# Title Screen Animation
# fix grass animation
# add water spawns
# fix certain paths, collisions

#10/14
# sharka/deimo/VY added
#Surf Shack Preparation
#Eternal Darkness/Infinite Light 

#10/16
# Stormulus & Lavaleo
# Abby and Gray House
# Lantern Side Quest in Corn Maze/Elder Town - for solar flare TM

#10/17
# Pectura 
# Lanterns - 5 -> 3 instead
# ALL buildings created
# Debby Package to Mom side quest - Leaf Ultima
# Sierra Town Pectura -> Rhysnow Trade
# Ghoslink
# HORIZON_CAVE -> spawns and Josh Battle, and Celestreeyl encounter
# Battle transition for wild encounters and battles 

#10/18
# Celestial Solar Shard
# Battle Transition, dinopod thrown out and opp slides in from the left 
# Add an Objective button on i menu - notepad with left side saying OBJ and right side saying Completion
# Organize ANIM/ .py files
# Add Sam dialogue after defeating him 
# GYM REMATCHES
# BLOCK horizon cave until after gym 3, then Josh after rematches
# SOUND FX? - adjust volumes, make Options in i menu allow to turn off sound effects toggle and or music toggle, and adjust volume 1-10
# Add Eternal Blue TM Lake Meridian
# Randomizer MODE 
# Nuzlocke MODE 
# CREDIT SCENE - after picking up Celestial Solar Shard
# RUIN lake meridian 
# SOUND FX - events 
# fix badges on the Trainer Card
# DEFENSE scale level^.9 to level^.88
# NERF damages on high moves
# NEW battles in Palm Port
# Repel gift in corn maze house
# haunted mansion in Elder Town ???
# build moat area north of corn maze
# Fix type chart
# Aether background encounter for Horizon Cave/water background for water
# REWORK INFINTE LIGHT ANIM
# NERF MOVES only like 5 moves above 100, most are capped at 80

#10/19
# NPCs in towns for extra Lore
# write outside horizon cave spawns to force it to work
# add controls mapping for both regular and sandbox in options
# add random overlay of iridescent faint lights that appear around the water and horizon cave in Lake Meridian
# Browler + Scarlust
# DINODEX REORDER
# 1: Floravel 2: Palidian 3: Volkit 4: Tygraflare 5: Corlave 6: Anemamace 7:Bullicorn 8:Voltzbee 9:Teamtwood 10:Creuw 11:Luna 12:Pectura 13:Browler 14:Netaslam 15:Netyrant 16:Chomper 17:Sortle 18:Frostle 19:Prickly 20:Cyflactus 21:Ghoslink 22:Prowscar 23: Scarlust 24: Ghoulflame 25:Typhoonray 26:Stormulus 27:Roxer 28: Rockull 29:Bouldava 30:Auraliz 31:Rhysnow 32:Rhinecicle 33:Magnecrab 34:Skolt 35:Seasoo 36:Sharka 37:Sharktastrophe 38:Lavaleo 39: Scarecrux 40:Gourdecrux 41:Vusion 42:Drafyton 43:Cobaltion 44:Celestreeyl 45:Deimo 46:VY 
# Quests tab for progression
# Lunar and Solar Planet
# VY/Deimo Event post credits - portals spawn 25 tile sound cue
# Dinodex stat filters to check stats
# Every audio created or using mine
# PARTY MENU CLEANED UP 
# MASSIVE PLAYTHROUGH FIXES - double battles, defend, move balancing, textures, xp share (nerf), size fixes
# TRAILER



#10/20
# Lock Gamemodes behind beating game(sandbox too)
# add unlock menu - CTRL + J + K - sand/random/nuz
# lightning neutral - dark | ice neutral to aqua

#10/21
# Alpha v0.1 Pre release windows/mac on github releases
# Playthrough #2
# Fix some animations (dreadthorn/flameshatter/fossilbreak)
# Gray rival battle #2 had wrong starter
# abby buff
# 

# PLAYTHROUGH NOTES
# Sam rematch is very hard, need some more battles to level up

# Alpha v0.2
# Leveling xp is little slow for other dinos, might be perfect though
# A lot of dinopods now in the game
# too many swift sneak users
# abby glitch got stuck at tree at solar panels, also needs level buff
# Gray 2nd battle has wrong starter!
# Snowy Grass isnt doing the grass animation
# Snowy Grass by lake meridian is water spawns now and not ice spawns, top part
# Fix descriptions of dinos
# Add lunar shard mention in power plant
# add some repels on ground
# SOFT LOCK FOUND! - if you lose battle in cobalt cave you cannot re enter!

# 10/22
# Alpha v0.3 changes
# Make Temporal Pincer (ice) and Dust Devil (rock) Moves - they hit for 50 and then at the end of the next turn come back around and hit for another 50 , show the animation of it coming bback to the user at the end 95% accurate
# 3 Grunt battles before shadow HQ
# more npc dialogue 
# Eclipse mode blackouts buildings
# Abby dialogue mentions blackout in beginning
# Fix descriptions
# ADD A BRIEF NO INTERACTION PERIOD when choosing your first dino, and an are you sure, yes no when talking to professor amber choosing one of the 3 dinos

# BUFF Vusion and Gourdecrux defense

#10/27
# need to fix mac version
# fixed starter town amber area
# vusion stat changes

#11/2
# Quick spawn adjustments
# MAC issue fix v1
# MAP?

#ALPHA COMPLETE

# BETA - BEGIN FULL GAME DEV 
#11/5
# Toggle Screen Dimension Normal/Large  
# Eternal Blue/Leaf Enigma/Solar Flare animation Updates

#11/6
# Add Mayvoid,Malmallow,Mallowking, Frynx, Crystalynx, Relucturen
# BALANCING - buff luna/browler/netyrant/seasoo/magnecrab/sharktastrophe
# MOVES - swap Hyperfrost:Freeze Blast - Singularity/Supernova

# NEW DINO
# Axolotyl aqua ancient, dragonlike with black,pink, dark blue colors, dragonback scales armor, 


#12/8
#Alphav0.6
# NEW DINO
# Axolotyl aqua ancient, dragonlike with black,pink, dark blue colors, dragonback scales armor, 
# Supernova to Tygraflare and Scarlust
# adjust cost of items
# adjust catch rate, minimum and maximum
# 2x Speed!!!
# Short forced controls view and rebind

#12/9
# ANIMATIONS - Lava Burst/Archaic Aura/Sky Scorch/Dragon Zenith
# Make voltzqueen slimmer and smaller but keep overall design

#12/11
#NEW PC!!!
#Voltzqueen, Bullu, Gartunis
# NEW DEFENSE HP - 1.2 HP, defense exp .87, defense weight 1.15 - GOAL, make less one shots in late game
# re order dinodex and add in many new evos

#12/14
# Added Xander, malmallow sprites, Ghoulmage evo, Laviathan evo
# Added confirmation on key binds + adjust hard coded keys
# Adjust some spawns and rates
# Adjust some stats, and evo levels, moves
# Going to add Xander intro in rouge cave event with Malmallow swarms, and boulder crash event, 

#12/15
# Bouldava evo
# Drafy lower evo
# New backsprite for laviathan
# New UI for typing advantages and resistances in menu
# New UI for typing of enemy and player dinos in battle
# Fix moves like Hail storm and Rip Current to affect all dinos even if first one faints, effect is applied
# Edit some stats and evos
# Add new item categories
# Drafy Egg png

#12/16
# Testing walking behind a player DINOS - Drafyton
# Add a dinopod throw animation when switching in battle
# Trainers in Rouge Cave + More malmallows in battles
# Xander destroys the boulder and at palm port pier gives you iridescent egg - will make it to where it will only hatch once put in the Rouge Town Volcano
# ROUGE TOWN 
# Volcano walkway, new POV, Egg hatch sequence

#12/17
# Stat adjustments, Vanessa Team change
# Lava Pools area with spawns

#12/20
# Route6_1
# Finishing Rouge Town
# Add music for Route 5, Route 6, and the volcano - theatrical japanese, Rouge Town - japanese chill theme
# Need to make lifesteal moves better - 25% of your total HP
# 6 dinos in party
# fixed glitch catch spot in corn maze water 6

#12/22
# MOVESET REWORK
# SHINIES?

#12/23
#Tsunami + Tsukito - early game spawn
#Adjusted spawns
# ALL MOVESETS REWORKED

#12/24
# MOVE ANIMATION UPDATES - Primal Rage, Momentum, Wave Dash
# Field affects in center top of screen
# New trainer on route 1
# Yetiwoo
# Stat changes to draxolotyl, laviathan, crystalynx


# Make dinos do more damage early game less late game


#IDEAS FULL GAME
# Add a new cute dino that when evolves is majestic and powerful
# add in ice mountain area a top area that is all auroua lights and is where mayvoid creates gray dark matter shard
# Find Xander in Rouge cave when a big boulder crashes blocking path, go to the ladder and find him in a lower level surrounded by malmallows, defeat a couple of them and then it walks with you to the boulder and breaks it
# he gives lore there








# IDEAS
# Need to finish Browler, Gartunis/Relucturen, Stagnetic, Panthyr/Vlyth, Prowscar evo, Brishton
# add more lore and suspense for the plot

# after the eternal darkness, have red emergency lights throughout the region

# OLD LAKE_MERIDIAN7 prophecy text (kept for reference)
# "The Prophecy of the Eternal Darkness"
# "The harmony between light and dark will break"
# "It always does..."
# "A veil will cover the world, casting shadows over all"
# "The darkest of days, the entropy has caught up"
# "But it is not all dark, as Infinite Light exists..."
# "One day when the cycle repeats, those brave enough will take on the burden to shatter this veil"
# "With the power of Infinite Light, life lives on"
# (later version, replaced by "Light can always overcome darkness")
# "Eternal Darkness and Infinite Light"
# "One destroys while the other saves"
# "One day the cycle will repeat and those brave enough will take on the burden to break it"
# "As darkness goes cold, infinite light lives on"