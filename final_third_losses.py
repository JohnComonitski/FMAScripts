from multi_match_analysis import * 

def final_third_losses(api, matches, team):
    final_third_losses = {
        "Players" : {},
        "Losses" : {
            "Ball was Lost In" : "Final Third",
            "Total Losses" : 0,
            "Sequence After Ball Loss" : [],
        }
    }
    data_col = "Losses"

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

            if seq_stats["Starting Third"] != "Defensive":
                continue

            final_third_losses[data_col]["Total Losses"] = final_third_losses[data_col]["Total Losses"] + 1

            if seq_stats["Reaches Middle Third"] or seq_stats["Reaches Final Third"]:
                start_location = sequence_starting_location(match, sequence)
                lane = get_lane(start_location)
                seq_stats["Ball Lost in Lane"] = lane

                final_third_losses[data_col]["Sequence After Ball Loss"].append(seq_stats)

                for player in seq_stats["Players Involved"]:
                    player_id = player.split("Player")[1]
                    player = api.db.get("players", int(player_id))

                    if player_id not in final_third_losses["Players"]:
                        final_third_losses["Players"][player_id] = {
                            "id": player_id,
                            "fapi_id": player.fapi_id,
                            "name" : player.name()
                        }

    return {
        "data" : final_third_losses,
        "title" : "Losing the Ball in the Final Third",
        "title_de" : "Ballverluste im letzten Drittel",
        "description" : "TEAM has lost the ball in the final third, how is their opposition transitioning down the pitch?",
        "description_de" : "Wie schaltet der Gegner nach einem Ballverlust von TEAM im letzten Drittel auf Angriff um?",
        "sort_order" : 4,
        "phase": "defensive_transition"
    }