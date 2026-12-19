from multi_match_analysis import * 

def gegenpressing_stats(api, matches, team):
    stats = {
        "Players" : {},
        "Gegenpressing Stats" : {
            "PPDA" : 0,
            "Average Time to Recover" : 0,
            "Shots From High Wins" : [],
        }
    }
    data_col = "Gegenpressing Stats"

    for match in matches:
        
        sequences = match.sequences
        ps = 0
        prev_seq_time = 0
        recovery_times = 0
        num_sequences = 0
        for sequence in sequences:

            if str(sequence["Team"]) == str(team):
                #xG from High Wins
                seq_stats = sequence_stats(match, sequence)
                if seq_stats['Starting Third'] != "Final":
                    continue

                if seq_stats['Ended in a Shot'] is False:
                    continue

                shot_data = {
                    "Time to Get Ball Back": 0,
                    "Goal" : False,
                    "xG" : 0,
                    "Ball Won By": None,
                    "Shooter": None
                }

                won_by = None
                won_by_id = None
                events = events_in_sequence(match, sequence)
                for i, event in events.iterrows():
                    if won_by is None:
                        if str(event["Team"]) == str(team):
                            won_by = event["From"]

                            if won_by is not None:
                                won_by_id = won_by.split("Player")[1]
                                won_by = api.db.get("players", int(won_by_id))

                                if won_by_id not in stats["Players"]:
                                    stats["Players"][won_by_id] = {
                                        "id": won_by_id,
                                        "fapi_id": won_by.fapi_id,
                                        "name" : won_by.name()
                                    }

                    if event["Type"] == "SHOT":
                        shooter = event["From"]
                        shooter_id = shooter.split("Player")[1]
                        shooter = api.db.get("players", int(shooter_id))

                        if shooter_id not in stats["Players"]:
                            stats["Players"][shooter_id] = {
                                "id": shooter_id,
                                "fapi_id": shooter.fapi_id,
                                "name" : shooter.name()
                            }

                        shot_data["Ball Won By"] = won_by_id
                        shot_data["Shooter"] = shooter_id

                        if prev_seq_time != 0:
                            shot_data["Time to Get Ball Back"] = prev_seq_time

                        if "GOAL" in event["Subtype"]:
                            shot_data["Goal"] = True

                        is_attacking_left = match.is_attacking_left(match.get_player(event["From"]))
                        point = (event["Start X"], event["Start Y"])
                        xg = 0
                        try:
                            point = (event["Start X"], event["Start Y"])
                            xg = get_xg(point, invert=is_attacking_left)
                        except:
                            point = (float(event["Start X"]) + .1, float(event["Start Y"]) + .1)
                            xg = get_xg(point, invert=is_attacking_left)
                        shot_data["xG"] = xg

                stats[data_col]["Shots From High Wins"].append(shot_data)
            else:
                #PPDA & Recovery Time
                num_sequences += 1
                events = events_in_sequence(match, sequence)
                for i, event in events.iterrows():
                    if event["Type"] == "PASS":
                        ps += 1

                    if str(event["Team"]) == str(team):
                        break
                    elif event["Type"] in [ "FAULT RECEIVED", "BALL LOST",  "BALL OUT"]:
                        break

                start_frame = events.iloc[0]["Start Frame"]
                end_frame = events.iloc[-1]["Start Frame"]

                prev_seq_time = round((end_frame-start_frame)/24, 2)
                recovery_times += prev_seq_time

    stats[data_col]["PPDA"] = ps / num_sequences
    stats[data_col]["Average Time to Recover"] = recovery_times / num_sequences
     
    return {
        "data" : stats,
        "title" : "Gegenpressing",
        "title_de" : "Gegenpressing",
        "description" : "Once the ball is lost, how is TEAM reacting? Are they pressing?",
        "description_de" : "Wie reagiert TEAM nach einem Ballverlust? Geht die Mannschaft ins Gegenpressing?",
        "sort_order" : 2,
        "phase": "defensive_transition"
    }