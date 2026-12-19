from multi_match_analysis import * 

def allowing_box_entries(api, matches, team):
    allowing_box_entries = {
        "Players" : {},
        "Box Entries" : {
            "Total" : 0,
            "Entries" : []
        }
    }
    data_col = "Box Entries"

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
            if seq_stats["Starts In Box"]:
                continue

            if seq_stats["Reaches Box"]:
                allowing_box_entries[data_col]["Total"] = allowing_box_entries[data_col]["Total"] + 1

                start_location = sequence_starting_location(match, sequence)
                lane = get_lane(start_location)
                seq_stats["Ball Lost in Lane"] = lane

                allowing_box_entries[data_col]["Entries"].append(seq_stats)

                for player in seq_stats["Players Involved"]:
                    player_id = player.split("Player")[1]
                    player = api.db.get("players", int(player_id))

                    if player_id not in allowing_box_entries["Players"]:
                        allowing_box_entries["Players"][player_id] = {
                            "id": player_id,
                            "fapi_id": player.fapi_id,
                            "name" : player.name()
                        }

    return {
        "data" : allowing_box_entries,
        "title" : "Allowing Entries into the Box",
        "title_de" : "Zugelassene Vorstöße in den eigenen Strafraum",
        "description" : "How is teams entering TEAM's box?",
        "description_de" : "Wie gelangen gegnerische Mannschaften in den Strafraum von TEAM?",
        "sort_order" : 5,
        "phase": "defense"
    }