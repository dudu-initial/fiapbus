from __future__ import annotations

from flask import Blueprint, abort, render_template, request

from .service import BusService


web = Blueprint("web", __name__)
service = BusService()


@web.get("/")
def home():
    direction_id = request.args.get("direction_id") or service.get_default_direction_id()
    status = service.get_direction_status(direction_id)
    if status is None:
        abort(404, description="Sentido nao encontrado.")

    return render_template(
        "index.html",
        line=service.get_line(),
        directions=service.list_directions(),
        selected_direction_id=direction_id,
        status=status,
        schedule_panels=service.get_schedule_panels(),
        dashboard_cards=service.get_dashboard_cards(),
    )


@web.get("/horarios")
def schedules():
    return render_template(
        "routes.html",
        line=service.get_line(),
        direction_briefs=service.get_direction_briefs(),
        schedule_panels=service.get_schedule_panels(),
    )


@web.get("/painel")
def panel():
    return render_template(
        "panel.html",
        line=service.get_line(),
        metrics=service.get_metrics(),
        cards=service.get_dashboard_cards(),
        direction_briefs=service.get_direction_briefs(),
    )
