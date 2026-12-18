function __package_bulgarian_lvl_runtime() {
    if (global[$ "__bulgarian_lvl_hook"] == undefined) {
        global.__bulgarian_lvl_hook = { registered: false };
    }
    return global.__bulgarian_lvl_hook;
}

function __package_bulgarian_lvl_register() {
    var _runtime = __package_bulgarian_lvl_runtime();
    if (_runtime.registered) return;
    _runtime.registered = true;

    mmapi_on("ui.menu_opened", __package_bulgarian_lvl_menu_opened);
    mmapi_on("ui.tooltip_opened", __package_bulgarian_day_suffix_tooltip_opened);
    mmapi_register(__package_bulgarian_lvl_backfill_pronouns);
    mmapi_register(__package_bulgarian_tutorial_cards);
}

// Tutorial cards contain baked English text. The game resolves each step's
// sprite once into the language-indexed TUTORIALS array, so point only the
// cards we ship at their Bulgarian twins after tutorials are available.
function __package_bulgarian_tutorial_card_names() {
    return [
        "spr_ui_tutorial_dating_1",
        "spr_ui_tutorial_dating_3",
        "spr_ui_tutorial_dating_4",
        "spr_ui_tutorial_engagement_3",
        "spr_ui_tutorial_engagement_5",
        "spr_ui_tutorial_magic_2",
        "spr_ui_tutorial_magic_4",
        "spr_ui_tutorial_mines_6",
        "spr_ui_tutorial_mines_7",
        "spr_ui_tutorial_museum_2",
        "spr_ui_tutorial_museum_3",
        "spr_ui_tutorial_museum_4",
        "spr_ui_tutorial_museum_5",
        "spr_ui_tutorial_ranching_1",
        "spr_ui_tutorial_skill_perks_2",
        "spr_ui_tutorial_skill_perks_3",
        "spr_ui_tutorial_skill_perks_4",
        "spr_ui_tutorial_apiaries_and_terrariums_2",
        "spr_ui_tutorial_apiaries_and_terrariums_3",
        "spr_ui_tutorial_apiaries_and_terrariums_4",
    ];
}

function __package_bulgarian_has_tutorial_card(_base) {
    var _names = __package_bulgarian_tutorial_card_names();
    for (var i = 0; i < array_length(_names); i++) {
        if (_names[i] == _base) return true;
    }
    return false;
}

function __package_bulgarian_tutorial_cards() {
    if (!is_array(TUTORIALS)) return;

    var _languages = local_get_all_languages();
    var _bul_slot = -1;
    for (var i = 0; i < array_length(_languages); i++) {
        if (_languages[i] == "bul") {
            _bul_slot = i;
            break;
        }
    }
    if (_bul_slot < 0) return;

    try {
        var _raw = fiddle_get("ui/tutorials");
        var _replaced = 0;
        for (var t = 0; t < Tutorial.LEN; t++) {
            var _raw_tutorial = _raw[$ tutorial_to_string(t)];
            var _tutorial = TUTORIALS[t];
            if (_raw_tutorial == undefined || _tutorial == undefined) continue;

            for (var s = 0; s < array_length(_raw_tutorial.steps); s++) {
                var _eng = _raw_tutorial.steps[s].sprite[$ "eng"];
                if (!is_string(_eng) || string_length(_eng) < 1) continue;

                // Newer cards name the English variant explicitly (<base>_eng),
                // while older cards such as Museum use the unsuffixed base asset.
                var _base = _eng;
                if (string_length(_eng) >= 5
                    && string_copy(_eng, string_length(_eng) - 3, 4) == "_eng") {
                    _base = string_copy(_eng, 1, string_length(_eng) - 4);
                }
                if (!__package_bulgarian_has_tutorial_card(_base)) continue;

                _tutorial.steps[s].sprite[_bul_slot] = string_to_asset(_base + "_bul");
                _replaced += 1;
            }
        }
        mmapi_log_info("bulgarian_localization", "Applied " + string(_replaced) + " Bulgarian tutorial cards.");
        mmapi_log_flush("bulgarian_localization");
    } catch (_e) {
        mmapi_warn_rate_limited(
            "bulgarian_localization.tutorial_cards",
            "bulgarian_localization",
            "Could not apply Bulgarian tutorial cards: " + string(_e)
        );
    }
}

