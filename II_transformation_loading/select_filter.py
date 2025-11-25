class SelectFilter:
    def __init__(self):
        self.exclude_columns = {
            "Country": [],
            "League": [],
            "Match": ["home_player_X1", "home_player_X2", "home_player_X3", "home_player_X4",
                      "home_player_X5", "home_player_X6", "home_player_X7", "home_player_X8",
                      "home_player_X9", "home_player_X10", "home_player_X11",
                      "home_player_Y1", "home_player_Y2", "home_player_Y3", "home_player_Y4",
                      "home_player_Y5", "home_player_Y6", "home_player_Y7", "home_player_Y8",
                      "home_player_Y9", "home_player_Y10", "home_player_Y11",
                      "away_player_X1", "away_player_X2", "away_player_X3", "away_player_X4",
                      "away_player_X5","away_player_X6", "away_player_X7","away_player_X8",
                      "away_player_X9", "away_player_X10", "away_player_X11",
                      "away_player_Y1", "away_player_Y2", "away_player_Y3", "away_player_Y4",
                      "away_player_Y5", "away_player_Y6", "away_player_Y7", "away_player_Y8",
                      "away_player_Y9", "away_player_Y10", "away_player_Y11",
                      "home_player_1", "home_player_2", "home_player_3", "home_player_4",
                      "home_player_5", "home_player_6", "home_player_7", "home_player_8",
                      "home_player_9", "home_player_10", "home_player_11",
                      "away_player_1", "away_player_2", "away_player_3", "away_player_4",
                      "away_player_5", "away_player_6", "away_player_7", "away_player_8",
                      "away_player_9", "away_player_10", "away_player_11",
                      "B365H", "B365D", "B365A", "BWH", "BWD", "IWH", "IWD", "IWA",
                      "LBH", "LBD", "LBA", "PSH", "PSD", "PSA", "WHH", "WHD", "WHA", "GBA", "GBD", "GBH",
                      "SJH", "SJD", "SJA", "VCA", "VCD", "VCH", "BSD", "BSA", "BSH", "BWA", "SJH",
                      "cross", "possession", "corner", "goal", "card", "shoton", "shotoff", "foulcommit"
                      ],
            "Player": [],
            "Player_Attributes": ["gk_diving", "gk_handling", "gk_kicking", "gk_positioning",
                                  "gk_reflexes", "curve", "free_kick_accuracy", "ball_control",
                                  "long_passing", "short_passing","shot_power", "long_shots", "interceptions",
                                  "standing_tackle", "sliding_tackle"],
            "Team": [],
            "Team_Attributes": ["buildUpPlayDribblingClass","buildUpPlayPassingClass", "buildUpPlayPositioningClass",
                                "buildUpPlaySpeedClass","chanceCreationShootingClass",
                                "chanceCreationPassingClass", "chanceCreationPositioningClass", "chanceCreationCrossingClass",
                                "defenceTeamWidthClass", "defenceAggressionClass",
                                "defenceDefenderLineClass", "defenceAggressionClass", "defencePressureClass",],

        }

    def get_columns(self, table_name, all_columns):
        exclude_columns = self.exclude_columns.get(table_name, [])
        return [col for col in all_columns if col not in exclude_columns]