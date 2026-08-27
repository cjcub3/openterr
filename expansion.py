import heapq
import numpy as np

from config import (
    DIRECTIONS,
    CASUALTIES_PER_PIXEL,
    TERRAIN_WIDTH,
    TERRAIN_HEIGHT,
    DIRECTIONS_4
)
from player import Player
from territory import Territory
from map_data import MapData


class Expansion:
    """Weighted wavefront expansion for one player.

    The static terrain cost comes from MapData.

    The dynamic cost array stores the cheapest accumulated terrain cost
    discovered so far from the player's territory.

    expansion_progress advances according to the player's current army
    size, so reinforcing an existing attack accelerates the entire front.
    """

    def __init__(
        self,
        player: Player,
        map_data: MapData,
        territory: Territory,
    ):
        self.player = player
        self.map = map_data
        self.territory = territory

        self.cost = np.full(
            (TERRAIN_HEIGHT, TERRAIN_WIDTH),
            np.inf,
            dtype=np.float32,
        )

        # Only currently discovered boundary pixels are in this heap.
        self.heap = []

        self.frontier = set()
        self.frontline = set()
        self.frontline_mask = np.zeros(
            (TERRAIN_HEIGHT, TERRAIN_WIDTH),
            dtype=np.bool_,
        )

        self.progress = 0.0
        self.active = False

        # Pixels captured during the most recent update.
        # The renderer uses these to determine which chunks are dirty.
        self.changed_pixels = set()

        # Main loop can use this to know whether rendering needs updating.
        self.changed = False

    def initialize_frontier(self):
        """Find land pixels immediately outside the player's territory."""
        self.frontier.clear()

        ys, xs = np.where(
            self.territory.owner == self.player.id
        )

        for x, y in zip(xs, ys):
            for dx, dy, _distance in DIRECTIONS:
                nx = x + dx
                ny = y + dy

                if not (
                    0 <= nx < TERRAIN_WIDTH and
                    0 <= ny < TERRAIN_HEIGHT
                ):
                    continue

                if self.territory.owner[ny, nx] != 0:
                    continue

                if not np.isfinite(self.map.terrain_cost[ny, nx]):
                    continue

                self.frontier.add((nx, ny))
                
    def initialize_frontline(self):
        self.frontline.clear()
        self.frontline_mask.fill(False)

        ys, xs = np.where(
            self.territory.owner == self.player.id
        )

        for x, y in zip(xs, ys):
            self.update_frontline_pixel(x, y)

    def _initialize_wave(self):
        """Seed Dijkstra from the current territory boundary."""
        self.cost.fill(np.inf)
        self.heap.clear()

        ys, xs = np.where(
            self.territory.owner == self.player.id
        )

        for x, y in zip(xs, ys):
            self.cost[y, x] = 0.0

        for x, y in self.frontier:
            terrain = self.map.terrain_cost[y, x]

            if np.isfinite(terrain):
                self.cost[y, x] = terrain

                heapq.heappush(
                    self.heap,
                    (float(terrain), x, y),
                )

        self.progress = 0.0

    def start(self):
        """Start/resume expansion from the player's current territory."""
        if self.player.active_troops < CASUALTIES_PER_PIXEL:
            return False

        if not self.active:
            self.initialize_frontier()
            self._initialize_wave()

        self.active = True
        return True

    def add_neighbour(self, x, y, new_cost):
        """Relax one Dijkstra node."""
        if not (
            0 <= x < TERRAIN_WIDTH and
            0 <= y < TERRAIN_HEIGHT
        ):
            return

        if self.territory.owner[y, x] != 0:
            return

        if not np.isfinite(self.map.terrain_cost[y, x]):
            return

        if new_cost >= self.cost[y, x]:
            return

        self.cost[y, x] = new_cost
        self.frontier.add((x, y))

        heapq.heappush(
            self.heap,
            (float(new_cost), x, y),
        )

    def add_neighbours(self, x, y, current_cost):
        """Relax all eight neighbouring pixels."""
        for dx, dy, distance in DIRECTIONS:
            nx = x + dx
            ny = y + dy

            terrain = (
                self.map.terrain_cost[ny, nx]
                if 0 <= nx < TERRAIN_WIDTH
                and 0 <= ny < TERRAIN_HEIGHT
                else np.inf
            )

            if not np.isfinite(terrain):
                continue

            self.add_neighbour(
                nx,
                ny,
                current_cost + terrain * distance,
            )

    def _capture(self, x, y, cost):
        self.territory.capture(
            x,
            y,
            self.player.id,
        )

        self.frontier.discard((x, y))

        self.player.active_troops -= CASUALTIES_PER_PIXEL

        self.add_neighbours(x, y, cost)

        self.update_frontline_around(x, y)

        self.changed_pixels.add((x, y))
        self.changed = True

    def _process_reachable_pixels(self):
        """Capture every pixel currently reachable by progress."""
        while self.heap:
            cost, x, y = heapq.heappop(self.heap)

            # Ignore stale heap entries.
            if cost != self.cost[y, x]:
                continue

            # It may have been captured already.
            if self.territory.owner[y, x] != 0:
                continue

            # Heap is ordered, so no later pixel can be reachable either.
            if cost > self.progress:
                heapq.heappush(
                    self.heap,
                    (cost, x, y),
                )
                break

            if self.player.active_troops < CASUALTIES_PER_PIXEL:
                self.active = False
                break

            self._capture(x, y, cost)

        if not self.heap:
            self.active = False

        if self.player.active_troops < CASUALTIES_PER_PIXEL:
            self.active = False

    def update(self, delta_time):
        """Advance the expansion by one simulation frame."""
        self.changed = False
        self.changed_pixels.clear()

        if not self.active:
            return

        if self.player.active_troops < CASUALTIES_PER_PIXEL:
            self.active = False
            return

        self.progress += (
            self.player.troop_speed() * delta_time
        )

        self._process_reachable_pixels()

    def update_frontline_pixel(self, x, y):
        """Update whether one pixel is on the visual territory boundary."""

        if not (
            0 <= x < TERRAIN_WIDTH and
            0 <= y < TERRAIN_HEIGHT
        ):
            return

        # Only our own territory can be frontline.
        if self.territory.owner[y, x] != self.player.id:
            self.frontline.discard((x, y))
            self.frontline_mask[y, x] = False
            return

        # Look for wilderness in any of the 4 directions.
        for dx, dy, in DIRECTIONS_4:

            nx = x + dx
            ny = y + dy

            if not (
                0 <= nx < TERRAIN_WIDTH
                and 0 <= ny < TERRAIN_HEIGHT
            ):
                continue

            if self.territory.owner[ny, nx] == 0:
                self.frontline.add((x, y))
                self.frontline_mask[y, x] = True
                return

        self.frontline.discard((x, y))
        self.frontline_mask[y, x] = False

    def update_frontline_around(self, x, y):
        """Only pixels affected by this capture need updating."""

        self.update_frontline_pixel(x, y)

        for dx, dy in DIRECTIONS_4:

            nx = x + dx
            ny = y + dy

            if (
                0 <= nx < TERRAIN_WIDTH
                and 0 <= ny < TERRAIN_HEIGHT
            ):
                self.update_frontline_pixel(nx, ny)