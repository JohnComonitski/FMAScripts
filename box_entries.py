from FootballMatchAnalysis.analysis.sequence import *
from multi_match_analysis import * 

def box_entries(api, matches, team):
    entries = {
        "Entries": [],
        "Players" : {}
    }

    for match in matches:
       sequences = match.sequences

       for sequence in sequences:
            if str(team) != str(sequence["Team"]):
                continue

            breakdown = sequence_stats(match, sequence)
            if breakdown["Reaches Box"]:
                for player in breakdown["Who Entered the Box"]:
                    player_id = player.split("Player")[1]
                    player = api.db.get("players", int(player_id))

                    if player_id not in entries["Players"]:
                        entries["Players"][player_id] = {
                            "id": player_id,
                            "fapi_id": player.fapi_id,
                            "name" : player.name()
                        }

                to = None
                if breakdown["How Was the Box Entered"] != "Dribble":
                   to = breakdown["Who Entered the Box"][1]

                entry = {
                    "How Was the Box Entered" : breakdown["How Was the Box Entered"],
                    "From" : breakdown["Who Entered the Box"][0],
                    "To" : to,
                    "Lane Started" : breakdown["Lanes to Enter the Box"][0],
                    "Lane Ended" : breakdown["Lanes to Enter the Box"][1]
                }
                entries["Entries"].append(entry)

    return {
        "data" : entries,
        "title" : "Box Entries",
        "title_de" : "Strafraumeintritte",
        "description" : "An analysis of how TEAM is entering their opposition's box.",
        "description_de" : "Eine Analyse, wie TEAM in den gegnerischen Strafraum gelangt.", 
        "sort_order" : 3,
        "phase": "attack"
    }


