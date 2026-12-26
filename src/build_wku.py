"""Build the two Witch King Unbound mod packs."""
import sys, os, json, re, copy
S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, S)
from twpack import Pack, load_schema, parse_db
from twwrite import write_db, write_loc, write_pack

G = r"C:\Program Files (x86)\Steam\steamapps\common\Total War WARHAMMER III\data"
SFO = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\1142710\2792731173\sfo_grimhammer_3_main.pack"
OUT = os.path.join(S, 'wku_out')
os.makedirs(OUT, exist_ok=True)

TABLES = ['effects_tables', 'effect_bundles_tables', 'effect_bonus_value_unit_ability_junctions_tables', 'unit_sets_tables',
          'unit_set_to_unit_junctions_tables', 'effect_bonus_value_ids_unit_sets_tables', 'unit_set_unit_attribute_junctions_tables',
          'effect_bonus_value_unit_set_unit_attribute_junctions_tables', 'special_ability_intensity_settings_tables',
          'character_skills_tables', 'character_skill_level_details_tables', 'character_skill_nodes_tables',
          'character_experience_skill_tiers_tables', 'character_skill_level_to_effects_junctions_tables', 'character_skill_node_set_items_tables']
SC = load_schema(os.path.join(S, 'dl_schema', 'schema_wh3.ron'), TABLES)
VAN = Pack(os.path.join(G, 'db.pack')); SFOP = Pack(SFO)

def version_of(t):
    for pk in (VAN, SFOP):
        for n in sorted(x for x in pk.entries if x.startswith(f'db\\{t}\\')):
            b = pk.read(n); p = 0
            if b[:4] == b'\xfd\xfe\xfc\xff':
                ln = int.from_bytes(b[4:6], 'little'); p = 6 + 2 * ln
            if b[p:p+4] == b'\xfc\xfd\xfe\xff':
                return int.from_bytes(b[p+4:p+8], 'little')
            return 0
    raise KeyError(t)
VER = {t: version_of(t) for t in TABLES}
FIELDS = {t: SC[t][VER[t]] for t in TABLES}

def rows(t):
    out = []
    for pk in (VAN, SFOP):
        for n in sorted(x for x in pk.entries if x.startswith(f'db\\{t}\\')):
            out += parse_db(pk.read(n), SC[t])
    return out

def keyed(t, k):
    d = {}
    for r in rows(t): d[r[k]] = r
    return d

EFF = keyed('effects_tables', 'effect')
NEW = {t: [] for t in TABLES}
LOC = {}

def new_effect(key, template, text):
    r = copy.deepcopy(EFF[template]); r['effect'] = key
    NEW['effects_tables'].append(r)
    LOC['effects_description_' + key] = text
    return key

# ---------------------------------------------------------------- spells
SP = {
    'doombolt': 'wh2_main_spell_dark_magic_doombolt', 'bladewind': 'wh2_main_spell_dark_magic_bladewind',
    'chillwind': 'wh2_main_spell_dark_magic_chillwind', 'word_of_pain': 'wh2_main_spell_dark_magic_word_of_pain',
    'soul_stealer': 'wh2_main_spell_dark_magic_soul_stealer', 'power_of_darkness': 'wh2_main_spell_dark_magic_power_of_darkness',
    'comet': 'wh_main_spell_heavens_comet_of_casandora', 'purple_sun': 'wh_main_spell_death_the_purple_sun_of_xereus',
    'piercing_bolts': 'wh_main_spell_fire_piercing_bolts_of_burning', 'burning_wrath': 'wh3_dlc23_spell_hashut_burning_wrath',
    'soul_quench': 'wh2_main_spell_high_magic_soul_quench', 'curse_of_hashut': 'wh3_dlc23_spell_hashut_curse_of_hashut',
    'final_transmutation': 'wh_main_spell_metal_final_transmutation', 'spite': 'wh2_main_lore_passive_spiteful_conjuration',
}
UA_KEYS = {r['key'] for r in rows('unit_abilities_tables')} if 'unit_abilities_tables' in SC else None
SC.update(load_schema(os.path.join(S, 'dl_schema', 'schema_wh3.ron'), ['unit_abilities_tables']))
UA_KEYS = {r['key'] for r in rows('unit_abilities_tables')}
NICE = {'comet': 'Comet of Casandora', 'purple_sun': 'The Purple Sun of Xereus', 'piercing_bolts': 'Piercing Bolts of Burning',
        'burning_wrath': 'Burning Wrath', 'soul_quench': 'Soul Quench', 'curse_of_hashut': 'Curse of Hashut',
        'final_transmutation': 'Final Transmutation', 'doombolt': 'Doombolt', 'bladewind': 'Bladewind', 'chillwind': 'Chillwind',
        'word_of_pain': 'Word of Pain', 'soul_stealer': 'Soul Stealer', 'power_of_darkness': 'Power of Darkness', 'spite': 'Spiteful Conjuration'}
