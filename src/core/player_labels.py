"""Formatting helpers for concise player identification."""

_POSITION_NAMES = {
    "NBA": {
        "PG": "Point Guard",
        "SG": "Shooting Guard",
        "SF": "Small Forward",
        "PF": "Power Forward",
        "C": "Center",
        "G": "Guard",
        "F": "Forward",
    },
    "NFL": {
        "QB": "Quarterback",
        "RB": "Running Back",
        "FB": "Fullback",
        "WR": "Wide Receiver",
        "TE": "Tight End",
        "C": "Center",
        "G": "Guard",
        "T": "Tackle",
        "OT": "Offensive Tackle",
        "OG": "Offensive Guard",
        "OL": "Offensive Lineman",
        "DE": "Defensive End",
        "DT": "Defensive Tackle",
        "DL": "Defensive Lineman",
        "NT": "Nose Tackle",
        "LB": "Linebacker",
        "MLB": "Middle Linebacker",
        "OLB": "Outside Linebacker",
        "CB": "Cornerback",
        "S": "Safety",
        "FS": "Free Safety",
        "SS": "Strong Safety",
        "DB": "Defensive Back",
        "K": "Kicker",
        "P": "Punter",
        "LS": "Long Snapper",
        "EDGE": "Edge Rusher",
    },
    "SOCCER": {
        "GK": "Goalkeeper",
        "D": "Defender",
        "DF": "Defender",
        "CB": "Center Back",
        "LB": "Left Back",
        "RB": "Right Back",
        "LWB": "Left Wing Back",
        "RWB": "Right Wing Back",
        "M": "Midfielder",
        "MF": "Midfielder",
        "DM": "Defensive Midfielder",
        "CDM": "Defensive Midfielder",
        "CM": "Central Midfielder",
        "AM": "Attacking Midfielder",
        "CAM": "Attacking Midfielder",
        "F": "Forward",
        "FW": "Forward",
        "ST": "Striker",
        "LW": "Left Winger",
        "RW": "Right Winger",
    },
}

def format_player_label(
    name: str,
    team_abbreviation: str = "",
    position_abbreviation: str = "",
    sport: str = "",
    jersey_number: str = "",
) -> str:
    tags = []
    if team_abbreviation and team_abbreviation.strip():
        tags.append(team_abbreviation.strip().upper())
    if position_abbreviation and position_abbreviation.strip():
        abbreviation = position_abbreviation.strip()
        position_name = (
            _POSITION_NAMES.get(sport.upper(), {}).get(abbreviation.upper())
            or abbreviation.title()
        )
        jersey = (
            str(jersey_number).strip()
            if jersey_number is not None
            else ""
        )
        if jersey:
            position_name = f"{position_name} #{jersey}"
        tags.append(position_name)
    return f"[{' '.join(tags)}] {name}" if tags else name


def format_athlete_label(
    athlete: dict,
    team_abbreviation: str = "",
    sport: str = "",
) -> str:
    name = athlete.get("fullName") or athlete.get("displayName") or ""
    position = athlete.get("position")
    jersey_number = athlete.get("jersey")
    if jersey_number in (None, ""):
        jersey_number = athlete.get("uniformNumber") or ""
    jersey_number = str(jersey_number) if jersey_number is not None else ""
    if isinstance(position, dict):
        position = (
            position.get("displayName")
            or position.get("name")
            or position.get("abbreviation", "")
        )
    return format_player_label(
        name,
        team_abbreviation,
        position or "",
        sport,
        jersey_number,
    )
