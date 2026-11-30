# PD2 rafineria mod single player (Season 14)

#### This mod fixes a few stupid PD2 balance decisions and makes the single-player gameplay more fun (not balanced).

## Install
Put `data` folder and `default.filter` in `C:\Program Files (x86)\Diablo II\ProjectD2\` directory. Create shortcut of `C:\Program Files (x86)\Diablo II\ProjectD2\Diablo II.exe` and start with `-direct -txt -3dfx`.

Loot filter is vanilla friendly. It's for people who don't like to use it but also they don't want to swim in the garbage. When starting fresh, comment everything after SECTION 3 in default.filter.

## General changes
- Very high chance of dropping high runes
- Higher chance of dropping Pandemonium Keys
- Higher chance for dropped items to be Set (+20%), Unique (+30%) or Rare (+50%)
- Less potions and junk from champions to ubers
- All skills can be used in town
- Experience is reworked. Max level is 150 and it's less painful to reach level 99. From level 100 you need the same amount of exp (same as from 99 to 100)
- Mercenary inventory: 1 ring and 1 amulet
- Charms can be rare
- No starting items
- 95% exp penalty on death!
- More exp required at early levels
- All monsters have 30% less chance to block. We all know melee chars suck and casters are OP so this should give your zeal paladin a little space to breathe.
- Sockets are possible in belts, boots, gloves, rings, and amulets
    - Sockets in rings and amulets work like in weapons (e.g., a ruby socket grants fire damage)
- The Countess rune drop chance is increased and since HR are very common she is the best source of runes in the game. She can drop up to:
    - **Normal:** Thul (Ral in vanilla)
    - **Nightmare:** Lem (Io in vanilla)
    - **Hell:** Ber (Ist in vanilla)
- Most weapons have built-in special bonus based on type:
    | Weapon type | Bonus |
    |---|---|
    | Swords | +10% Attack Rating |
    | Axes and throwing axes | +15% Chance of Open Wounds |
    | Daggers and throwing knives | +20% Enhanced Damage |
    | Clubs, hammers and maces | +10% Chance of Crushing Blow |
    | Polearms | +15% Enhanced Damage |
    | Spears | +10% Enhanced Damage, +10% Increased Attack Speed |
    | Javelins | +10% Increased Attack Speed, +10% Chance of Deadly Strike |
    | Claws | +10% Enhanced Damage, +10% Chance of Deadly Strike |
    | Amazon spears and javelins | +20% Enhanced Damage |
    | Bows (also Amazon bows) | +10% Increased Attack Speed, +10% Enhanced Damage |
    | Crossbows | +20% Chance of Crushing Blow |
- The biggest change is vanilla Battle Orders. This is to make HC single player gameplay not stupidly hard and extremely long. This BO change would not apply very well to the multiplayer where people have full builds and 99 level 7 days after ladder reset. It works perfect for single player casual HC gameplay.

## Stronger act bosses

Andariel, Duriel, Mephisto, Diablo and Baal are harder on every difficulty.
Uber bosses, map bosses and Diablo Clone are not changed.

All five bosses:
- +50% Life
- +40% Attack Speed
- +40% Cast Speed
- +50% Movement Speed
- On Normal and Nightmare they now act as fast as on Hell. No more brain lag.

Each boss also has a new aura (level on Normal / Nightmare / Hell):

| Boss | Aura | Level |
|---|---|---|
| Andariel | Defiance | 1 / 10 / 20 |
| Duriel | Fanaticism | 1 / 5 / 10 |
| Mephisto | Conviction | 1 / 5 / 10 |
| Diablo | Holy Fire | 20 / 35 / 50 |
| Baal | Sanctuary | 8 / 20 / 40 |

Duriel keeps his Holy Freeze aura, so he has two auras now. This should bring you back to oldschool Duriel epic battles :)

## Skills

### Assassin

- **Fade**
    - **DR % (lvl1/lvl10/lvl20/lvl30)**: 0%/3%/6%/10% <span style="color:red;">>></span> 1%/10%/20%/25%

### Amazon
- **Jab**
    - **Fend:** +12% Damage per Level <span style="color:red;">>></span> +20% Damage per Level  
    - **Damage start:** 30% <span style="color:red;">>></span> 50%  
    - **Damage per level:** 15% <span style="color:red;">>></span> 30%  

- **Javelin and Spear Mastery**
    - **Damage start:** 40% <span style="color:red;">>></span> 50%  
    - **Damage per level:** 12% <span style="color:red;">>></span> 20%

- **Lightning Fury**
    - Number of bolts: 1.13c
    - Damage: 1.13c
    - Power Strike: +3% Lightning Damage per Level <span style="color:red;">>></span> Charged Strike: +3% Lightning Damage per Level

### Necromancer
- **Revive**
    - Changed max number of revives. Now it's like in vanilla so max number of revives is the number of Revive skill soft points.
    - Changed HP from [100%] to [200% + (hard point * 20)]
    - Changed duration/level from [10s/level] to [20s/level]

### Druid
- **Raven**
    - Attacks per level: 0 <span style="color:red;">>></span>  Attacks per level: 2

- **Feral Rage**
    - Life Drain recalculated (about 3 times stronger):
        ```
        Skill: 1 | max charges: 3 | max life steal: 5
        Skill: 2 | max charges: 3 | max life steal: 6
        Skill: 3 | max charges: 4 | max life steal: 7
        Skill: 4 | max charges: 4 | max life steal: 8
        Skill: 5 | max charges: 4 | max life steal: 9
        Skill: 6 | max charges: 4 | max life steal: 10
        Skill: 7 | max charges: 4 | max life steal: 11
        Skill: 8 | max charges: 4 | max life steal: 12
        Skill: 9 | max charges: 5 | max life steal: 13
        Skill: 10 | max charges: 5 | max life steal: 14
        Skill: 11 | max charges: 5 | max life steal: 15
        Skill: 12 | max charges: 5 | max life steal: 16
        Skill: 13 | max charges: 5 | max life steal: 17
        Skill: 14 | max charges: 5 | max life steal: 18
        Skill: 15 | max charges: 6 | max life steal: 19
        Skill: 16 | max charges: 6 | max life steal: 20
        Skill: 17 | max charges: 6 | max life steal: 21
        Skill: 18 | max charges: 6 | max life steal: 22
        Skill: 19 | max charges: 6 | max life steal: 23
        Skill: 20 | max charges: 6 | max life steal: 24
        Skill: 21 | max charges: 7 | max life steal: 25
        Skill: 22 | max charges: 7 | max life steal: 26
        Skill: 23 | max charges: 7 | max life steal: 27
        Skill: 24 | max charges: 7 | max life steal: 28
        Skill: 25 | max charges: 7 | max life steal: 29
        Skill: 26 | max charges: 7 | max life steal: 30
        Skill: 27 | max charges: 8 | max life steal: 31
        Skill: 28 | max charges: 8 | max life steal: 32
        Skill: 29 | max charges: 8 | max life steal: 33
        Skill: 30 | max charges: 8 | max life steal: 34
        ```
- **Lycanthropy**
    - Life +%: 2 <span style="color:red;">>></span> 20
    - Life +% per level: 2 <span style="color:red;">>></span> 5
    - Attack Rationg per level: 12 <span style="color:red;">>></span> 20

- **Werewolf**
    - Flat pysical/magical damage reduction: (1 + lvl/3) <span style="color:red;">>></span> lvl

### Sorceress
- **Static Field**
    - dmg cap (N/NM/H): 55/70/85 > 0/33/50

- **Inferno**
    - **Blaze:** +20% Fire Damage per Level <span style="color:red;">>></span> +30% Fire Damage per Level
    - **Fire Wall:** +20% Fire Damage per Level <span style="color:red;">>></span> +30% Fire Damage per Level

- **Meteor**
    - 1.13c
    - Inferno doesn't work as synergy now (fire/sec applies from both Fire Bolt and Fire Ball, meaning more dmg/sec)

- **Fire Ball**
    - Combustion: +15% Fire Damage per Level <span style="color:red;">>></span> Meteor: +15% Fire Damage per Level

- **Combustion**
    - Cooldown: 2.5 sec <span style="color:red;">>></span> 1.2 sec

- **Fire Mastery**
    - 4% Damage bonus per level <span style="color:red;">>></span> 8% Damage bonus per level
    - Fire pierce changed (`"min((par3*(lvl-1))/par4 + 1, 50)"`):
        ```
        Skill: 1 | fire pierce %: 1
        Skill: 2 | fire pierce %: 2
        Skill: 3 | fire pierce %: 4
        Skill: 4 | fire pierce %: 5
        Skill: 5 | fire pierce %: 7
        Skill: 6 | fire pierce %: 8
        Skill: 7 | fire pierce %: 10
        Skill: 8 | fire pierce %: 11
        Skill: 9 | fire pierce %: 13
        Skill: 10 | fire pierce %: 14
        Skill: 11 | fire pierce %: 16
        Skill: 12 | fire pierce %: 17
        Skill: 13 | fire pierce %: 19
        Skill: 14 | fire pierce %: 20
        Skill: 15 | fire pierce %: 22
        Skill: 16 | fire pierce %: 23
        Skill: 17 | fire pierce %: 25
        Skill: 18 | fire pierce %: 26
        Skill: 19 | fire pierce %: 28
        Skill: 20 | fire pierce %: 30
        Skill: 21 | fire pierce %: 31
        Skill: 22 | fire pierce %: 33
        Skill: 23 | fire pierce %: 34
        Skill: 24 | fire pierce %: 36
        Skill: 25 | fire pierce %: 37
        Skill: 26 | fire pierce %: 39
        Skill: 27 | fire pierce %: 40
        Skill: 28 | fire pierce %: 42
        Skill: 29 | fire pierce %: 43
        Skill: 30 | fire pierce %: 45
        ```

- **Cold Mastery**
    - Cold pierce changed (`"min((par1*(lvl-1))/par2 + 1, 70)"`):
        ```
        Skill: 1 | cold pierce %: 1
        Skill: 2 | cold pierce %: 3
        Skill: 3 | cold pierce %: 5
        Skill: 4 | cold pierce %: 7
        Skill: 5 | cold pierce %: 9
        Skill: 6 | cold pierce %: 11
        Skill: 7 | cold pierce %: 13
        Skill: 8 | cold pierce %: 15
        Skill: 9 | cold pierce %: 17
        Skill: 10 | cold pierce %: 19
        Skill: 11 | cold pierce %: 22
        Skill: 12 | cold pierce %: 24
        Skill: 13 | cold pierce %: 26
        Skill: 14 | cold pierce %: 28
        Skill: 15 | cold pierce %: 30
        Skill: 16 | cold pierce %: 32
        Skill: 17 | cold pierce %: 34
        Skill: 18 | cold pierce %: 36
        Skill: 19 | cold pierce %: 38
        Skill: 20 | cold pierce %: 41
        Skill: 21 | cold pierce %: 43
        Skill: 22 | cold pierce %: 45
        Skill: 23 | cold pierce %: 47
        Skill: 24 | cold pierce %: 49
        Skill: 25 | cold pierce %: 51
        Skill: 26 | cold pierce %: 53
        Skill: 27 | cold pierce %: 55
        Skill: 28 | cold pierce %: 57
        Skill: 29 | cold pierce %: 59
        Skill: 30 | cold pierce %: 62
        ```

- **Lightning Mastery**
    - % Damage bonus per level: 10 <span style="color:red;">>></span> 20

- **Lightning**
    - 1.13c

### Barbarian
- **Battle Orders**
    - 1.13c
    - Duration: 1.13c + 300 seconds

- **Whirlwind**
    - Damage: 20% > 50%
    - Damage/lvl: 5% > 10%

## Armor:
- Increased armor rating of most elite items
- Rebalanced str req of most elite items
- Increased armor of paladin shields and barb helms
- Increased damage of paladin elite shields

## Recipes:
Please use socket recipes after corrupting the item. Amount of items needed in the recipes is balanced!
If you feel like you have too many rare jewels, just reroll them, the same applies to charms.
Rule number 1: there is always not enough jewels and charms.

- rare jewel + any weapon + [1-6] Perfect Amethyst => [1-6] socketed same weapon
- rare jewel + any armor  + [1-4] Perfect Topaz    => [1-4] socketed same armor
- rare jewel + any helm   + [1-4] Perfect Sapphire => [1-4] socketed same helm
- rare jewel + any shield + [1-4] Perfect Ruby     => [1-4] socketed same shield
- rare jewel + any boots  + [1-4] Perfect Emerald  => [1-4] socketed same boots
- rare jewel + any gloves + [1-4] Perfect Diamond  => [1-4] socketed same gloves
- rare jewel + any belt   + [1-2] Perfect Skull    => [1-2] socketed same belt
- rare jewel + any ring   + 1 rare jewel           => 1     socketed same ring
- rare jewel + any amulet + 1 rare jewel           => 1     socketed same amulet
- any socketed item + Ist Rune                     => the same item without runes (runes are lost)
- 10 rare jewel                                    => 1 unique jewel (random Rainbow Facet)
- 3 magic jewel                                    => 1 rare jewel
- 3 rare jewel                                     => 1 rare jewel
- 3 rare ring                                      => 1 rare ring
- 3 rare amulet                                    => 1 rare amulet
- 5 magic small charms                             => 1 rare small charm
- 4 magic large charms                             => 1 rare large charm
- 3 magic grand charms                             => 1 rare grand charm
- 3 rare small charms                              => 1 rare small charm
- 3 rare large charms                              => 1 rare large charm
- 3 rare grand charms                              => 1 rare grand charm

## Unique Items:
#### Hellfire Torch:
- +1 to [Random Class] Skills > +3 to [Random Class] Skills
- All Resistances +[10-20] > All Resistances +20
- +20 to All Attributes
- +[4-8] to Light Radius > +8 to Light Radius
- 5% Chance to cast level 40 Firestorm on Attack

#### Blackoak Shield
- Added: +20 to all resistances

#### Arachnid’s Mesh ####
- FCR: +10% > +20%

## Runewords (weapons):
#### Insight:
- +15-25% crit chance > +30-50% crit chance
#### Edge:
- Reduces All Vendor Prices 15% > added
#### Spirit:
- +[25-35]% Faster Cast Rate > +[30-35]% Faster Cast Rate
#### Obedience:
- +[280-320]% Enhanced Damage > +[320-370]% Enhanced Damage
#### Passion: 
- +25% Increased Attack Speed > +30% Increased Attack Speed
- +[160-210]% Enhanced Damage > +[200-230]% Enhanced Damage
#### Voice of Reason: (even after the buff it is still very garbage, but not completely useless)
- +[240-300]% Damage to Demons > +[400]% Damage to Demons
- +[280-325]% Damage to Undead > +[400]% Damage to Undead
- Adds 200-320 Cold Damage > Adds 500-800 Cold Damage
- 15% Chance to Cast Level 16 Frozen Orb on Striking > 33% Chance to Cast Level 16 Frozen Orb on Striking
- 18% Chance to Cast Level 20 Ice Blast on Striking > 40% Chance to Cast Level 20 Ice Blast on Striking
#### Lawbringer:
- +[150-200]% Enhanced Damage > +200% Enhanced Damage
#### Crescent Moon:
- -[10-15]% to Enemy Lightning Resistance > -35% to Enemy Lightning Resistance
#### Rift:
- Adds 160-250 Magic Damage > Adds 200-250 Magic Damage
- Adds 60-180 Fire Damage > Adds 200-250 Fire Damage
- 26% Chance to Cast Level 30 Tornado on Striking > 33% Chance to Cast Level 30 Tornado on Striking
- 24% Chance to Cast Level 25 Frozen Orb on Striking > 33% Chance to Cast Level 25 Frozen Orb on Striking
#### Heart of the Oak:
- +30% Faster Cast Rate > +40% Faster Cast Rate
#### Death:
- +[275-320]% Enhanced Damage > +[300-385]% Enhanced Damage
#### Chaos:
- 20% Chance to Cast Level 30 Frozen Orb on Striking > 33% Chance to Cast Level 30 Frozen Orb on Striking
- 18% Chance to Cast Level 40 Charged Bolt on Striking > 33% Chance to Cast Level 40 Charged Bolt on Striking
- +[200-250]% Enhanced Damage > +[300-350]% Enhanced Damage
#### Grief: (it is still not even close to the original Grief but as least now it deals decent damage)
- Adds 280 to [320-360] Damage > Adds 400 to 550 Damage
- Ignore Target's Defense > added
#### Eternity:
- +[260-310]% Enhanced Damage > +[300-400]% Enhanced Damage
#### Fury:
- +[239-299]% Enhanced Damage > +[300-350]% Enhanced Damage
#### Brand:
- 65% Chance to Cast Level 27 Amplify Damage when Struck > 75% Chance to Cast Level 50 Amplify Damage when Struck
#### Last Wish:
- 10% Chance to Cast Level 11 Life Tap on Striking > 25% Chance to Cast Level 11 Life Tap on Striking
- 6% Chance to Cast Level 11 Fade when Struck > 15% Chance to Cast Level 11 Fade when Struck
- Level 19 Might Aura when Equipped > Level 30 Might Aura when Equipped
#### Plague:
- +[1-2] to All Skills > +2 to All Skills
- 25% Chance to Cast Level 35 Poison Nova on Striking > 50% Chance to Cast Level 35 Poison Nova on Striking
- 30% Chance to Cast Level 26 Lower Resist when Struck > 50% Chance to Cast Level 35 Lower Resist when Struck
- +20% Faster Cast Rate > +30% Faster Cast Rate
- -20% to Enemy Poison Resistance > -30% to Enemy Poison Resistance
#### Hand of Justice:
- +33% Increased Attack Speed > +40% Increased Attack Speed
- +[280-330]% Enhanced Damage > +[350-380]% Enhanced Damage
- -[10-20]% to Enemy Fire Resistance > -20% to Enemy Fire Resistance
- Level 14 Holy Fire Aura when Equipped > Level 25 Holy Fire Aura when Equipped
#### Asylum:
- +[265-315]% Enhanced Damage > +[340-380]% Enhanced Damage
#### Obsession:
- +15% Faster Cast Rate > +65% Faster Cast Rate
#### Zenith:
- +[225-300]% Enhanced Damage > +[400-500]% Enhanced Damage


## Runewords (helmets):
#### Nadir:
- +10 Defense > +50 Defense
#### Delirium:
- +261 Defense > +350 Defense
- 11% Chance to Cast Level 18 Confuse on Striking > 33% Chance to Cast Level 18 Confuse on Striking
#### Flickering Flame:
- +2 to Fire Skills > +3 to Fire Skills
- -[5-10]% to Enemy Fire Resistance > -15% to Enemy Fire Resistance
#### Dream:
- Level 14 Holy Shock Aura when Equipped > Level 20 Holy Shock Aura when Equipped
#### Ferocity:
- [10-12]% Life Stolen per Hit > 15% Life Stolen per Hit
- 12% Chance to Cast Level 10 Taunt on Striking > 25% Chance to Cast Level 10 Taunt on Striking
- +[150-200]% Enhanced Defense > +[250-300]% Enhanced Defense


## Runewords (armor):
#### Fortitude:
- 20% Chance to Cast Level 15 Chilling Armor when Struck > added
- +[250-300]% Enhanced Damage > +300% Enhanced Damage
#### Stealth:
- +10% Faster Run/Walk > +25% Faster Run/Walk	
- +20% Faster Cast Rate > +25% Faster Cast Rate
- +20% Faster Hit Recovery > +25% Faster Hit Recovery
#### Myth:
- Barb skill 1-2 > 2
- +80 to Attack Rating > added
#### Hustle:
- +20% Increased Attack Speed > +25% Increased Attack Speed
- Level 6 Burst of Speed When Equipped > Level 14 Burst of Speed When Equipped
#### Treachery:
- 15% Chance to Cast Level 21 Mind Blast when Struck > 15% Chance to Cast Level 12 Fade when Struck
#### Duress:
- +15% Chance of Crushing Blow > +25% Chance of Crushing Blow
#### Bone:
- +2 to Necromancer Skills > +3 to Necromancer Skills
- 30% Chance to Cast Level 25 Bone Spear on Striking > 50% Chance to Cast Level 30 Bone Spear on Striking
- +30% Increased Attack Speed > added
#### Rain:
- Druid skill: +2 > +3
- +30% Increased Attack Speed > added
#### Principle:
- +50% Enhanced Defense > added
#### Bramble:
- +300 Defense > +1000 Defense
#### Chains of Honor:
- +70% Enhanced Defense > +120% Enhanced Defense
- All Resistances +[35-45] > All Resistances +65
#### Enigma:
- +25% Faster Run/Walk > +45% Faster Run/Walk
- +[500-775] Defense > +800 Defense
- +14 Life after each Kill > added
- [0-74]% Better Chance of Getting Magic Items ([0.5-0.75]% per Character Level) (retarded description) > [0-74]% Better Chance of Getting Magic Items (0.75% per Character Level)
- +[0-74] to Strength (+[0.5-0.75] per Character Level) (retarded description) > +[0-74] to Strength (+0.75 per Character Level)
- Blink > Teleport
**NOTE**: They added Blink not because teleport was OP but because Sorceress got nerfed in every possible way. If they kept the Teleport in Enigma, Sorceress would be pretty much removed from the game. Because of their late game changes, Sorceress is so called "S tier" mapper but nothing else, she sucks in every other possible way. This mod changes that so Sorceress is playable and she is still OP in the late game as PD2 devs intended. Teleport is already nerfed so there is no super late game tele stomping with Enigma (only this is enough to justify Blink > Teleprot change). Also Sorceress is buffed in this mod regardless of Enigma changes because of how weak she is in solo HC single player.

## Runewords (shields):
#### Spirit:
- +[25-35]% Faster Cast Rate > +[30-35]% Faster Cast Rate
#### Dream:
- Level 14 Holy Shock Aura when Equipped > Level 20 Holy Shock Aura when Equipped
#### Phoenix:
- +[250-300]% Enhanced Damage > +[300-350]% Enhanced Damage
#### Shattered Wall:
- Adds 200-250 Cold Damage > Adds 300-500 Cold Damage
- All Resistances +30 > added

## Gems:
### Perfect Amethyst:
- Attack Rating: 150 > 400
- Strength: 10 > 20
- Defense 30 > 200

### Perfect Saphire:
- Cold Dmg: 10-14 > 20-22
- Mana: 38 > 50
- Cold Res: 40% > 60%

### Perfect Emerald:
- Poison: 100/7s > 300/5s
- Dexterity: 10 > 20
- Poison Res: 40% > 60%

### Perfect Ruby:
- Fire Dmg: 15-20 > 22-26
- Fire Res: 40% > 60%

### Perfect Diamond:
- Damage to Undead: 68% > 200%
- Attack Rating: 100 > 150
- All Res: 19% > 20%

### Perfect Topaz:
- Lightning Dmg: 1-40 > 1-60
- Lightning Res: 40% > 60%

### Perfect Skull:
- Life/Mana Steal: 4/3 > 10/6
- HP/Mana Regen: 5/19 > 10/50
- Thorns: 20 > 80