J = NEW['effect_bonus_value_unit_ability_junctions_tables']
for s in ['comet', 'purple_sun', 'piercing_bolts', 'burning_wrath', 'soul_quench', 'curse_of_hashut', 'final_transmutation']:
    e = new_effect(f'wku_enable_{s}', 'wh2_main_effect_ability_overcast_comet_of_casandora', f'Witch King Unbound: grants "{NICE[s]}" (with overcast)')
    J += [{'effect': e, 'bonus_value_id': 'enable', 'unit_ability': SP[s]}, {'effect': e, 'bonus_value_id': 'enable_overchage', 'unit_ability': SP[s]}]
for s in ['doombolt', 'bladewind', 'chillwind', 'word_of_pain', 'power_of_darkness']:
    e = new_effect(f'wku_disable_{s}', 'wh_main_effect_ability_disable_rally', f'Witch King Unbound: "{NICE[s]}" has evolved into a stronger spell')
    J.append({'effect': e, 'bonus_value_id': 'disable', 'unit_ability': SP[s]})
for s in ['doombolt', 'chillwind', 'soul_stealer', 'comet', 'purple_sun', 'burning_wrath', 'soul_quench', 'final_transmutation', 'spite']:
    e = new_effect(f'wku_mastery_{s}', 'wh3_main_effect_spell_mastery_big_waagh_eadbutt', f'Spell intensity: %+n% for "{NICE[s]}"')
    for k in (SP[s], SP[s] + '_upgraded'):
        if k in UA_KEYS:
            J.append({'effect': e, 'bonus_value_id': 'spell_mastery_percentage_mod', 'unit_ability': k})
for e in ['gaze', 'onslaught']:
    pass
UAJ = rows('effect_bonus_value_unit_ability_junctions_tables')
def ability_of(effect):
    hits = sorted({r['unit_ability'] for r in UAJ if r['effect'] == effect and r['bonus_value_id'] == 'enable'})
    return hits[0] if len(hits) == 1 else None
GAZE = ability_of('wh2_main_effect_ability_enable_gaze_of_malice')
ONS = ability_of('wh_main_effect_ability_enable_deadly_onslaught')
if GAZE:
    e = new_effect('wku_gaze_range', 'wh3_main_effect_spell_mastery_big_waagh_eadbutt', 'Range: %+n% for "Gaze of Malice"')
    J.append({'effect': e, 'bonus_value_id': 'effect_range_mod', 'unit_ability': GAZE})
    e = new_effect('wku_gaze_mastery', 'wh3_main_effect_spell_mastery_big_waagh_eadbutt', 'Intensity: %+n% for "Gaze of Malice"')
    J.append({'effect': e, 'bonus_value_id': 'spell_mastery_percentage_mod', 'unit_ability': GAZE})
if ONS:
    e = new_effect('wku_onslaught_duration', 'wh3_main_effect_spell_mastery_big_waagh_eadbutt', 'Duration: %+n% for "Deadly Onslaught"')
    J.append({'effect': e, 'bonus_value_id': 'active_time_mod', 'unit_ability': ONS})

