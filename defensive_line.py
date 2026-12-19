from statistics import mean
from multi_match_analysis import * 

def defensive_line(api, matches, team):
    defensive_line = {
        "Players" : {},
        "Defensive Line" : {
            "Centerback Defensive Actions" : [],
            "Estimated Defensive Line" : "",
            "Defensive Action Average X Value": 0
        }
    }
    data_col = "Defensive Line"

    is_attacking_right = None
    centerbacks = []
    for match in matches:
        for fma_player in match.players(team):
            position = match.get_player_position(fma_player)
            if position == "Centerback":
                player_id = fma_player.name
                if is_attacking_right is None:
                    is_attacking_right = match.is_attacking_right(match.get_player(f"Player{player_id}"))

                player = api.db.get("players", int(player_id))

                if player_id not in defensive_line["Players"]:
                    defensive_line["Players"][player_id] = {
                        "id": player_id,
                        "fapi_id": player.fapi_id,
                        "name" : player.name()
                    }

                centerbacks.append(player_id)

    cb_actions = []
    for match in matches:
        events = match.events
        for i, event in events.iterrows():
            if str(event["Team"]) != str(team):
                continue

            if str(event["From"]) not in centerbacks:
                continue

            if event["Subtype"] == "CLEARANCE":
                player_id = event["From"].split("Player")[1]
                cb_actions.append({
                    "X" : event["Start X"],
                    "Y" : event["Start Y"],
                })
            elif event["Type"] == "CHALLENGE":
                if "AERIAL" in str(event["Subtype"]):
                    if "defensive" in event["Details"]:
                        won = False
                        if "WON" in str(event["Subtype"]):
                            won = True

                        cb_actions.append({
                            "X" : event["Start X"],
                            "Y" : event["Start Y"]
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
                        cb_actions.append({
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
            cb_actions.append({
                "X" : raw_event["x"],
                "Y" : raw_event["y"]
            })

    defensive_line[data_col]["Centerback Defensive Actions"] = cb_actions

    x_values = [point["X"] for point in cb_actions]
    average_x = mean(x_values)
    defensive_line[data_col]["Defensive Action Average X Value"] = average_x

    if is_final_third((average_x, 0), is_attacking_right=is_attacking_right):
        defensive_line[data_col]["Estimated Defensive Line"] = "High Block"
    elif is_middle_third((average_x, 0)):
        defensive_line[data_col]["Estimated Defensive Line"] = "Mid Block"
    elif is_defensive_third((average_x, 0), is_attacking_right=is_attacking_right):
        defensive_line[data_col]["Estimated Defensive Line"] = "Low Block"  

    return {
        "data" : defensive_line,
        "title" : "Average Defensive Line",
        "title_de" : "Durchschnittliche Höhe der Abwehrlinie",
        "description" : "A look into what kind of block is TEAM's defensive line settling into.",
        "description_de" : "Ein Blick darauf, auf welcher Höhe sich der Defensivblock von TEAM formiert.",
        "sort_order" : 3,
        "phase": "defense"
    }