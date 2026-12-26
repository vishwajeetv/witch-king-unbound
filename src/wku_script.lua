-- Witch King Unbound
-- A human-controlled Malekith grows stronger with every level (to 75), his 6 spells evolve,
-- his skills are stronger, and his faction's Regiments of Renown become elite.
-- AI-controlled Malekith gets nothing from this script.

local WKU = {
	subtype = "wh2_main_def_malekith",
	char_bundle = "wku_malekith_unbound",
	ror_bundle = "wku_ror_chosen",
	has_gaze = @@GAZE@@,
	has_onslaught = @@ONS@@,
}
local CS = "character_to_character_own"
local FS = "faction_to_force_own_unseen"

local function spell_mult(L) return 2 ^ ((L - 1) / 24) end
local G75 = spell_mult(75) - 1
local function share(L)
	if L < 1 then L = 1 end
	if L > 75 then L = 75 end
	return 0.5 * (L - 1) / 74 + 0.5 * (spell_mult(L) - 1) / G75
end
local function round(v) return math.floor(v + 0.5) end
local function chevron_total(r) return 2 * r + 12 * (2 ^ (r / 3) - 1) / 7 end

-- extra on top of each personal skill (fully ranked): roughly 3x the SFO values
WKU.personal = {
	["wh2_main_skill_def_generic_sadistic"] = {{"wh_main_effect_character_stat_ap_damage", 38}, {"wh_main_effect_character_stat_charge_bonus_add", 20}, {"wh_main_effect_character_stat_melee_attack", 12}},
	["wh2_main_skill_def_generic_eternal_hatred"] = {{"wh_main_effect_character_stat_weapon_strength", 19}, {"wh2_main_effect_character_stat_weapon_strength_vs_high_elves", 30}},
	["wh2_main_skill_def_generic_ward_of_khaine"] = {{"wh_main_effect_character_stat_missile_resistance", 30}, {"wh_main_effect_character_stat_weapon_strength_attacking", 35}},
	["wh2_main_skill_def_generic_ward_of_hekarti"] = {{"wh_main_effect_character_stat_magic_resistance", 30}},
	["wh2_dlc11_skill_all_lord_self_blade_master"] = {{"wh_main_effect_character_stat_melee_attack", 24}},
	["wh2_dlc11_skill_all_lord_self_hard_to_hit"] = {{"wh_main_effect_character_stat_melee_defence", 24}},
	["wh2_dlc11_skill_all_lord_self_blade_shield"] = {{"wh_main_effect_character_stat_melee_defence", 24}},
	["wh2_dlc11_skill_all_lord_self_wound-maker"] = {{"wh_main_effect_character_stat_weapon_strength", 40}},
	["wh2_dlc11_skill_all_lord_self_full_plate_armour"] = {{"wh_main_effect_character_stat_armour", 35}},
	["wh2_main_skill_def_combat_sea_dragon_cloak"] = {{"wh_main_effect_character_stat_armour", 20}, {"wh_main_effect_character_stat_missile_resistance", 20}},
	["wh2_dlc11_skill_all_lord_self_devastating_charge"] = {{"wh_main_effect_character_stat_charge_bonus_add", 60}},
	["wh2_dlc11_skill_wef_lord_self_expeditious_endeavour"] = {{"wh_main_effect_character_stat_charge_bonus_add", 40}},
	["wh2_dlc11_skill_all_lord_self_self_indomitable"] = {{"wh_main_effect_character_stat_leadership", 24}},
	["wh_main_skill_all_magic_all_06_evasion"] = {{"wh_main_effect_character_stat_physical_resistance", 20}},
}

-- new Witch King skills (they replace the removed economy / Winds skills in his tree)
WKU.new_skills = {
	["wku_skill_font_of_darkness"] = {{"wh3_main_effect_spell_mastery", CS, 30}},
	["wku_skill_nights_embrace"] = {{"wh_main_effect_character_stat_ward_save", CS, 10}},
	["wku_skill_wings_of_night"] = {{"wh_main_effect_character_stat_speed", CS, 25}},
	["wku_skill_armour_of_midnight"] = {{"wh_main_effect_character_stat_physical_resistance", CS, 15}},
	["wku_skill_hekartis_bane"] = {{"wh_main_effect_character_stat_magic_resistance", CS, 15}},
	["wku_skill_blessing_of_khaine"] = {{"wh_main_effect_character_stat_ward_save", CS, 15}},
	["wku_skill_undying_tyrant"] = {{"wh_main_effect_character_stat_unit_health", CS, 15}},
	["wku_skill_terror_incarnate"] = {{"wh_main_effect_attribute_enable_causes_terror", CS, 1}},
	["wku_skill_witch_kings_host"] = {{"wh_main_effect_force_stat_weapon_strength", "general_to_force_own", 15}},
	["wku_skill_slayer_of_kings"] = {{"wh_main_effect_character_stat_bonus_vs_large", CS, 25}},
	["wku_skill_cloak_of_shadows"] = {{"wh_main_effect_character_stat_missile_resistance", CS, 20}},
}

