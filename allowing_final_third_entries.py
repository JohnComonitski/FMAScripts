from multi_match_analysis import * 

def allowing_final_third_entries(api, matches, team):
    allowing_final_third_entries = {
        "Players" : {},
        "Final Third Entries" : {
            "Total" : 0,
            "Entries" : []
        }
    }
    data_col = "Final Third Entries"

    for match in matches:
        sequences = match.sequences
        idx = 0
        for sequence in sequences:
            if idx == 0:
                idx += 1
                continue

            if str(sequence["Team"]) == str(team):
                continue

            seq_stats = sequence_stats(match, sequence)

            if seq_stats["Starting Third"] == "Final":
                continue

            if seq_stats["Reaches Final Third"]:
                allowing_final_third_entries[data_col]["Total"] = allowing_final_third_entries[data_col]["Total"] + 1

                start_location = sequence_starting_location(match, sequence)
                lane = get_lane(start_location)
                seq_stats["Ball Lost in Lane"] = lane

                allowing_final_third_entries[data_col]["Entries"].append(seq_stats)

                for player in seq_stats["Players Involved"]:
                    player_id = player.split("Player")[1]
                    player = api.db.get("players", int(player_id))

                    if player_id not in allowing_final_third_entries["Players"]:
                        allowing_final_third_entries["Players"][player_id] = {
                            "id": player_id,
                            "fapi_id": player.fapi_id,
                            "name" : player.name()
                        }

    return {
        "data" : allowing_final_third_entries,
        "title" : "Allowing Final Third Entries",
        "title_de" : "Zugelassene Vorstöße ins eigene Drittel",
        "description" : "How is teams entering TEAM's final third?",
        "description_de" : "Wie gelangen gegnerische Mannschaften ins defensive Drittel von TEAM?",
        "sort_order" : 4,
        "phase": "defense"
    }