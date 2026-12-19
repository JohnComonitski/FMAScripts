from multi_match_analysis import * 

def shots_allowed(api, matches, team):
    shot_data = {
        "Shots": []
    }

    for match in matches:
        events = match.events
        events = events[events["Team"] != int(team)]
        shts = events[events["Type"] == "SHOT"]

        for i, shot in shts.iterrows():
            point = ( shot["Start X"], shot["Start Y"] )
            zone = what_zone(point)
            
            is_goal = False
            if "GOAL" in shot["Subtype"]:
                is_goal = True

            breakdown = analyze_shot(match, shot)

            shot_data["Shots"].append({
                'Possession Type': breakdown['Possession Type'],
                'Delivery Type': breakdown['Delivery Type'],
                'Shot Type': breakdown['Shot Type'],
                'Zone' : f'Zone {zone}',
                'Goal' : is_goal
            })

    return {
        "data" : shot_data,
        "title" : "Shots Allowed",
        "title_de" : "Zugelassene Schüsse",
        "description" : "What kind of shots is TEAM allowing?",
        "description_de" : "Welche Arten von Schüssen lässt TEAM zu?",
        "sort_order" : 2,
        "phase": "defense"
    }