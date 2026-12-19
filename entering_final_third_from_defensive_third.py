from multi_match_analysis import * 

def entering_final_third_from_defensive_third(api, matches, team):
    entering_final_third_from_defensive_third = {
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

            if str(sequence["Team"]) != str(team):
                continue

            seq_stats = sequence_stats(match, sequence)
            if seq_stats["Starting Third"] != "Defensive":
                continue

            if seq_stats["Reaches Final Third"]:
                entering_final_third_from_defensive_third[data_col]["Total"] = entering_final_third_from_defensive_third[data_col]["Total"] + 1

                start_location = sequence_starting_location(match, sequence)
                lane = get_lane(start_location)
                seq_stats["Ball Gained in Lane"] = lane

                entering_final_third_from_defensive_third[data_col]["Entries"].append(seq_stats)

                for player in seq_stats["Players Involved"]:
                    player_id = player.split("Player")[1]
                    player = api.db.get("players", int(player_id))

                    if player_id not in entering_final_third_from_defensive_third["Players"]:
                        entering_final_third_from_defensive_third["Players"][player_id] = {
                            "id": player_id,
                            "fapi_id": player.fapi_id,
                            "name" : player.name()
                        }

    return {
        "data" : entering_final_third_from_defensive_third,
        "title" : "Entering the Final Third from the Defensive Third",
        "title_de" : "Vom eigenen ins letzte Drittel",
        "description" : "Once possesion is regained in the defensive third of the pitch, how is TEAM progressing to the final third?",
        "description_de" : "Wie gelangt TEAM nach einem Ballgewinn im eigenen Drittel ins letzte Drittel?",
        "sort_order" : 3,
        "phase": "attacking_transition"
    }