-- army-buff skills: the same effects again, so each one is doubled
WKU.army = {
--@@ARMY@@
}

local function new_acc()
	local acc, order = {}, {}
	local function add(effect, scope, value)
		if not value or value == 0 then return end
		local k = effect .. "|" .. scope
		if not acc[k] then acc[k] = {effect, scope, 0}; table.insert(order, k) end
		acc[k][3] = acc[k][3] + value
	end
	return add, acc, order
end

local function build(key, acc, order)
	local b = cm:create_new_custom_effect_bundle(key)
	for _, k in ipairs(order) do
		local e = acc[k]
		b:add_effect(e[1], e[2], round(e[3]))
	end
	b:set_duration(0)
	return b
end

function WKU.apply_character(char)
	local L = char:rank()
	local add, acc, order = new_acc()
	local sh, sm = share(L), spell_mult(L)

	-- growth: nothing at level 1, accelerating to level 75
	add("wh3_main_effect_spell_mastery", CS, (sm - 1) * 100)
	add("wh_main_effect_character_stat_unit_health", CS, 250 * sh)
	add("wh_main_effect_character_stat_armour", CS, 200 * sh)
	add("wh_main_effect_character_stat_weapon_strength", CS, 50 * sh)
	add("wh_main_effect_character_stat_leadership", CS, 60 * sh)
	add("wh_main_effect_character_stat_ward_save", CS, 50 * sh)
	add("wh_main_effect_character_stat_magic_resistance", CS, 40 * sh)
	add("wh_main_effect_character_stat_physical_resistance", CS, 30 * sh)
	add("wh_main_effect_character_stat_melee_attack", CS, 40 * sh)
	add("wh3_main_effect_character_campaign_experience_mod", CS, 200)

	-- milestones
	if L >= 5 then add("wku_mastery_spite", CS, 200) end
	if L >= 15 then add("wh_main_effect_attribute_enable_immune_to_psychology", CS, 1) end
	if L >= 40 then add("wh_main_effect_attribute_enable_unbreakable", CS, 1) end
	if L >= 50 then add("wh_main_effect_character_stat_fire_resistance", CS, 50) end
	if L >= 70 then add("wh3_main_effect_spell_mastery", CS, 25) end

	-- the 6 spells and their ranks
	-- mob 1: Doombolt -> Doombolt +100% (10) -> Comet of Casandora (50)
	if L >= 50 then
		add("wku_disable_doombolt", CS, 1); add("wku_enable_comet", CS, 1); add("wku_mastery_comet", CS, 47)
	elseif L >= 10 then
		add("wku_mastery_doombolt", CS, 100)
	end
	-- mob 2: Bladewind -> Purple Sun of Xereus (30) -> Purple Sun +100% (55)
	if L >= 30 then
		add("wku_disable_bladewind", CS, 1); add("wku_enable_purple_sun", CS, 1)
		add("wku_mastery_purple_sun", CS, (L >= 55) and 100 or 50)
	end
	-- mob 3: Power of Darkness -> Piercing Bolts (12) -> Burning Wrath (35)
	if L >= 12 then
		add("wku_disable_power_of_darkness", CS, 1)
		if L >= 35 then add("wku_enable_burning_wrath", CS, 1); add("wku_mastery_burning_wrath", CS, 25)
		else add("wku_enable_piercing_bolts", CS, 1) end
	end
	-- monsters: Chillwind -> Chillwind +100% (15) -> Soul Quench (40)
	if L >= 40 then
		add("wku_disable_chillwind", CS, 1); add("wku_enable_soul_quench", CS, 1); add("wku_mastery_soul_quench", CS, 90)
	elseif L >= 15 then
		add("wku_mastery_chillwind", CS, 100)
	end
	-- lords 1: Word of Pain -> Curse of Hashut (20) -> Final Transmutation (45)
	if L >= 20 then
		add("wku_disable_word_of_pain", CS, 1)
		if L >= 45 then add("wku_enable_final_transmutation", CS, 1); add("wku_mastery_final_transmutation", CS, 20)
		else add("wku_enable_curse_of_hashut", CS, 1) end
	end
	-- lords 2: Soul Stealer -> +50% (25) -> +133% (60)
	if L >= 60 then add("wku_mastery_soul_stealer", CS, 133) elseif L >= 25 then add("wku_mastery_soul_stealer", CS, 50) end

	-- personal skills, about 3x
	for skill, effs in pairs(WKU.personal) do
		if char:has_skill(skill) then for _, e in ipairs(effs) do add(e[1], CS, e[2]) end end
	end
	if L >= 40 and char:has_skill("wh2_dlc11_skill_all_lord_self_self_indomitable") then add("wh_main_effect_character_stat_magic_resistance", CS, 20) end
	if WKU.has_gaze and char:has_skill("wh2_main_skill_def_malekith_gaze_of_malice") then add("wku_gaze_range", CS, 100); add("wku_gaze_mastery", CS, 200) end
	if WKU.has_onslaught and char:has_skill("wh_main_skill_all_all_self_deadly_onslaught") then add("wku_onslaught_duration", CS, 100) end

	-- new Witch King skills
	for skill, effs in pairs(WKU.new_skills) do
		if char:has_skill(skill) then for _, e in ipairs(effs) do add(e[1], e[2], e[3]) end end
	end

	-- army buffs, doubled
	for skill, effs in pairs(WKU.army) do
		if char:has_skill(skill) then for _, e in ipairs(effs) do add(e[1], e[2], e[3]) end end
	end
	if char:has_skill("wh_main_skill_all_lord_battle_inspiring_presence") then
		add("wh_main_effect_character_stat_aura_leadership_effect", CS, 10)
		add("wh_effect_all_exp_gain", "general_to_force_own", 100)
	end
	if char:has_skill("wh2_main_skill_def_malekith_absolute_power") then add("wh_main_effect_character_stat_leadership_aura_size", CS, 200) end
	if char:has_skill("wh3_main_skill_all_army_of_renown_legendary_lord") then add("wh3_main_effect_recruitment_cap_ror_units", "character_to_force_own_alt_text", 5) end

	cm:remove_effect_bundle_from_character(WKU.char_bundle, char)
	cm:apply_custom_effect_bundle_to_character(build(WKU.char_bundle, acc, order), char)
