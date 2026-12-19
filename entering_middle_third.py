from multi_match_analysis import * 

def entering_middle_third(api, matches, team):
    entering_middle_third = {
        "Players" : {},
        "Middle Third Entries" : {
            "Total" : 0,
            "Entries" : []
        }
    }
    data_col = "Middle Third Entries"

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

            if seq_stats["Reaches Middle Third"]:
                entering_middle_third[data_col]["Total"] = entering_middle_third[data_col]["Total"] + 1

                start_location = sequence_starting_location(match, sequence)
                lane = get_lane(start_location)
                seq_stats["Ball Gained in Lane"] = lane

                entering_middle_third[data_col]["Entries"].append(seq_stats)

                for player in seq_stats["Players Involved"]:
                    player_id = player.split("Player")[1]
                    player = api.db.get("players", int(player_id))

                    if player_id not in entering_middle_third["Players"]:
                        entering_middle_third["Players"][player_id] = {
                            "id": player_id,
                            "fapi_id": player.fapi_id,
                            "name" : player.name()
                        }

    return {
        "data" : entering_middle_third,
        "title" : "Initial Progressions of the ball",
        "title_de" : "Erste Schritte im Spielaufbau",
        "description_de" : "Wie bringt TEAM im Spielaufbau oder nach einem Ballgewinn im eigenen Drittel den Ball zunächst nach vorne?",
        "description" : "During build up play or winning the ball in their defensive third, how is TEAM initially progressing the ball?",
        "sort_order" : 2,
        "phase": "attacking_transition"
    }