# raise the spell-mastery cap (default 2x) for every spell Malekith can cast
INT = rows('special_ability_intensity_settings_tables')
ours = set()
for s in SP.values(): ours |= {s, s + '_upgraded'}
seen = set()
for r in INT:
    if r['ability'] in ours and r['intensity_source'] == 'mastery_of_elemental_winds' and r['ability'] not in seen:
        r2 = dict(r); r2['max_amount'] = 12.0; NEW['special_ability_intensity_settings_tables'].append(r2); seen.add(r['ability'])

# ---------------------------------------------------------------- Regiments of Renown (unit sets)
ROR = [x['ror']['unit'] for x in json.load(open(os.path.join(S, 'ror_raw.json')))]
US = NEW['unit_sets_tables']; USJ = NEW['unit_set_to_unit_junctions_tables']; IDS = NEW['effect_bonus_value_ids_unit_sets_tables']
def unit_set(key, lo=None, hi=None):
    US.append({'key': key, 'use_unit_exp_level_range': lo is not None, 'min_unit_exp_level_inclusive': lo if lo is not None else -1,
               'max_unit_exp_level_inclusive': hi if hi is not None else -1, 'special_category': ''})
    for u in ROR:
        USJ.append({'exclude': False, 'unit_caste': '', 'unit_category': '', 'unit_class': '', 'unit_record': u, 'unit_set': key})
unit_set('wku_def_ror_all')
for r in range(1, 10): unit_set(f'wku_def_ror_rank{r}', r, r)
IDS_ROWS = rows('effect_bonus_value_ids_unit_sets_tables')
TEMPLATE_BY_ID = {}
for r in IDS_ROWS:
    TEMPLATE_BY_ID.setdefault(r['bonus_value_id'], r['effect'])
STAT = {'ma': ('melee_attack_mod', 'Melee attack: %+n'), 'md': ('melee_defence_mod', 'Melee defence: %+n'),
        'ld': ('morale', 'Leadership: %+n'), 'ward': ('unit_damage_resistance_all_mod', 'Ward save: %+n%'),
        'ws': ('melee_damage_mod_mult', 'Weapon strength: %+n%'), 'upkeep': ('upkeep_mod', 'Upkeep: %+n%'),
        'rank': ('unit_xp_mod', 'Recruit rank: %+n'), 'xp': ('xp_gain_rate_mod', 'Unit experience gain: %+n%')}
def ror_effect(key, stat, uset, label):
    bid, txt = STAT[stat]
    new_effect(key, TEMPLATE_BY_ID[bid], txt + ' for ' + label)
    IDS.append({'bonus_value_id': bid, 'effect': key, 'unit_set': uset})
for st in STAT:
    ror_effect(f'wku_ror_{st}', st, 'wku_def_ror_all', 'Regiments of Renown (Witch King Unbound)')
for r in range(1, 10):
    for st in ['ma', 'md', 'ld', 'ward', 'ws']:
        ror_effect(f'wku_ror_r{r}_{st}', st, f'wku_def_ror_rank{r}', f'Regiments of Renown at rank {r}')
NEW['unit_set_unit_attribute_junctions_tables'].append({'key': 'wku_ror_unbreakable', 'unit_attribute': 'unbreakable', 'unit_set': 'wku_def_ror_all'})
new_effect('wku_ror_unbreakable', 'wh_main_effect_attribute_enable_unbreakable', 'Attribute: Unbreakable for Regiments of Renown')
NEW['effect_bonus_value_unit_set_unit_attribute_junctions_tables'].append({'bonus_value_id': 'enable', 'effect': 'wku_ror_unbreakable', 'unit_set_attribute': 'wku_ror_unbreakable'})

