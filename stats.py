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

def calculate_pass_rating(df):

    passes = df[df["action"] == "Pass"]

    players = df["player_number"].unique()

    results = []

    for player in players:
        player_passes = passes[passes["player_number"] == player]
        total_passes = len(player_passes)


        if total_passes == 0:
            avg_pass = 0.0
        else:
            avg_pass = pd.to_numeric(player_passes["grade"], errors="coerce").mean()

        if pd.isna(avg_pass): avg_pass = 0.0

        results.append({
            "Player": player,
            "Total Passes": total_passes,
            "Avg Pass Rating": round(avg_pass, 2)
        })
        
    return pd.DataFrame(results)

def calculate_serve_stats(df):
    serves = df[df["action"] == "Serve"]
    players = df["player_number"].unique()
    results = []

    for player in players:
        player_serves = serves[serves["player_number"] == player]

        total_serves = len(player_serves)
        errors = len(player_serves[player_serves["grade"] == "Error"])
        aces = len(player_serves[player_serves["grade"] == "Ace"])

        if total_serves == 0:
            serv_eff = 0.0
        else:
            serv_eff = (aces - errors) / total_serves

        results.append({
            "Player": player,
            "Aces": aces,
            "Errors": errors,
            "Total Serves": total_serves,
            "Serve Eff": round(serv_eff, 3)
        })

    return pd.DataFrame(results)

def calculate_rotation_stats(df):
    rotations = sorted(df["rotation"].unique())
    results = []

    for rot in rotations:
        rot_df = df[df["rotation"] == rot]

        kills = len(rot_df[(rot_df["action"] == "Attack") & (rot_df["grade"] == "Kill")])
        aces = len(rot_df[(rot_df["action"] == "Serve") & (rot_df["grade"] == "Ace")])
        errors = len(rot_df[rot_df["grade"] == "Error"])

        points_won = kills + aces

        results.append({
            "Rotation": f"R{rot}",
            "Points Won (K+A)": points_won,
            "Errors": errors,
            "Net": points_won - errors,
        })

    return pd.DataFrame(results)


if __name__ == "__main__":
    sample_df = pd.read_csv("data/sample_match.csv")
    print("--- Hitting % ---")
    print(calculate_hitting_percentage(sample_df))
    print("\n--- Pass Rating ---")
    print(calculate_pass_rating(sample_df))
    print("\n--- Serve Stats ---")
    print(calculate_serve_stats(sample_df))
    print("\n--- Rotation Stats ---")
    print(calculate_rotation_stats(sample_df))