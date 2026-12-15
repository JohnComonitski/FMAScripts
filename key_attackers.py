from multi_match_analysis import * 

def key_attackers(api, matches, team):
    attackers = get_top_attackers(matches, team, top_n=2)

    stat_names = [ "assists", "shots", "goals" , "assisted_shots", "passes_into_final_third", "carries_into_final_third" ]

    top_stats = {}
    for stat in stat_names:
        for attacker in attackers:
            attacker_stats = attackers[attacker]

            if stat not in attacker_stats:
                continue

            if stat not in top_stats:
                top_stats[stat] = attacker_stats
            elif attacker_stats[stat] > top_stats[stat][stat]:
                top_stats[stat] = attacker_stats

    res = { "players" : {}, "top_stats" : {} }
    for attacker in attackers:
        attacker_stats = attackers[attacker]
        id = attacker_stats["player"].name
        player = api.db.get("players", id)
        res["players"][str(id)] = { "id" : id, "fapi_id" : player.fapi_id, "name" : player.name() }
        for stat in stat_names:
            res["players"][str(id)][stat] = player.statistic(stat).to_json()

    for top_stat in top_stats:
        res["top_stats"][top_stat] = top_stats[top_stat]["player"].name

    return {
        "data" : res,
        "title" : "Key Attackers",
        "title_de" : "Wichtigste Angreifer",
        "description" : "Key players in the attack for TEAM.",
        "description_de" : "Wichtige Spieler im Angriff für TEAM.",
        "sort_order" : 1,
        "phase": "attack"
    }