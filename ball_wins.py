from multi_match_analysis import * 

def ball_wins(api, matches, team):
    ball_wins = {
        "Players" : {},
        "Ball Wins" : { "Recoveries" : [] }
    }
    data_col = "Ball Wins"

    for match in matches:
        for sequence in match.sequences:
            if str(sequence["Team"]) != str(team):
                continue

            start_type = sequence_start(match, sequence)
            events = events_in_sequence(match, sequence)
            starting_event = events.iloc[0]

            if str(starting_event["From"]) == "nan":
                continue

            player_id = starting_event["From"].split("Player")[1]
            player = api.db.get("players", int(player_id))
            if player_id not in ball_wins["Players"]:
                ball_wins["Players"][player_id] = {
                    "id": player_id,
                    "fapi_id": player.fapi_id,
                    "name" : player.name()
                }

            recovery_type = "Loose Ball"
            if "SET PIECE" in start_type or "GOAL KICK" in start_type:
                recovery_type = "Set Piece"
            elif "INTERCEPTION" in start_type:
                recovery_type = "Pass Recovery" 
            elif "SAVED" in start_type:
                recovery_type = "Save" 
            elif "CHALLENGE" in start_type:
                recovery_type = "Tackle" 
            elif "THEFT" in start_type:
                recovery_type = "Theft" 
            elif "BLOCKED" in start_type:
                recovery_type = "Block" 
            elif "PASS" in start_type:
                recovery_type = "Set Piece"

            starting_point = sequence_starting_location(match, sequence)
            lane = what_lane(starting_point)
            zone = f"Zone {what_zone(starting_point)}"

            seq_stats = sequence_stats(match, sequence)

            recovery_event = {
                "Player" : player_id,
                "Lane" : lane,
                "Zone" : zone,
                "Recovery Type" : recovery_type,
                "Ended in Shot" : seq_stats["Ended in a Shot"],
                "Ended in Goal" : seq_stats["Ended in a Goal"],
                "Raw Sequence Stats" : seq_stats
            }

            ball_wins[data_col]["Recoveries"].append(recovery_event)

    return {
        "data" : ball_wins,
        "title" : "Ball Winners",
        "title_de" : "Balleroberer",
        "description" : "Who on TEAM is most likely to win the ball, regain possesion and kick start attacks?",
        "description_de" : "Welche Spieler von TEAM erobern am häufigsten den Ball zurück und leiten Angriffe ein?",
        "sort_order" : 1,
        "phase": "attacking_transition"
    }