import pandas as pd
import numpy as np
import pytest
from pandas.api.types import is_datetime64_any_dtype as is_datetime

from utils.preprocessing import (
    reformat_columns,
    combine_dataframes,
    encode_categorical_columns,
    divide_by_games_played,
)

# ---------- Fixtures ----------
@pytest.fixture
def sample_dataframe():
    """Fixture to create a small sample dataframe."""
    return pd.DataFrame({
        "Season_type": ["Regular%20Season", "Playoffs"],
        "year": ["2012-13", "2015-16"],
        "PLAYER": ["John Doe", "Jane Smith"],
        "TEAM": ["Lakers", "Bulls"],
        "GP": [10, 5],
        "POINTS": [100, 50],
        "Unnamed: 0": [1, 2]  # To test dropping unnamed columns
    })


# ---------- Tests ----------

def test_reformat_columns(sample_dataframe):
    """Test reformat_columns removes 'Unnamed' and formats year correctly."""
    result = reformat_columns(sample_dataframe)

    # 1. Ensure it returns a DataFrame
    assert isinstance(result, pd.DataFrame)

    # 2. Ensure 'Unnamed' column is dropped
    assert not any(col.lower().startswith("unnamed") for col in result.columns)

    # 3. Ensure year column is converted to datetime
    assert is_datetime(result['year']), "'year' column should be datetime"

    # 4. Ensure base year is correctly extracted
    assert result.loc[0, 'year'] == pd.Timestamp("2012-01-01")


def test_combine_dataframes(sample_dataframe):
    """Test that combine_dataframes merges and reformats two dataframes."""
    df1 = sample_dataframe.copy()
    df2 = sample_dataframe.copy()
    combined = combine_dataframes([df1, df2])

    # Should double the number of rows
    assert combined.shape[0] == df1.shape[0] + df2.shape[0]

    # 'Unnamed' columns should be removed
    assert not any(col.lower().startswith("unnamed") for col in combined.columns)


def test_encode_categorical_columns(sample_dataframe):
    """Test categorical encoding of PLAYER, TEAM, and Season_type."""
    reformatted = reformat_columns(sample_dataframe)
    encoded_df, player_map, team_map = encode_categorical_columns(reformatted)

    # Ensure original columns were encoded and mappings returned
    assert "player_encoded" in encoded_df.columns
    assert "team_encoded" in encoded_df.columns
    assert "season_type_encoded" in encoded_df.columns

    assert isinstance(player_map, dict)
    assert isinstance(team_map, dict)



def test_divide_by_games_played(sample_dataframe):
    """Test division of numeric columns by GP."""
    df = sample_dataframe.copy()
    df = reformat_columns(df)
    encoded_df, _, _ = encode_categorical_columns(df)
    result = divide_by_games_played(encoded_df)

    # GP should be dropped after division
    assert "GP" not in result.columns

    # Ensure division happened correctly
    expected_points_per_game = round(sample_dataframe.loc[0, "POINTS"] / sample_dataframe.loc[0, "GP"], 1)
    assert result.loc[0, "POINTS"] == expected_points_per_game


def test_divide_by_games_played_missing_column():
    """Test error raised when GP column is missing."""
    df = pd.DataFrame({"POINTS": [10, 20]})
    with pytest.raises(ValueError, match="The DataFrame does not contain a 'GP' column."):
        divide_by_games_played(df)
