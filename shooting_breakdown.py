from multi_match_analysis import * 

def shooting_breakdown(api, matches, team):
    shot_data = {
        "Shots": [],
        "Players" : {}
    }

    for match in matches:
        events = match.events
        events = events[events["Team"] == int(team)]
        shts = events[events["Type"] == "SHOT"]

        for i, shot in shts.iterrows():
            shooter_id = shot["From"].split("Player")[1]
            shooter = api.db.get("players", int(shooter_id))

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
            zone = what_zone(point)
            
            is_goal = False
            if "GOAL" in shot["Subtype"]:
                is_goal = True

            breakdown = analyze_shot(match, shot)

            shot_data["Shots"].append({
                "Goal Scorer" : shooter_id,
                "Assist From" : assister_id,
                'Possession Type': breakdown['Possession Type'],
                'Delivery Type': breakdown['Delivery Type'],
                'Shot Type': breakdown['Shot Type'],
                'Zone' : f'Zone {zone}',
                'Goal' : is_goal
            })

    return {
        "data" : shot_data,
        "title" : "How are goals scored?",
        "title_de" : "Wie Werden Tore Erzielt?",
        "description" : "A breakdown of the the shots taken by TEAM and how they score.",
        "description_de" : "Eine Analyse der Torschüsse von TEAM und wie sie ihre Tore erzielt.",
        "sort_order" : 2,
        "phase": "attack"
    }