end

function WKU.apply_ror(faction, L)
	local add, acc, order = new_acc()
	local sh = share(L)
	-- layer 1 (elite base) + layer 2 (grows with Malekith)
	add("wku_ror_ma", FS, 10 + 20 * sh)
	add("wku_ror_md", FS, 10 + 20 * sh)
	add("wku_ror_ld", FS, 10 + 20 * sh)
	add("wku_ror_ward", FS, 10 + 15 * sh)
	add("wku_ror_ws", FS, 20 * sh)
	add("wku_ror_upkeep", FS, -50)
	add("wku_ror_rank", FS, 5)
	add("wku_ror_xp", FS, 100)
	if L >= 50 then add("wku_ror_unbreakable", FS, 1) end
	-- chevrons: +2 baseline every rank plus an accelerating part
	for r = 1, 9 do
		local t = chevron_total(r)
		local f = t / 30
		add("wku_ror_r" .. r .. "_ma", FS, t)
		add("wku_ror_r" .. r .. "_md", FS, t)
		add("wku_ror_r" .. r .. "_ws", FS, 20 * f)
		add("wku_ror_r" .. r .. "_ld", FS, 20 * f)
		add("wku_ror_r" .. r .. "_ward", FS, 15 * f)
	end
	cm:remove_effect_bundle(WKU.ror_bundle, faction:name())
	cm:apply_custom_effect_bundle_to_faction(build(WKU.ror_bundle, acc, order), faction)
end

