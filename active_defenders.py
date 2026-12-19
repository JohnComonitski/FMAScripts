from multi_match_analysis import * 

def active_defenders(api, matches, team):
    active_defenders = {
        "Players" : {},
        "Active Defenders" : {}
    }
    data_col = "Active Defenders"

    for match in matches:
        for fma_player in match.players(team):
            player_id = fma_player.name
            player = api.db.get("players", int(player_id))

            if player_id not in active_defenders["Players"]:
                active_defenders["Players"][player_id] = {
                    "id": player_id,
                    "fapi_id": player.fapi_id,
                    "name" : player.name()
                }

            if player_id not in active_defenders[data_col]:
                active_defenders[data_col][player_id] = {
                    "Tackles" : [],
                    "Clearances" : [],
                    "Interceptions" : [],
                    "Aerial Duels" : [],
                }

        events = match.events
        for i, event in events.iterrows():
            if str(event["Team"]) != str(team):
                continue

            if event["Subtype"] == "CLEARANCE":
                player_id = event["From"].split("Player")[1]
                active_defenders[data_col][player_id]["Clearances"].append({
                    "X" : event["Start X"],
                    "Y" : event["Start Y"],
                })
            elif event["Type"] == "CHALLENGE":
                if "AERIAL" in str(event["Subtype"]):
                    if "defensive" in event["Details"]:
                        won = False
                        if "WON" in str(event["Subtype"]):
                            won = True

                        active_defenders[data_col][player_id]["Aerial Duels"].append({
                            "X" : event["Start X"],
                            "Y" : event["Start Y"],
                            "Won" : won
                        })
                else:
                    is_tackle = False
                    if str(event["Details"]) != "nan":
                        won = False
                        if "challengeLost" in str(event["Details"]) and "Defensive" in str(event["Details"]):
                            is_tackle = True
                        if "tackleWon" in str(event["Details"]) and "Defensive" in str(event["Details"]):
                            is_tackle = True
                            won = True
                        if "tackleLost" in str(event["Details"]) and "Defensive" in str(event["Details"]):
                            is_tackle = True
                            won = True

                    if is_tackle:
                        active_defenders[data_col][player_id]["Tackles"].append({
                            "X" : event["Start X"],
                            "Y" : event["Start Y"],
                            "Won" : won
                        })

        raw_events = match.raw_events["matchCentreData"]["events"]
        for raw_event in raw_events:
            if raw_event["type"]['displayName'] != "Interception":
                continue

            if str(raw_event['teamId']) != str(team):
                continue

            player_id = str(raw_event["playerId"])
            active_defenders[data_col][player_id]["Interceptions"].append({
                "X" : raw_event["x"],
                "Y" : raw_event["y"]
            })

    return {
        "data" : active_defenders,
        "title" : "Defensive Contributors",
        "title_de" : "Defensive Leistungsträger",
        "description" : "Top players in TEAM by defensive contribution.",
        "description_de" : "Die Spieler von TEAM mit dem größten Beitrag zur Defensivarbeit.",
        "sort_order" : 1,
        "phase": "defense"
    }