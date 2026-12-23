from multi_match_analysis import * 

def shooting_tendencies(api, matches, team):
    shot_data = {
        "Players" : {},
        "Shooters" : {}
    }

    for match in matches:
        events = match.events
        events = events[events["Team"] == int(team)]
        shts = events[events["Type"] == "SHOT"]

        for i, shot in shts.iterrows():
            shooter_id = shot["From"].split("Player")[1]
            shooter = api.db.get("players", int(shooter_id))

            if shooter_id not in shot_data["Shooters"]:
                shot_data["Shooters"][shooter_id] = {
                    "Shots": 0,
                    "Goals" : 0,
                    "Shots By Type": {},
                    "Shots By Zone": {},
                    "One Touch Shots": 0,
                    "Create Their Own Shots": 0,
                    "Assisters": {}
                }
            
            if shooter_id not in shot_data["Players"]:
                shot_data["Players"][shooter_id] = {
                    "id": shooter_id,
                    "fapi_id": shooter.fapi_id,
                    "name" : shooter.name()
                }

            assist = find_assist(match, shot)
            assister_id = None
            if assist is not None:
                assister_id = assist["From"].split("Player")[1]
                assister = api.db.get("players", int(assister_id))

                if assister_id not in shot_data["Players"]:
                    shot_data["Players"][assister_id] = {
                        "id": assister_id,
                        "fapi_id": assister.fapi_id,
                        "name" : assister.name()
                    }

            point = ( shot["Start X"], shot["Start Y"] )
            zone = f"Zone {what_zone(point)}"

            is_goal = False
            if "GOAL" in shot["Subtype"]:
                is_goal = True

            breakdown = analyze_shot(match, shot)

            shot_data["Shooters"][shooter_id]["Shots"] = shot_data["Shooters"][shooter_id]["Shots"] + 1

            if is_goal:
                shot_data["Shooters"][shooter_id]["Goals"] = shot_data["Shooters"][shooter_id]["Goals"] + 1

            if breakdown['Shot Type'] == "One Touch Shot":
                shot_data["Shooters"][shooter_id]["One Touch Shots"] = shot_data["Shooters"][shooter_id]["One Touch Shots"] + 1

            if breakdown['Shot Type'] == "Distance Shot" or breakdown["Delivery Type"] == "Dribble":
                shot_data["Shooters"][shooter_id]["Create Their Own Shots"] = shot_data["Shooters"][shooter_id]["Create Their Own Shots"] + 1

            if breakdown['Shot Type'] not in shot_data["Shooters"][shooter_id]["Shots By Type"]:
                shot_data["Shooters"][shooter_id]["Shots By Type"][breakdown['Shot Type']] = 0
            shot_data["Shooters"][shooter_id]["Shots By Type"][breakdown['Shot Type']] = shot_data["Shooters"][shooter_id]["Shots By Type"][breakdown['Shot Type']] + 1

            if zone not in shot_data["Shooters"][shooter_id]["Shots By Zone"]:
                shot_data["Shooters"][shooter_id]["Shots By Zone"][zone] = 0
            shot_data["Shooters"][shooter_id]["Shots By Zone"][zone] = shot_data["Shooters"][shooter_id]["Shots By Zone"][zone] + 1

            if assister_id not in shot_data["Shooters"][shooter_id]["Assisters"]:
                shot_data["Shooters"][shooter_id]["Assisters"][assister_id] = 0
            shot_data["Shooters"][shooter_id]["Assisters"][assister_id] = shot_data["Shooters"][shooter_id]["Assisters"][assister_id] + 1

    return {
        "data" : shot_data,
        "title" : "Shooting Tendencies",
        "title_de" : "Abschlussverhalten",
        "description" : "A break down of TEAM's shots and insight into shooter tendencies.",
        "description_de" : "Eine Analyse der Torschüsse von TEAM und der bevorzugten Abschlussarten der einzelnen Spieler.",
        "sort_order" : 5,
        "phase": "attack"
    }