# ---------------------------------------------------------------- effect bundles (script fills them)
EB = keyed('effect_bundles_tables', 'key')
tmpl = next(r for r in EB.values() if r['bundle_target'] == 'character' and r['ui_icon'])
for key, target, title, desc in [
        ('wku_malekith_unbound', 'character', 'The Witch King Unbound', 'Malekith grows stronger with every level: spells, body, resistances and evolving spells.'),
        ('wku_ror_chosen', 'faction', "Malekith's Chosen", 'Regiments of Renown are elite from recruitment, grow with Malekith and gain more from every rank.')]:
    r = dict(tmpl); r.update({'key': key, 'bundle_target': target, 'localised_title': title, 'localised_description': desc, 'owner_only': True, 'is_global_effect': False})
    NEW['effect_bundles_tables'].append(r)
    LOC['effect_bundles_localised_title_' + key] = title
    LOC['effect_bundles_localised_description_' + key] = desc

# ---------------------------------------------------------------- skill tree
tree = json.load(open(os.path.join(S, 'tree_wh2_main_def_malekith.json')))
NODES = keyed('character_skill_nodes_tables', 'key')
node_of = {n['skill']: n['node'] for n in tree}
REMOVE = ['wh_main_skill_all_magic_all_07_earthing', 'wh_main_skill_all_magic_all_08_power_drain', 'wh_main_skill_all_magic_all_11_arcane_conduit',
          'wh3_main_skill_all_mentor_lord', 'wh2_main_skill_def_malekith_mount_cold_one_chariot',
          'wh2_main_skill_def_malekith_tyrant_0', 'wh2_main_skill_def_malekith_tyrant_1', 'wh2_main_skill_def_malekith_tyrant_2', 'wh2_main_skill_def_malekith_tyrant_3',
          'wh2_main_skill_def_malekith_warleader_1', 'wh2_main_skill_def_malekith_warleader_2', 'wh2_main_skill_def_malekith_warleader_3', 'wh2_main_skill_def_malekith_warleader_4',
          'wh_main_skill_all_lord_campaign_route_marcher', 'wh_main_skill_emp_lord_campaign_iron_disciplinarian', 'wh2_main_skill_def_campaign_dreaded_slaver',
          'wh_main_skill_chs_lord_campaign_serve_or_die', 'wh2_main_skill_def_campaign_infamous_raider', 'wh2_main_skill_def_campaign_draftmaster',
          'wh_main_skill_all_lord_campaign_lightning_strike', 'wh_main_skill_emp_lord_campaign_quartermaster', 'wh2_main_skill_def_campaign_fleeting_shadow',
          'wh2_main_skill_hef_campaign_elven_healing', 'wh2_main_skill_LL_self_defense']
