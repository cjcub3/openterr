from config import (
    START_POPULATION,
    TROOP_FRACTION,
    TROOP_REFERENCE,
    TROOP_SPEED_EXPONENT,
)


class Player:
    """Dynamic statistics belonging to one player."""

    def __init__(self, player_id, population=START_POPULATION):
        self.id = player_id
        self.population = population
        self.active_troops = 0

    @property
    def attack_ratio(self):
        return TROOP_FRACTION

    def send_troops(self):
        """Send the configured fraction of the current population.

        Returns the number of troops sent.
        """
        troops = int(self.population * TROOP_FRACTION)

        if troops <= 0:
            return 0

        self.population -= troops
        self.active_troops += troops

        return troops

    def troop_speed(self):
        """Expansion speed multiplier based on the current army size."""
        if self.active_troops <= 0:
            return 0.0

        return (
            self.active_troops / TROOP_REFERENCE
        ) ** TROOP_SPEED_EXPONENT