// Compatibility for saves created before Bulgarian was installed. Adapted with
// permission from XernPL's Polish localization compatibility hook.
function __package_bulgarian_lvl_backfill_pronouns() {
    if (ARI == undefined || PRONOUNS == undefined) return;
    if (!is_struct(ARI) || !struct_exists(ARI, "pronouns")) return;

    var _saved = ARI.pronouns;
    if (!is_struct(_saved) || struct_exists(_saved, "bul")) return;
    if (!is_struct(PRONOUNS) || !struct_exists(PRONOUNS, "bul")) return;

    var _bul = PRONOUNS[$ "bul"];
    if (!is_struct(_bul)) return;

    // Preserve the save's existing English profile where Bulgarian supports it.
    var _choice = struct_exists(_saved, "eng") ? _saved[$ "eng"] : undefined;
    if (!is_string(_choice) || !struct_exists(_bul, _choice)) {
        var _defaults = default_pronouns();
        _choice = is_struct(_defaults) && struct_exists(_defaults, "bul")
            ? _defaults[$ "bul"]
            : "they_them";
    }

    if (!struct_exists(_bul, _choice)) _choice = "they_them";
    _saved[$ "bul"] = _choice;
    local_set_pronouns(_saved);
    mmapi_log_info("bulgarian_localization", "Added the missing Bulgarian pronoun profile to the loaded save state.");
}

// The game hardcodes the Latin "d" in crop and sapling growth-time labels.
// AIM's ui.tooltip_opened event fires once after these stat nodes are built.
function __package_bulgarian_day_suffix_tooltip_opened(_ctx) {
    if (_ctx == undefined || _ctx.item == undefined || _ctx.tooltip == undefined) return;

    // Do not alter labels when another language is active alongside this mod.
    try {
        if (local_get("misc_local/days") != "дни") return;
    } catch (_language_error) {
        return;
    }

    var _item = _ctx.item;
    try {
        var _use = _item.prototype.use;
        if (_use != ItemUse.PlantSeed && _use != ItemUse.PlantSapling) return;
    } catch (_item_error) {
        return;
    }

    __package_bulgarian_day_suffix_node(_ctx.tooltip.stat_number);
    __package_bulgarian_day_suffix_node(_ctx.tooltip.regrow_number);
}

function __package_bulgarian_day_suffix_node(_node) {
    if (_node == undefined || _node.freed) return;

    try {
        var _text = string(_node.get_text());
        var _length = string_length(_text);
        if (_length > 1 && string_copy(_text, _length, 1) == "d") {
            _node.set_text(string_copy(_text, 1, _length - 1) + "д");
        }
    } catch (_text_error) {
        // A missing or freed stat label is harmless.
    }
}

function __package_bulgarian_lvl_menu_opened(_ctx) {
    var _menu = _ctx.menu;
    if (_menu == undefined) return;

    // The vanilla MAX label is a sprite, with a Cyrillic Russian variant.
    // Bulgarian uses the same abbreviation. Apply it once when crafting opens.
    if (_ctx.kind == Menu.Crafting && local_language() == "bul") {
        try {
            var _max_sprite = string_to_asset("spr_ui_crafting_max_icon_bul");
            if (_max_sprite != -1 && _max_sprite != undefined) {
                _menu.max_button.set_width(40);
                _menu.max_icon.set_sprite(_max_sprite);
            }
        } catch (_max_error) {
            mmapi_warn_rate_limited(
                "bulgarian_localization.crafting_max",
                "bulgarian_localization",
                "Could not update the crafting MAX icon: " + string(_max_error)
            );
        }
        return;
    }

    if (_menu[$ "type"] == Menu.Player) {
        var _level_text = format(
            "{Local} {}",
            "misc_local/renown_lvl_insert",
            renown_to_level(ARI.renown)
        );

        try {
            __package_bulgarian_lvl_find_and_replace(_menu.journal.left_body, _level_text);
        } catch (_e) {
            mmapi_warn_rate_limited(
                "bulgarian_lvl.player_menu",
                "bulgarian_localization",
                "Could not update the Player menu level label: " + string(_e)
            );
        }
        return;
    }

}

function __package_bulgarian_lvl_find_and_replace(_node, _replacement) {
    if (_node == undefined || _node.freed) return;

    try {
        var _text = _node.get_text();
        if (_text != undefined && string_copy(string(_text), 1, 3) == "Lvl") {
            _node.set_text(_replacement);
            return;
        }
    } catch (_e) {
        // Non-text nodes do not expose get_text; continue through their children.
    }

    try {
        var _children = _node.children;
        if (_children == undefined) return;

        for (var i = 0; i < array_length(_children); i++) {
            __package_bulgarian_lvl_find_and_replace(_children[i], _replacement);
        }
    } catch (_e) {
        // A menu can be freed while it is closing; ignore that transient state.
    }
}

mmapi_mod_declare("bulgarian_localization_lvl_hook", "0.0.1");
__package_bulgarian_lvl_register();