NEWSKILLS = [  # key, name, description, icon skill, unlock rank
    ('wku_skill_font_of_darkness', 'Font of Darkness', 'Spell intensity +30% for all of Malekith\'s spells.', 'wh_main_skill_all_magic_all_08_power_drain', 0),
    ('wku_skill_nights_embrace', "Night's Embrace", 'Ward save +10%.', 'wh2_main_skill_magic_dark_power_of_darkness_lord', 0),
    ('wku_skill_wings_of_night', 'Wings of Night', 'Speed +25% (flying too). With Expeditious Endeavour, Seraphon flies at 14.0.', 'wh2_dlc11_skill_wef_lord_self_expeditious_endeavour', 0),
    ('wku_skill_armour_of_midnight', 'Armour of Midnight', 'Physical resistance +15%.', 'wh2_dlc11_skill_all_lord_self_full_plate_armour', 0),
    ('wku_skill_hekartis_bane', "Hekarti's Bane", 'Spell resistance +15%.', 'wh2_main_skill_def_generic_ward_of_hekarti', 0),
    ('wku_skill_blessing_of_khaine', 'Blessing of Khaine', 'Ward save +15%.', 'wh2_main_skill_def_generic_ward_of_khaine', 0),
    ('wku_skill_undying_tyrant', 'Undying Tyrant', 'Hit points +15%.', 'wh2_dlc11_skill_all_lord_self_self_indomitable', 0),
    ('wku_skill_terror_incarnate', 'Terror Incarnate', 'Malekith causes terror.', 'wh2_main_skill_def_generic_sadistic', 0),
    ('wku_skill_witch_kings_host', "Witch King's Host", 'His army: weapon strength +15%.', 'wh_main_skill_all_lord_battle_inspiring_presence', 0),
    ('wku_skill_slayer_of_kings', 'Slayer of Kings', 'Bonus vs large +25 (lords, monsters, greater daemons). Needs level 45.', 'wh_main_skill_all_all_self_deadly_onslaught', 45),
    ('wku_skill_cloak_of_shadows', 'Cloak of Shadows', 'Missile resistance +20%.', 'wh_main_skill_all_magic_all_06_evasion', 0),
]
SK = keyed('character_skills_tables', 'key')
SLD = rows('character_skill_level_details_tables')
for i, (key, name, desc, icon_skill, rank) in enumerate(NEWSKILLS):
    r = dict(SK[icon_skill]); r.update({'key': key, 'localised_name': name, 'localised_description': desc, 'unlocked_at_rank': rank,
                                       'is_background_skill': False, 'is_female_only_background_skill': False, 'is_male_only_background_skill': False})
    NEW['character_skills_tables'].append(r)
    LOC['character_skills_localised_name_' + key] = name
    LOC['character_skills_localised_description_' + key] = desc + ' (Witch King Unbound: active for a human-controlled Malekith.)'
    base = next((x for x in SLD if x['skill_key'] == icon_skill and x['level'] == 1), None)
    if base:
        d = dict(base); d.update({'skill_key': key, 'unlocked_at_rank': rank, 'campaign_key': '', 'faction_key': '', 'subculture_key': ''})
        NEW['character_skill_level_details_tables'].append(d)
# re-point 11 Malekith-only nodes to the new skills, hide the campaign column and the chariot,
# and remove the shared Mentor node from Malekith's node set only
REPOINT = ['wh_main_skill_all_magic_all_07_earthing', 'wh_main_skill_all_magic_all_08_power_drain', 'wh_main_skill_all_magic_all_11_arcane_conduit',
           'wh2_main_skill_def_malekith_tyrant_0', 'wh2_main_skill_def_malekith_tyrant_1', 'wh2_main_skill_def_malekith_tyrant_2', 'wh2_main_skill_def_malekith_tyrant_3',
           'wh2_main_skill_def_malekith_warleader_1', 'wh2_main_skill_def_malekith_warleader_2', 'wh2_main_skill_def_malekith_warleader_3', 'wh2_main_skill_def_malekith_warleader_4']
HIDE = [sk for sk in REMOVE if sk not in REPOINT and sk != 'wh3_main_skill_all_mentor_lord']
assert len(REPOINT) == len(NEWSKILLS)
for sk in REPOINT + HIDE:
    nk = node_of[sk]; assert 'malekith' in nk, nk
    r = dict(NODES[nk])
    if sk in REPOINT:
        r['character_skill_key'] = NEWSKILLS[REPOINT.index(sk)][0]; r['visible_in_ui'] = True; r['points_on_creation'] = 0
    else:
        r['visible_in_ui'] = False
    NEW['character_skill_nodes_tables'].append(r)
NEW['character_skill_node_set_items_tables'].append({'set': 'wh2_main_skill_node_set_def_malekith', 'item': node_of['wh3_main_skill_all_mentor_lord'], 'mod_disabled': True})
# level details + a tooltip line for each new skill
LD_T = SLD[0]
for key, name, desc, icon_skill, rank in NEWSKILLS:
    d = dict(LD_T); d.update({'campaign_key': '', 'faction_key': '', 'image_path': SK[icon_skill]['image_path'], 'level': 1, 'skill_key': key, 'subculture_key': '', 'unlocked_at_rank': rank})
    NEW['character_skill_level_details_tables'] = [x for x in NEW['character_skill_level_details_tables'] if x['skill_key'] != key] + [d]
    e = new_effect('wku_dummy_' + key[10:], 'wh2_dlc14_effect_character_stat_mod_ward_save_malus_dummy', name + ': ' + desc)
    NEW['character_skill_level_to_effects_junctions_tables'].append({'character_skill_key': key, 'effect_key': e, 'effect_scope': 'character_to_character_own', 'level': 1, 'value': 1.0})
