import pandas as pd

def calculate_hitting_percentage(df):

    attacks = df[df["action"] == "Attack"]
    
    players = df["player_number"].unique()
    
    results = []
    
    for player in players:
        player_attacks = attacks[attacks["player_number"] == player]
        
        attempts = len(player_attacks)
        kills = len(player_attacks[player_attacks["grade"] == "Kill"])
        errors = len(player_attacks[player_attacks["grade"] == "Error"])
        
        if attempts == 0:
            hitting_pct = 0.0
        else:
            hitting_pct = (kills - errors) / attempts
            
        results.append({
            "Player": player,
            "Kills": kills,
            "Errors": errors,
            "Attempts": attempts,
            "Hitting %": round(hitting_pct, 3)
        })
        
    return pd.DataFrame(results)

if __name__ == "__main__":
    sample_df = pd.read_csv("data/sample_match.csv")
    summary = calculate_hitting_percentage(sample_df)
    print(summary) 