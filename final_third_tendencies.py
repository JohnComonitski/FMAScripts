from multi_match_analysis import * 

def final_third_tendencies(api, matches, team):
    tendencies = {
        "Players" : {},
        "Tendencies in Final Third" : {}
    }
    data_col = "Tendencies in Final Third"

    for match in matches:
        for possession in match.time_on_ball:
            if is_valid_possession(possession) is False:
                continue

            if str(team) != str(possession["Team"]):
                continue

            if possession["Player"] is None or str(possession["Player"]) == "nan":
                continue

            sequence = get_sequence(match, possession["StartFrame"])
            if sequence is None:
                continue

            player_id = possession["Player"].split("Player")[1]
            player = api.db.get("players", int(player_id))

            if player_id not in tendencies["Players"]:
                tendencies["Players"][player_id] = {
                    "id": player_id,
                    "fapi_id": player.fapi_id,
                    "name" : player.name()
                }

            if player_id not in tendencies[data_col]:
                tendencies[data_col][player_id] = {
                    "Total Final Third Possessions": 0, 
                    "Actions in the Final Third" : { "Pass" : 0, "Miss Pass" : 0, "Ball Out" : 0, "Shot" : 0, "Misscontrolled" : 0, "Dispossessed" : 0, "Fouled" : 0, "Clearance" : 0 },
                    "Passing Partners" : {},
                    "Shots by Zone" : {},
                    "Assisters" : {},
                    "Creating Danger By Zone" : {},
                    "Take Ons" : 0,
                    "Shots Involved In": 0,
                    "Shots Involved In by Starting Zone": {},
                }

            is_attacking_right = match.is_attacking_right(match.get_player(possession["Player"]))
            start_location = possession_starting_location(match, possession)
            if start_location is None:
                continue
            starting_zone = f"Zone {what_zone(start_location)}"
            
            if is_final_third(start_location, is_attacking_right) == False:
                continue

            tendencies[data_col][player_id]["Total Final Third Possessions"] = tendencies[data_col][player_id]["Total Final Third Possessions"] + 1
            
            end_event = how_possession_ends(match, possession)
            if end_event is None:
                continue
            how_it_ended = f"{end_event['Type']}/{end_event['Subtype']}"

            passing_partner = None
            assist = None
            if "PASS" in how_it_ended:
                tendencies[data_col][player_id]["Actions in the Final Third"]["Pass"] = tendencies[data_col][player_id]["Actions in the Final Third"]["Pass"] + 1
                passing_partner = end_event["To"]
            elif how_it_ended in ['BALL LOST/HEAD-INTERCEPTION', 'BALL LOST/HEAD', 'BALL LOST/DEEP BALL', 'BALL LOST/INTERCEPTION', 'BALL LOST/CROSS-INTERCEPTION', 'BALL LOST/REFEREE HIT', 'BALL LOST/GOAL KICK']:
                tendencies[data_col][player_id]["Actions in the Final Third"]["Miss Pass"] = tendencies[data_col][player_id]["Actions in the Final Third"]["Miss Pass"] + 1
            elif "BALL OUT" in how_it_ended:
                tendencies[data_col][player_id]["Actions in the Final Third"]["Ball Out"] = tendencies[data_col][player_id]["Actions in the Final Third"]["Ball Out"] + 1
            elif "SHOT" in how_it_ended:
                tendencies[data_col][player_id]["Actions in the Final Third"]["Shot"] = tendencies[data_col][player_id]["Actions in the Final Third"]["Shot"] + 1
                zone = f"Zone {what_zone((end_event['Start X'], end_event['Start Y']))}"
                if zone not in tendencies[data_col][player_id]["Shots by Zone"]:
                    tendencies[data_col][player_id]["Shots by Zone"][zone] = 0
                tendencies[data_col][player_id]["Shots by Zone"][zone] = tendencies[data_col][player_id]["Shots by Zone"][zone] + 1

                assist = find_assist(match, end_event)
                if assist is not None:
                    
                    assister_id = assist["From"].split("Player")[1]
                    if assister_id not in tendencies[data_col][player_id]["Assisters"]:
                        tendencies[data_col][player_id]["Assisters"][assister_id] = 0
                    tendencies[data_col][player_id]["Assisters"][assister_id] = tendencies[data_col][player_id]["Assisters"][assister_id] + 1
            elif how_it_ended in ['BALL LOST/nan',]:
                tendencies[data_col][player_id]["Actions in the Final Third"]["Misscontrolled"] = tendencies[data_col][player_id]["Actions in the Final Third"]["Misscontrolled"] + 1
            elif how_it_ended in ['BALL LOST/FORCED', 'CHALLENGE/TACKLE-LOST','CHALLENGE/GROUND-LOST','CHALLENGE/TACKLE-FAULT-LOST','BALL LOST/THEFT']:
                tendencies[data_col][player_id]["Actions in the Final Third"]["Dispossessed"] = tendencies[data_col][player_id]["Actions in the Final Third"]["Dispossessed"] + 1
            elif how_it_ended in ['FAULT RECEIVED/nan','CHALLENGE/GROUND-FAULT-WON','CHALLENGE/TACKLE-FAULT-WON']:
                tendencies[data_col][player_id]["Actions in the Final Third"]["Fouled"] = tendencies[data_col][player_id]["Actions in the Final Third"]["Fouled"] + 1
            elif how_it_ended in ['BALL LOST/CLEARANCE']:
                tendencies[data_col][player_id]["Actions in the Final Third"]["Clearance"] = tendencies[data_col][player_id]["Actions in the Final Third"]["Clearance"] + 1

            if passing_partner is not None:
                passing_partner_id = passing_partner.split("Player")[1]
                passing_partner = api.db.get("players", int(passing_partner_id))

                if passing_partner_id not in tendencies["Players"]:
                    tendencies["Players"][passing_partner_id] = {
                        "id": passing_partner_id,
                        "fapi_id": passing_partner.fapi_id,
                        "name" : passing_partner.name()
                    }

            if assist is not None:
                assister_id = assist["From"].split("Player")[1]
                assister = api.db.get("players", int(assister_id))

                if assister_id not in tendencies["Players"]:
                    tendencies["Players"][assister_id] = {
                        "id": assister_id,
                        "fapi_id": assister.fapi_id,
                        "name" : assister.name()
                    }

            if passing_partner is not None:
                if passing_partner_id not in tendencies[data_col][player_id]["Passing Partners"]:
                    tendencies[data_col][player_id]["Passing Partners"][passing_partner_id] = 0
                tendencies[data_col][player_id]["Passing Partners"][passing_partner_id] = tendencies[data_col][player_id]["Passing Partners"][passing_partner_id] + 1

            events = possession_events(match, possession)
            has_dribble = events["Subtype"].str.contains("DRIBBLE", regex=False, na=False).any()
            if has_dribble:
                tendencies[data_col][player_id]["Take Ons"] = tendencies[data_col][player_id]["Take Ons"] + 1

            stats = sequence_stats(match, sequence)
            if stats["Ended in a Shot"]:
                tendencies[data_col][player_id]["Shots Involved In"] = tendencies[data_col][player_id]["Shots Involved In"] + 1

                if starting_zone not in tendencies[data_col][player_id]["Shots Involved In by Starting Zone"]:
                    tendencies[data_col][player_id]["Shots Involved In by Starting Zone"][starting_zone] = 0
                tendencies[data_col][player_id]["Shots Involved In by Starting Zone"][starting_zone] = tendencies[data_col][player_id]["Shots Involved In by Starting Zone"][starting_zone] + 1

    return {
        "data" : tendencies,
        "title" : "Final Third Tendencies",
        "title_de": "Spielverhalten im letzten Drittel",
        "description" : "Once TEAM's key players receive in dangerous areas, what are they most likely to do on the ball?",
        "description_de" : "Was machen die Schlüsselspieler von TEAM am häufigsten mit dem Ball, wenn sie ihn in gefährlichen Räumen erhalten?",
        "sort_order" : 4,
        "phase": "attack"
    }
