from __future__ import annotations

import math
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from .repository import RouteRepository


APP_TIMEZONE = ZoneInfo("America/Sao_Paulo")


class BusService:
    def __init__(self, repository: RouteRepository | None = None) -> None:
        self.repository = repository or RouteRepository()

    def get_line(self) -> dict[str, Any]:
        return self.repository.get_line()

    def list_points(self) -> list[dict[str, Any]]:
        return self.get_line()["points"]

    def get_point(self, point_id: str) -> dict[str, Any] | None:
        return next((point for point in self.list_points() if point["id"] == point_id), None)

    def list_directions(self) -> list[dict[str, Any]]:
        directions: list[dict[str, Any]] = []

        for direction in self.get_line()["directions"]:
            directions.append(
                {
                    **direction,
                    "origin": self.get_point(direction["origin_id"]),
                    "destination": self.get_point(direction["destination_id"]),
                }
            )

        return directions

    def get_direction(self, direction_id: str) -> dict[str, Any] | None:
        return next((direction for direction in self.list_directions() if direction["id"] == direction_id), None)

    def get_default_direction_id(self) -> str:
        return self.list_directions()[0]["id"]

    def get_direction_status(
        self, direction_id: str, now: datetime | None = None, limit: int = 5
    ) -> dict[str, Any] | None:
        direction = self.get_direction(direction_id)
        if direction is None:
            return None

        reference = now or self._now()
        next_departures = self._collect_future_trips(direction, reference, limit=limit)
        today_trips = self._build_trips_for_day(direction, reference.date(), reference)
        past_trips = [trip for trip in today_trips if trip["predicted_departure_dt"] < reference]
        past_trips.sort(key=lambda trip: trip["predicted_departure_dt"], reverse=True)
        last_departure = past_trips[0] if past_trips else None

        return {
            "line": self.get_line(),
            "direction": direction,
            "checked_at": reference,
            "service_active_today": self._is_service_day(reference.date()),
            "next_departure": next_departures[0] if next_departures else None,
            "next_departures": next_departures,
            "last_departure": last_departure,
            "notice": self._build_notice(reference, next_departures, last_departure),
        }

    def get_dashboard_cards(self, now: datetime | None = None) -> list[dict[str, Any]]:
        reference = now or self._now()
        cards: list[dict[str, Any]] = []

        for direction in self.list_directions():
            next_trip = self._collect_future_trips(direction, reference, limit=1)
            cards.append(
                {
                    "direction": direction,
                    "next_trip": next_trip[0] if next_trip else None,
                }
            )

        return cards

    def get_schedule_panels(self) -> list[dict[str, Any]]:
        terminal = self.get_point("terminal-vila-mariana")
        campus = self.get_point("fiap-aclimacao")
        panels: list[dict[str, Any]] = []

        for period_id, label in (("morning", "Manha"), ("night", "Noite")):
            items: list[dict[str, Any]] = []
            for direction in self.list_directions():
                window = self._get_window(direction, period_id)
                if window is None:
                    continue
                items.append(
                    {
                        "direction": direction,
                        "range_label": f"das {window['start']} as {window['end']}",
                        "departure_labels": self._generate_departure_labels(
                            window["start"],
                            window["end"],
                            self.get_line()["interval_minutes"],
                        ),
                    }
                )

            panels.append(
                {
                    "id": period_id,
                    "label": label,
                    "items": items,
                    "terminal_address": self._get_point_address(terminal, period_id),
                    "campus_address": self._get_point_address(campus, period_id),
                }
            )

        return panels

    def get_direction_briefs(self) -> list[dict[str, Any]]:
        briefs: list[dict[str, Any]] = []

        for direction in self.list_directions():
            periods: list[dict[str, Any]] = []
            for window in direction["windows"]:
                periods.append(
                    {
                        **window,
                        "departure_labels": self._generate_departure_labels(
                            window["start"],
                            window["end"],
                            self.get_line()["interval_minutes"],
                        ),
                    }
                )

            briefs.append({"direction": direction, "periods": periods})

        return briefs

    def get_metrics(self) -> dict[str, Any]:
        daily_departures = 0
        for direction in self.list_directions():
            for window in direction["windows"]:
                daily_departures += len(
                    self._generate_departure_labels(
                        window["start"],
                        window["end"],
                        self.get_line()["interval_minutes"],
                    )
                )

        return {
            "points": len(self.list_points()),
            "directions": len(self.list_directions()),
            "daily_departures": daily_departures,
            "interval_minutes": self.get_line()["interval_minutes"],
        }

    def _collect_future_trips(
        self, direction: dict[str, Any], reference: datetime, limit: int
    ) -> list[dict[str, Any]]:
        trips: list[dict[str, Any]] = []

        for service_date in self._next_service_dates(reference.date(), days_ahead=7):
            trips.extend(
                [
                    trip
                    for trip in self._build_trips_for_day(direction, service_date, reference)
                    if trip["predicted_departure_dt"] >= reference
                ]
            )
            if len(trips) >= limit:
                break

        trips.sort(key=lambda trip: trip["predicted_departure_dt"])
        return trips[:limit]

    def _build_trips_for_day(
        self, direction: dict[str, Any], service_date: date, reference: datetime
    ) -> list[dict[str, Any]]:
        if not self._is_service_day(service_date):
            return []

        trips: list[dict[str, Any]] = []
        interval = self.get_line()["interval_minutes"]

        for window in direction["windows"]:
            for departure_time in self._generate_departure_times(
                window["start"], window["end"], interval
            ):
                trips.append(
                    self._build_trip(
                        direction=direction,
                        departure_time=departure_time,
                        service_date=service_date,
                        period_label=window["label"],
                        reference=reference,
                    )
                )

        trips.sort(key=lambda trip: trip["predicted_departure_dt"])
        return trips

    def _build_trip(
        self,
        direction: dict[str, Any],
        departure_time: time,
        service_date: date,
        period_label: str,
        reference: datetime,
    ) -> dict[str, Any]:
        scheduled_departure_dt = datetime.combine(service_date, departure_time, tzinfo=APP_TIMEZONE)
        delay_minutes = self._simulate_delay(direction["id"], departure_time, service_date)
        predicted_departure_dt = scheduled_departure_dt + timedelta(minutes=delay_minutes)
        predicted_arrival_dt = predicted_departure_dt + timedelta(
            minutes=self.get_line()["trip_duration_minutes"]
        )

        seconds_until_departure = (predicted_departure_dt - reference).total_seconds()
        eta_minutes = max(0, math.ceil(seconds_until_departure / 60))

        return {
            "origin": direction["origin"],
            "destination": direction["destination"],
            "period_label": period_label,
            "scheduled_departure_dt": scheduled_departure_dt,
            "predicted_departure_dt": predicted_departure_dt,
            "predicted_arrival_dt": predicted_arrival_dt,
            "scheduled_departure_label": scheduled_departure_dt.strftime("%H:%M"),
            "predicted_departure_label": predicted_departure_dt.strftime("%H:%M"),
            "arrival_label": predicted_arrival_dt.strftime("%H:%M"),
            "delay_minutes": delay_minutes,
            "eta_minutes": eta_minutes,
            "status_label": self._status_label(delay_minutes),
            "day_label": self._day_label(service_date, reference.date()),
        }

    def _get_window(self, direction: dict[str, Any], period_id: str) -> dict[str, Any] | None:
        return next((window for window in direction["windows"] if window["period_id"] == period_id), None)

    @staticmethod
    def _generate_departure_times(start_label: str, end_label: str, interval: int) -> list[time]:
        start_time = time.fromisoformat(start_label)
        end_time = time.fromisoformat(end_label)
        cursor = datetime.combine(date.today(), start_time)
        end_dt = datetime.combine(date.today(), end_time)
        departures: list[time] = []

        while cursor <= end_dt:
            departures.append(cursor.time())
            cursor += timedelta(minutes=interval)

        return departures

    def _generate_departure_labels(self, start_label: str, end_label: str, interval: int) -> list[str]:
        return [
            departure.strftime("%H:%M")
            for departure in self._generate_departure_times(start_label, end_label, interval)
        ]

    def _next_service_dates(self, start_date: date, days_ahead: int) -> list[date]:
        dates: list[date] = []

        for day_offset in range(days_ahead + 1):
            candidate = start_date + timedelta(days=day_offset)
            if self._is_service_day(candidate):
                dates.append(candidate)

        return dates

    def _build_notice(
        self,
        reference: datetime,
        next_departures: list[dict[str, Any]],
        last_departure: dict[str, Any] | None,
    ) -> str:
        if not self._is_service_day(reference.date()):
            if next_departures:
                next_trip = next_departures[0]
                return (
                    "Hoje nao ha operacao. A proxima saida disponivel sera "
                    f"{next_trip['day_label'].lower()} as {next_trip['predicted_departure_label']}."
                )
            return "Hoje nao ha operacao programada."

        if last_departure is None:
            return "A primeira saida deste sentido ainda nao aconteceu hoje."

        return (
            "A ultima saida registrada foi as "
            f"{last_departure['predicted_departure_label']} com chegada estimada as "
            f"{last_departure['arrival_label']}."
        )

    def _get_point_address(self, point: dict[str, Any] | None, period_id: str) -> str:
        if point is None:
            return ""
        addresses = point["addresses"]
        return addresses.get(period_id) or addresses.get("default", "")

    @staticmethod
    def _simulate_delay(direction_id: str, departure_time: time, service_date: date) -> int:
        peak_bonus = 2 if departure_time.hour in {7, 18, 19, 22} else 0
        seed = len(direction_id) + departure_time.hour + departure_time.minute + service_date.weekday()
        return (seed % 3) + peak_bonus

    @staticmethod
    def _status_label(delay_minutes: int) -> str:
        if delay_minutes <= 1:
            return "No horario"
        if delay_minutes <= 3:
            return "Atraso leve"
        return "Atrasado"

    @staticmethod
    def _day_label(target_date: date, reference_date: date) -> str:
        if target_date == reference_date:
            return "Hoje"
        if target_date == reference_date + timedelta(days=1):
            return "Amanha"
        return target_date.strftime("%d/%m")

    @staticmethod
    def _is_service_day(service_date: date) -> bool:
        return service_date.weekday() < 5

    @staticmethod
    def _now() -> datetime:
        return datetime.now(APP_TIMEZONE)
