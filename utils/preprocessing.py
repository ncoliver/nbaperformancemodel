import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder


def reformat_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean up DataFrame:
      - Replace '%20' and underscores with spaces in Season_type.
      - Extract base year (e.g., '2012-13' -> 2012-01-01).
      - Drop columns named 'Unnamed'.
    """
    df = df.copy()

    # Clean Season_type
    if "Season_type" in df.columns:
        df["Season_type"] = (
            df["Season_type"]
            .astype(str)
            .str.replace("%20", " ", regex=False)
            .str.replace("_", " ", regex=False)
            .str.strip()
        )

    # Clean year
    if "year" in df.columns:
        df["year"] = pd.to_datetime(df["year"].astype(str).str.split("-").str[0], format="%Y", errors="coerce")

    # Drop any unnamed columns
    df = df.loc[:, ~df.columns.str.contains(r"^Unnamed", case=False)]

    return df


def combine_dataframes(frames: list[pd.DataFrame]) -> pd.DataFrame:
    """Reformat and combine multiple DataFrames into one."""
    return pd.concat([reformat_columns(f) for f in frames], axis=0, ignore_index=True)


def encode_categorical_columns(df: pd.DataFrame):
    """
    Encode categorical columns:
      - Season_type -> 0 for Regular Season, 1 for Playoffs
      - PLAYER and TEAM -> Label encoded
      - Drop noisy text/ID columns
    Returns: (encoded_df, player_mapping, team_mapping)
    """
    df = df.copy()

    # Encode Season_type
    if "Season_type" in df.columns:
        df["season_type_encoded"] = (
            df["Season_type"].str.lower().map({"regular season": 0, "playoffs": 1}).fillna(0).astype(int)
        )
    else:
        df["season_type_encoded"] = 0

    # PLAYER encoding
    player_mapping = {}
    if "PLAYER" in df.columns:
        player_encoder = LabelEncoder()
        df["player_encoded"] = player_encoder.fit_transform(df["PLAYER"].astype(str))
        player_mapping = dict(zip(player_encoder.classes_, player_encoder.transform(player_encoder.classes_)))

    # TEAM encoding
    team_mapping = {}
    if "TEAM" in df.columns:
        team_encoder = LabelEncoder()
        df["team_encoded"] = team_encoder.fit_transform(df["TEAM"].astype(str))
        team_mapping = dict(zip(team_encoder.classes_, team_encoder.transform(team_encoder.classes_)))

    # Drop noisy columns
    df.drop(
        columns=["PLAYER_ID", "TEAM_ID", "Season_type", "AST_TOV", "STL_TOV"],
        errors="ignore",
        inplace=True,
    )

    return df, player_mapping, team_mapping


def divide_by_games_played(df: pd.DataFrame) -> pd.DataFrame:
    """
    Divide numeric columns by GP (Games Played) to create per-game stats.
    Drops GP column afterward.
    """
    if "GP" not in df.columns:
        raise ValueError("The DataFrame does not contain a 'GP' column.")

    df = df.copy()
    numeric_cols = [c for c in df.select_dtypes(include="number").columns if c != "GP"]

    with np.errstate(divide="ignore", invalid="ignore"):
        df[numeric_cols] = df[numeric_cols].div(df["GP"], axis=0).round(1)

    df.replace([np.inf, -np.inf], np.nan, inplace=True)
    df.drop(columns="GP", inplace=True)

    return df


def preprocess_data(
    regular_csv: str = "data/Regular_Season.csv",
    playoffs_csv: str = "data/Playoffs.csv",
):
    """
    Full pipeline:
      - Read CSVs
      - Reformat
      - Combine
      - Encode
      - Calculate per-game averages
    Returns:
      - By default: averaged DataFrame
      - If return_mappings=True: (averaged_df, player_mapping, team_mapping)
    """
    
    
    regular_df = pd.read_csv(regular_csv)
    playoffs_df = pd.read_csv(playoffs_csv)

    # Process
    combined = combine_dataframes([regular_df, playoffs_df])
    encoded_df, player_map, team_map = encode_categorical_columns(combined)
    averaged_df = divide_by_games_played(encoded_df)

    return averaged_df, player_map, team_map
