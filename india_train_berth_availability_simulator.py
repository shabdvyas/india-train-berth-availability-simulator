"""India Train Berth Availability Simulator (seeded simulation)."""
import random
from dataclasses import dataclass, field

FARE_PER_KM = {"SL": 0.65, "3A": 1.75, "2A": 2.50, "1A": 4.20, "CC": 1.60}
BERTH_TYPES = ["Lower", "Middle", "Upper", "Side Lower", "Side Upper"]

@dataclass
class CoachClass:
    code: str
    coaches: int
    berths_per_coach: int
    booked: int = 0
    rac: int = 0
    waitlist: int = 0

    @property
    def capacity(self):
        return self.coaches * self.berths_per_coach

    @property
    def available(self):
        return max(0, self.capacity - self.booked)

def sample_train():
    return [
        CoachClass("SL", 8, 72), CoachClass("3A", 4, 64),
        CoachClass("2A", 2, 46), CoachClass("1A", 1, 24),
    ]

def simulate_bookings(classes, days=30, seed=42):
    rng = random.Random(seed)
    for day in range(days):
        demand_factor = 1.0 + day / days       # demand rises near journey
        for coach in classes:
            new_bookings = int(rng.randint(2, 14) * demand_factor)
            cancellations = rng.randint(0, 3)
            coach.booked = max(0, coach.booked - cancellations)
            for _ in range(new_bookings):
                if coach.available > 0:
                    coach.booked += 1
                elif coach.rac < coach.coaches * 10:
                    coach.rac += 1
                else:
                    coach.waitlist += 1
    return classes

def confirmation_chance(coach, wl_position):
    """Rough chance a waitlist ticket confirms, from capacity churn."""
    if wl_position <= 0:
        return 100.0
    expected_cancellations = coach.capacity * 0.12
    chance = expected_cancellations / (wl_position + expected_cancellations) * 100
    return round(min(98.0, chance), 1)

def fare(code, distance_km):
    base = FARE_PER_KM[code] * distance_km
    reservation = 40 if code != "SL" else 20
    superfast = 45 if code in ("3A", "2A", "1A") else 30
    return round(base + reservation + superfast)

def status_label(coach):
    if coach.available > 0:
        return f"AVAILABLE {coach.available}"
    if coach.rac > 0 and coach.waitlist == 0:
        return f"RAC {coach.rac}"
    return f"WL {coach.waitlist}"

def berth_allotment(seed=3):
    rng = random.Random(seed)
    return [(f"Passenger {i+1}", rng.choice(BERTH_TYPES),
             f"{rng.choice(['S','B','A'])}{rng.randint(1,8)}-{rng.randint(1,72)}")
            for i in range(6)]

def main():
    print("=== India Train Berth Availability Simulator ===")
    print("Train 12951 Mumbai Central - New Delhi Rajdhani (sample), 1384 km")
    classes = simulate_bookings(sample_train())
    print(f"\n{'Class':6s} {'Capacity':>9s} {'Booked':>7s} {'Status':>14s} {'Fare':>8s}")
    for coach in classes:
        print(f"{coach.code:6s} {coach.capacity:9d} {coach.booked:7d} "
              f"{status_label(coach):>14s} Rs {fare(coach.code, 1384):>5,}")
    print("\nWaitlist confirmation chances (estimate):")
    for coach in classes:
        for position in (5, 15, 30, 60):
            print(f"  {coach.code} WL {position:2d}: {confirmation_chance(coach, position):5.1f}%")
        print()
    print("Sample berth allotment:")
    for name, berth, seat in berth_allotment():
        print(f"  {name}: {seat} ({berth})")
    print("\nTips: Tatkal opens 10 AM (AC) / 11 AM (non-AC) a day before;")
    print("charts usually prepare about 4 hours before departure.")
    print("Note: simulation only, not live IRCTC availability.")

if __name__ == "__main__":
    main()

def extra_demo():
    print("\nExtra checks (fares by distance, 3A):")
    for km in (300, 700, 1384, 2000):
        print(f"  {km:5d} km -> Rs {fare('3A', km):,}")

if __name__ == "__main__":
    extra_demo()