# ---------------------------------------------------------------- army-buff skill effects (doubled by script)
SKE = rows('character_skill_level_to_effects_junctions_tables')
def max_level_effects(skill):
    rs = [r for r in SKE if r['character_skill_key'] == skill]
    if not rs: return []
    ml = max(r['level'] for r in rs); d = {}
    for r in rs:
        if r['level'] == ml: d[(r['effect_key'], r['effect_scope'])] = r['value']
    return [(k[0], k[1], v) for k, v in d.items()]
ARMY = ['wh2_main_skill_def_army_buff_basic_infantry', 'wh2_main_skill_def_army_buff_missile', 'wh2_main_skill_def_army_buff_shades_riders',
        'wh2_main_skill_def_army_buff_beasts', 'wh2_main_skill_def_army_buff_coldones', 'wh2_main_skill_def_army_buff_elites',
        'wh2_main_skill_def_army_buff_cull_the_unworthy', 'wh2_main_skill_def_army_buff_rewards_for_ravagers',
        'wh2_main_skill_def_army_buff_favour_the_fortunate', 'wh2_main_skill_def_army_buff_confer_bloodlust']
army_lua = []
for sk in ARMY:
    effs = [e for e in max_level_effects(sk) if e[1] == 'general_to_force_own']
    army_lua.append('  ["%s"] = {%s},' % (sk, ', '.join('{"%s", "%s", %g}' % e for e in effs)))

# ---------------------------------------------------------------- Dark Elf tech tree (Malekith's human faction only, via script)
from twpack import load_loc
SC.update(load_schema(os.path.join(S, 'dl_schema', 'schema_wh3.ron'), ['technology_nodes_tables', 'technology_effects_junction_tables']))
TLOC = load_loc([Pack(os.path.join(G, 'local_en.pack')), SFOP])
TSET = 'def_mil'
TECHS = sorted({r['technology_key'] for r in rows('technology_nodes_tables') if r['technology_node_set'] == TSET and r['faction_key'] in ('', 'wh2_main_def_naggarond')})
TEFF = {}
for r in rows('technology_effects_junction_tables'):
    if r['technology'] in TECHS: TEFF.setdefault(r['technology'], {})[(r['effect'], r['effect_scope'])] = r['value']
STATRX = re.compile(r'Melee attack|Melee defence|Weapon strength|weapon damage|Armour|Ward save|resistance|Leadership|Speed|Charge bonus|Ammunition|Reload|Range|Missile strength|Missile damage|Bonus vs|Experience gain|Vigour|mass|healing cap', re.I)
NOTRX = re.compile(r'campaign|Recruitment cost|Upkeep|Income|Growth|Construction|Diplomatic|Hero action|Reinforcement|Winds|Cooldown|Attrition|Ambush|line of sight|Character experience|per turn|chance|Allegiance|replenish', re.I)
tech_lua, tithe_n, kinds = [], 0, {'u': 0, 'l': 0, 'r': 0}
for t in TECHS:
    effs = []
    for (e, sc_), v in sorted(TEFF.get(t, {}).items()):
        d = TLOC.get('effects_description_' + e, '')
        if 'enemy' in sc_: continue
        if 'recruitment_xp' in e or re.search(r'recruit rank', d, re.I): k = 'r'
        elif e in ('def_mages_damage', 'def_mages_wardsave') or 'lords_heroes' in e or 'lords_and_heroes' in e: k = 'l'
        elif STATRX.search(d) and not NOTRX.search(d): k = 'u'
        else: continue
        effs.append('{"%s", "%s", %g, "%s"}' % (e, sc_, v, k)); kinds[k] += 1
    tithe = not effs
    tithe_n += tithe
    tech_lua.append('  {"%s", %s, {%s}},' % (t, 'true' if tithe else 'false', ', '.join(effs)))
