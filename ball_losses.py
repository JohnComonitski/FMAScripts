from multi_match_analysis import * 

def ball_losses(api, matches, team):
    ball_losses = {
        "Players" : {},
        "Ball Losses" : {}
    }
    data_col = "Ball Losses"

    for match in matches:
        for possession in match.time_on_ball:
            if is_valid_possession(possession) is False:
                continue

            if str(possession["Team"]) != str(team):
                continue

            if possession["Player"] is None or str(possession["Player"]) == "nan":
                continue

            player_id = possession["Player"].split("Player")[1]
            player = api.db.get("players", int(player_id))

            if player_id not in ball_losses["Players"]:
                ball_losses["Players"][player_id] = {
                    "id": player_id,
                    "fapi_id": player.fapi_id,
                    "name" : player.name()
                }

            if player_id not in ball_losses[data_col]:
                ball_losses[data_col][player_id] = {
                    "Possessions" : 0,
                    "Ball Losses" : 0,
                    "Outcomes" : {
                        "Miss Pass" : 0,
                        "Ball Out" : 0,
                        "Misscontrolled" : 0,
                        "Dispossessed" : 0
                    },
                    "Ball Losses by Zone" : {},
                }

            end_event = how_possession_ends(match, possession)
            if end_event is None:
                continue
            
            how_it_ended = f"{end_event['Type']}/{end_event['Subtype']}"

            end_location = possession_ending_location(match, possession)
            if end_location is None:
                continue

            zone = f"Zone {what_zone(end_location)}"

            ball_loss = False
            ball_losses[data_col][player_id]["Possessions"] = ball_losses[data_col][player_id]["Possessions"] + 1
            if how_it_ended in ['BALL LOST/HEAD-INTERCEPTION', 'BALL LOST/HEAD', 'BALL LOST/DEEP BALL', 'BALL LOST/INTERCEPTION', 'BALL LOST/CROSS-INTERCEPTION', 'BALL LOST/REFEREE HIT', 'BALL LOST/GOAL KICK']:
                ball_losses[data_col][player_id]["Ball Losses"] = ball_losses[data_col][player_id]["Ball Losses"] + 1
                ball_losses[data_col][player_id]["Outcomes"]["Miss Pass"] = ball_losses[data_col][player_id]["Outcomes"]["Miss Pass"] + 1
                ball_loss = True
            elif "BALL OUT" in how_it_ended:
                ball_losses[data_col][player_id]["Ball Losses"] = ball_losses[data_col][player_id]["Ball Losses"] + 1
                ball_losses[data_col][player_id]["Outcomes"]["Ball Out"] = ball_losses[data_col][player_id]["Outcomes"]["Ball Out"] + 1
                ball_loss = True
            elif how_it_ended in ['BALL LOST/nan',]:
                ball_losses[data_col][player_id]["Ball Losses"] = ball_losses[data_col][player_id]["Ball Losses"] + 1
                ball_losses[data_col][player_id]["Outcomes"]["Misscontrolled"] = ball_losses[data_col][player_id]["Outcomes"]["Misscontrolled"] + 1
                ball_loss = True
            elif how_it_ended in ['BALL LOST/FORCED', 'CHALLENGE/TACKLE-LOST','CHALLENGE/GROUND-LOST','CHALLENGE/TACKLE-FAULT-LOST','BALL LOST/THEFT']:
                ball_losses[data_col][player_id]["Ball Losses"] = ball_losses[data_col][player_id]["Ball Losses"] + 1
                ball_losses[data_col][player_id]["Outcomes"]["Dispossessed"] = ball_losses[data_col][player_id]["Outcomes"]["Dispossessed"] + 1
                ball_loss = True

            if ball_loss:
                if zone not in ball_losses[data_col][player_id]["Ball Losses by Zone"]:
                    ball_losses[data_col][player_id]["Ball Losses by Zone"][zone] = 0
                ball_losses[data_col][player_id]["Ball Losses by Zone"][zone] = ball_losses[data_col][player_id]["Ball Losses by Zone"][zone] + 1

    return {
        "data" : ball_losses,
        "title" : "Ball Losses",
        "title_de" : "Ballverluste",
        "description" : "How is TEAM losing the ball and who's most likely to lose possession?",
        "description_de" : "Wie verliert TEAM den Ball und welche Spieler verlieren ihn am häufigsten?",
        "sort_order" : 1,
        "phase": "defensive_transition"
    }