-- Dark Elf techs: {tech, is_tithe, {{effect, scope, value, kind}}}
-- kind u = unit stat (x2 rising to x3 with Malekith's level), l = lord/hero (x5), r = recruit rank (x3)
WKU.techs = {
--@@TECH@@
}
WKU.tithe_total = @@TITHE_N@@
-- what the whole Tithe gives his armies once every non-military tech is researched
-- (kept below the military and lord/hero techs it sits beside)
WKU.tithe_full = {
	{"wh_main_effect_force_stat_weapon_strength", 30},
	{"wh_main_effect_force_stat_missile_damage", 15},
	{"wh_main_effect_force_stat_armour", 15},
	{"wh_main_effect_force_stat_melee_attack", 8},
	{"wh_main_effect_force_stat_melee_defence", 8},
	{"wh_main_effect_force_stat_leadership", 8},
}
function WKU.apply_tech(faction, L)
	local add, acc, order = new_acc()
	local extra = {u = 1 + share(L), l = 4, r = 2}
	local tithe = 0
	for _, t in ipairs(WKU.techs) do
		if faction:has_technology(t[1]) then
			if t[2] then tithe = tithe + 1 end
			for _, e in ipairs(t[3]) do add(e[1], e[2], e[3] * extra[e[4]]) end
		end
	end
	if tithe > 0 and WKU.tithe_total > 0 then
		local f = tithe / WKU.tithe_total
		for _, e in ipairs(WKU.tithe_full) do add(e[1], FS, e[2] * f) end
	end
	cm:remove_effect_bundle("wku_doctrine", faction:name())
	if #order > 0 then cm:apply_custom_effect_bundle_to_faction(build("wku_doctrine", acc, order), faction) end
end

-- Witch King's Court: every hero in Malekith's army grows with his level (values at level 75)
WKU.court_bundle = "wku_court"
function WKU.apply_court(mal, L)
	local add, acc, order = new_acc()
	local sh = share(L)
	-- survival grows in a straight line, so it arrives earlier than the damage curve
	local lin = (math.min(math.max(L, 1), 75) - 1) / 74
	add("wh2_main_effect_grant_immortality_character", CS, 1)          -- wounded instead of killed, from level 1
	add("wh_main_effect_agent_defence_wound_chance_mod", CS, 50)        -- assassins get hurt instead
	add("wh_main_effect_character_stat_unit_health", CS, 200 * lin)
	add("wh_main_effect_character_stat_armour", CS, 200 * lin)
	add("wh_main_effect_character_stat_ward_save", CS, 50 * lin)
	add("wh_main_effect_character_stat_physical_resistance", CS, 40 * lin)
	add("wh_main_effect_character_stat_magic_resistance", CS, 40 * lin)
	add("wh_main_effect_character_stat_missile_resistance", CS, 50 * lin)
	-- damage follows Malekith's accelerating curve
	add("wh_main_effect_character_stat_weapon_strength", CS, 100 * sh)
	add("wh_main_effect_character_stat_melee_attack", CS, 60 * sh)
	add("wh_main_effect_character_stat_melee_defence", CS, 60 * sh)
	add("wh3_main_effect_spell_mastery", CS, 250 * sh)
	add("wh3_main_effect_character_campaign_experience_mod", CS, 200)
	if L >= 15 then add("wh_main_effect_attribute_enable_immune_to_psychology", CS, 1) end
	if L >= 40 then add("wh_main_effect_attribute_enable_unbreakable", CS, 1) end
	if L >= 50 then add("wh_main_effect_attribute_enable_causes_terror", CS, 1) end

	local current = {}
	if mal:has_military_force() then
		local mcqi = mal:command_queue_index()
		local cl = mal:military_force():character_list()
		for i = 0, cl:num_items() - 1 do
			local c = cl:item_at(i)
			if not c:is_null_interface() and c:command_queue_index() ~= mcqi and not c:character_type("general") then
				current[c:command_queue_index()] = true
				cm:remove_effect_bundle_from_character(WKU.court_bundle, c)
				cm:apply_custom_effect_bundle_to_character(build(WKU.court_bundle, acc, order), c)
			end
		end
	end
	-- heroes who left his army lose the bonus
	for s in string.gmatch(cm:get_saved_value("wku_court_cqis") or "", "%d+") do
		local cqi = tonumber(s)
		if not current[cqi] then
			local c = cm:get_character_by_cqi(cqi)
			if c and not c:is_null_interface() then cm:remove_effect_bundle_from_character(WKU.court_bundle, c) end
		end
	end
	local list = {}
	for cqi in pairs(current) do table.insert(list, tostring(cqi)) end
	cm:set_saved_value("wku_court_cqis", table.concat(list, ","))
end

-- Iron Foothills: Naggarond + Har Kaldra (Immortal Empires)
WKU.heart_bundle = "wku_heart_of_naggaroth"
WKU.home_capital = "wh3_main_combi_region_naggarond"
WKU.home_other = "wh3_main_combi_region_har_kaldra"
local function owned_region(rk, fname)
	local r = cm:get_region(rk)
	if not r or r:is_null_interface() then return nil end
	local of = r:owning_faction()
	if of:is_null_interface() or of:name() ~= fname then return nil end
	return r
end

function WKU.apply_home(faction)
	local fname = faction:name()
	for _, rk in ipairs({WKU.home_capital, WKU.home_other}) do
		local r = cm:get_region(rk)
		if r and not r:is_null_interface() then
			cm:remove_effect_bundle_from_region(WKU.heart_bundle, rk)
			if owned_region(rk, fname) then
				local add, acc, order = new_acc()
				add("wh_main_effect_unit_recruitment_points", "region_to_province_own_unseen", 2)
				add("wh3_main_effect_building_settlement_supply_points", "region_to_region_own", 100)
				if rk == WKU.home_capital then
					add("wh3_dlc25_faction_xp_increase_heroes_generals", "region_to_province_own_unseen", 4)
					add("wh3_main_effect_army_xp_gain_including_garrisons", "region_to_force_own_unseen_provincewide", 500)
				else
					add("wh_main_effect_settlement_walls", "region_to_region_own", 1)
				end
				cm:apply_custom_effect_bundle_to_region(build(WKU.heart_bundle, acc, order), r)
			end
		end
	end
	-- Har Kaldra's settlement goes straight to its top level, once
	if not cm:get_saved_value("wku_har_kaldra_done") then
		local r = owned_region(WKU.home_other, fname)
		if r then
			local slot = r:settlement():primary_slot()
			if not slot:is_null_interface() and slot:has_building() then
				local n = slot:building():name()
				local target
				if n:find("^wh2_main_def_settlement_minor_[12]$") then target = "wh2_main_def_settlement_minor_3"
				elseif n:find("^wh2_main_def_settlement_major_[1-4]$") then target = "wh2_main_def_settlement_major_5" end
				if target then cm:instantly_upgrade_building_in_region(slot, target) end
				if target or n:find("^wh2_main_def_settlement_m") then cm:set_saved_value("wku_har_kaldra_done", true) end
			end
		end
	end
end

function WKU.find()
	local humans = cm:get_human_factions()
	for _, fk in ipairs(humans) do
		local f = cm:get_faction(fk)
		if f and not f:is_null_interface() then
			local cl = f:character_list()
			for i = 0, cl:num_items() - 1 do
				local c = cl:item_at(i)
				if c:character_subtype(WKU.subtype) then return c, f end
			end
		end
	end
end

-- writes witch_king_unbound_log.txt in the game folder so the setup can be checked from outside the game
WKU.log_lines = {}
function WKU.log(s) table.insert(WKU.log_lines, tostring(s)) end
local _build = build
build = function(key, acc, order)
	local parts = {}
	for _, k in ipairs(order) do local e = acc[k]; table.insert(parts, e[1] .. "=" .. tostring(round(e[3]))) end
	WKU.log(key .. " (" .. #order .. "): " .. table.concat(parts, ", "))
	return _build(key, acc, order)
end
function WKU.flush_log()
	pcall(function()
		local fh = io.open("witch_king_unbound_log.txt", "w")
		if fh then fh:write(table.concat(WKU.log_lines, "\n"), "\n"); fh:close() end
	end)
	WKU.log_lines = {}
end

function WKU.refresh()
	local ok, err = pcall(function()
		local c, f = WKU.find()
		WKU.log("Witch King Unbound refresh, turn " .. tostring(cm:model():turn_number()) .. ", Malekith found: " .. tostring(c ~= nil))
		if c then
			WKU.log("Malekith level " .. c:rank() .. ", faction " .. f:name())
			WKU.apply_character(c)
			WKU.apply_ror(f, c:rank())
			WKU.apply_tech(f, c:rank())
			WKU.apply_court(c, c:rank())
			WKU.apply_home(f)
		end
	end)
	if not ok then
		out("[Witch King Unbound] error: " .. tostring(err))
		WKU.log("ERROR: " .. tostring(err))
	end
	WKU.flush_log()
end

local function is_human_malekith(char)
	return char and not char:is_null_interface() and char:character_subtype(WKU.subtype) and char:faction():is_human()
end

cm:add_first_tick_callback(function()
	WKU.refresh()
	core:add_listener("wku_rank_up", "CharacterRankUp",
		function(context) return is_human_malekith(context:character()) end,
		function() WKU.refresh() end, true)
	core:add_listener("wku_skill_point", "CharacterSkillPointAllocated",
		function(context) return is_human_malekith(context:character()) end,
		function() WKU.refresh() end, true)
	core:add_listener("wku_research", "ResearchCompleted",
		function(context) return context:faction():is_human() end,
		function() WKU.refresh() end, true)
	core:add_listener("wku_selected", "CharacterSelected",
		function(context) return context:character():faction():is_human() end,
		function() WKU.refresh() end, true)
	core:add_listener("wku_turn_start", "FactionTurnStart",
		function(context) return context:faction():is_human() end,
		function() WKU.refresh() end, true)
end)