r = dict(tmpl); r.update({'key': 'wku_doctrine', 'bundle_target': 'faction', 'localised_title': 'Doctrine of the Witch King', 'owner_only': True, 'is_global_effect': False,
                         'localised_description': "Malekith's own technologies hit harder: military techs x2 rising to x3 with his level, lord and hero techs x5, recruit rank techs x3, and every other tech adds to his armies."})
NEW['effect_bundles_tables'].append(r)
LOC['effect_bundles_localised_title_wku_doctrine'] = r['localised_title']
LOC['effect_bundles_localised_description_wku_doctrine'] = r['localised_description']

for key, target, title, desc in [
        ('wku_court', 'character', "Witch King's Court", "A hero at Malekith's side: grows stronger with every level he gains (health, weapon strength, melee attack and defence, ward save, resistances, spell intensity, experience)."),
        ('wku_heart_of_naggaroth', 'region', 'Heart of Naggaroth', "Malekith's home province: more recruitment capacity, higher-rank lords and heroes, armies here gain experience every turn, stronger defences.")]:
    r = dict(tmpl); r.update({'key': key, 'bundle_target': target, 'localised_title': title, 'localised_description': desc, 'owner_only': True, 'is_global_effect': False})
    NEW['effect_bundles_tables'].append(r)
    LOC['effect_bundles_localised_title_' + key] = title
    LOC['effect_bundles_localised_description_' + key] = desc

# ---------------------------------------------------------------- script
lua = open(os.path.join(S, 'wku_script.lua'), encoding='utf-8').read().replace('--@@ARMY@@', '\n'.join(army_lua))
lua = lua.replace('--@@TECH@@', '\n'.join(tech_lua)).replace('@@TITHE_N@@', str(tithe_n))
print('techs', len(TECHS), 'tithe', tithe_n, 'effects by kind', kinds)
lua = lua.replace('@@GAZE@@', 'true' if GAZE else 'false').replace('@@ONS@@', 'true' if ONS else 'false')

# ---------------------------------------------------------------- write main pack
files = {}
for t in TABLES:
    if NEW[t]:
        files[f'db\\{t}\\!!!wku_witch_king_unbound'] = write_db(NEW[t], FIELDS[t], VER[t])
files['text\\db\\!!!wku_witch_king_unbound.loc'] = write_loc(LOC)
files['script\\campaign\\mod\\witch_king_unbound.lua'] = lua.encode('utf-8')
write_pack(os.path.join(OUT, '!witch_king_unbound.pack'), files)

# ---------------------------------------------------------------- level cap pack
T = 'character_experience_skill_tiers_tables'
sfo_rows = [r for r in rows(T) if r['agent_key'] == 'general']
top = {}
for r in sfo_rows:
    if r['optional_campaign_key'] in ('wh3_main_chaos', 'wh3_main_combi'):
        top[(r['optional_campaign_key'], r['skill_rank'])] = r['experience_threshold']
cap_rows = []
for camp in ('wh3_main_chaos', 'wh3_main_combi'):
    xp = top[(camp, 48)]; step = top[(camp, 48)] - top[(camp, 47)]
    for rank in range(49, 74):
        step += 500; xp += step
        cap_rows.append({'agent_key': 'general', 'experience_threshold': xp, 'skill_points': 1, 'skill_rank': rank,
                         'optional_campaign_key': camp, 'for_army': False, 'for_navy': False})
write_pack(os.path.join(OUT, '!witch_king_level75.pack'), {f'db\\{T}\\!!!wku_level75': write_db(cap_rows, FIELDS[T], VER[T])})

print({t: len(v) for t, v in NEW.items() if v}, 'loc', len(LOC), 'level rows', len(cap_rows), 'last xp', cap_rows[-1]['experience_threshold'])
print('gaze', GAZE, 'onslaught', ONS, 'intensity rows', len(NEW['special_ability_intensity_settings_tables']))
