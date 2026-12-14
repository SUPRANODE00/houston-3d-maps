"""Experimental Sims 4 Blacklight Poster gameplay mod.

Requires tuning IDs configured in config.py and verification against the
installed game patch. The game APIs are private and are not available to the
repository's normal test environment.
"""

import functools
import logging
import os

import alarms
import build_buy
import clock
import event_testing.resolver
from event_testing.test_events import TestEvent
from objects.game_object import GameObject
import services
import sims4.color
import sims4.commands
import sims4.log
import sims4.resources
from zone import Zone

import config


ea_logger = sims4.log.Logger("BlacklightPoster", default_owner="SUPRANODE00")
_blacklight_alarm = None


def _setup_file_logger():
    logger = logging.getLogger("BlacklightPosterFile")
    logger.setLevel(logging.DEBUG)
    if logger.handlers:
        return logger

    log_dir = os.path.join(
        os.path.expanduser("~"),
        "Documents",
        "Electronic Arts",
        "The Sims 4",
    )
    try:
        os.makedirs(log_dir, exist_ok=True)
        handler = logging.FileHandler(
            os.path.join(log_dir, "BlacklightPoster.log"),
            mode="a",
            encoding="utf-8",
        )
    except OSError as exc:
        ea_logger.error("Could not open BlacklightPoster.log: {}".format(exc))
        return logger

    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )
    logger.addHandler(handler)
    return logger


mod_log = _setup_file_logger()
mod_log.info("BlacklightPoster module initialized.")


def inject_to(target_object, target_function_name):
    """Wrap a game method once while retaining its original behavior."""

    def decorator(new_function):
        original = getattr(target_object, target_function_name)
        if getattr(original, "_blacklight_poster_wrapper", False):
            return new_function

        @functools.wraps(original)
        def wrapped(*args, **kwargs):
            return new_function(original, *args, **kwargs)

        wrapped._blacklight_poster_wrapper = True
        setattr(target_object, target_function_name, wrapped)
        return new_function

    return decorator


@inject_to(GameObject, "on_add")
def _add_poster_interaction(original, self, *args, **kwargs):
    result = original(self, *args, **kwargs)
    if not config.POSTER_DEF_ID or not config.CUSTOM_INTERACTION_ID:
        return result

    try:
        if self.definition.id != config.POSTER_DEF_ID:
            return result
        affordance_manager = services.get_instance_manager(
            sims4.resources.Types.INTERACTION
        )
        interaction = affordance_manager.get(config.CUSTOM_INTERACTION_ID)
        if interaction and interaction not in self._super_affordances:
            self._super_affordances = self._super_affordances + (interaction,)
            mod_log.info(
                "Injected interaction onto poster object {}.".format(self.id)
            )
    except Exception:
        mod_log.exception("Failed injecting custom interaction onto poster.")
    return result


def _rgb_color(rgb):
    return sims4.color.from_rgba(rgb[0], rgb[1], rgb[2])


def _update_posters_by_time(_alarm_handle=None):
    time_service = services.time_service()
    if not time_service:
        mod_log.warning("Time service unavailable; skipping lighting update.")
        return

    try:
        hour = time_service.sim_now.hour()
        is_night = hour >= config.NIGHT_START_HOUR or hour < config.DAY_START_HOUR
        target_state_id = (
            config.STATE_LIGHT_ON_ID if is_night else config.STATE_LIGHT_OFF_ID
        )
        target_color = _rgb_color(
            config.UV_NIGHT_RGB if is_night else config.DAYLIGHT_RGB
        )
        target_intensity = (
            config.NIGHT_INTENSITY if is_night else config.DAY_INTENSITY
        )
        state_manager = services.get_instance_manager(
            sims4.resources.Types.OBJECT_STATE
        )
        target_state = (
            state_manager.get(target_state_id) if target_state_id else None
        )
        zone_id = services.current_zone_id()
        objects = tuple(services.object_manager().values())
        poster_rooms = set()
        updated_posters = 0

        for obj in objects:
            if not config.POSTER_DEF_ID or obj.definition.id != config.POSTER_DEF_ID:
                continue
            if target_state and obj.state_component:
                obj.set_state(target_state.state, target_state)
                updated_posters += 1
            room_id = build_buy.get_room_id(zone_id, obj.position, obj.level)
            poster_rooms.add((obj.level, room_id))

        updated_lights = 0
        for obj in objects:
            lighting = getattr(obj, "lighting_component", None)
            if lighting is None:
                continue
            obj_room = build_buy.get_room_id(zone_id, obj.position, obj.level)
            if (obj.level, obj_room) in poster_rooms:
                lighting.set_light_color(target_color)
                lighting.set_user_intensity_override(target_intensity)
                updated_lights += 1

        mod_log.info(
            "Hour {}: updated {} poster(s) to state {} and {} room light(s).".format(
                hour, updated_posters, target_state_id, updated_lights
            )
        )
    except Exception:
        mod_log.exception("Failed updating poster and room lighting state.")


def start_blacklight_schedule():
    global _blacklight_alarm
    if _blacklight_alarm is not None:
        alarms.cancel_alarm(_blacklight_alarm)
    span = clock.interval_in_sim_minutes(config.UPDATE_INTERVAL_SIM_MINUTES)
    _blacklight_alarm = alarms.add_alarm(
        services.current_zone(),
        span,
        _update_posters_by_time,
        repeating=True,
    )


@inject_to(Zone, "on_loading_screen_animation_finished")
def _on_zone_loaded(original, self, *args, **kwargs):
    result = original(self, *args, **kwargs)
    _update_posters_by_time()
    start_blacklight_schedule()
    return result


class BlacklightRoomMonitor:
    def handle_event(self, event_type, resolver):
        if not config.POSTER_DEF_ID or not config.CUSTOM_BUFF_ID:
            return
        try:
            sim_info = resolver.get_participant(
                event_testing.resolver.ParticipantType.Actor
            )
            if not sim_info or not sim_info.is_sim:
                return
            sim = sim_info.get_sim_instance()
            if not sim:
                return

            zone_id = services.current_zone_id()
            room_id = build_buy.get_room_id(zone_id, sim.position, sim.level)
            buff_type = services.get_instance_manager(
                sims4.resources.Types.BUFF
            ).get(config.CUSTOM_BUFF_ID)
            if not buff_type:
                mod_log.warning(
                    "Buff tuning {} was not found.".format(config.CUSTOM_BUFF_ID)
                )
                return

            has_poster = any(
                obj.definition.id == config.POSTER_DEF_ID
                and obj.level == sim.level
                and build_buy.get_room_id(zone_id, obj.position, obj.level)
                == room_id
                for obj in services.object_manager().values()
            )
            if has_poster:
                sim_info.add_buff_from_op(buff_type)
                mod_log.info(
                    "Applied blacklight buff to {} in room {}.".format(
                        sim_info.first_name, room_id
                    )
                )
            else:
                sim_info.remove_buff_by_type(buff_type)
        except Exception:
            mod_log.exception("Error in BlacklightRoomMonitor.handle_event.")


_monitor = BlacklightRoomMonitor()
services.get_event_manager().register_single_event(_monitor, TestEvent.RoomChanged)


@sims4.commands.Command(
    "blacklight_status", command_type=sims4.commands.CommandType.Live
)
def blacklight_status(_connection=None):
    output = sims4.commands.CheatOutput(_connection)
    output("Blacklight Poster mod loaded (experimental).")
    output(
        "Poster ID: {} | Interaction ID: {} | Buff ID: {}".format(
            config.POSTER_DEF_ID,
            config.CUSTOM_INTERACTION_ID,
            config.CUSTOM_BUFF_ID,
        )
    )


@sims4.commands.Command(
    "inspect_house", command_type=sims4.commands.CommandType.Live
)
def inspect_house(_connection=None):
    output = sims4.commands.CheatOutput(_connection)
    sim_info = services.active_sim_info()
    household = services.active_household()
    zone = services.current_zone()

    if sim_info and household:
        output("Active Sim: {} {}".format(sim_info.first_name, sim_info.last_name))
        output(
            "Household: {} | Funds: {}".format(
                household.name, household.funds.money
            )
        )
        output("Net Worth: {}".format(household.household_net_worth(billable=False)))
    if zone and zone.lot:
        output(
            "Zone ID: {} | Furnished Value: {}".format(
                zone.id, zone.lot.furnished_lot_value
            )
        )


@sims4.commands.Command("scan_room", command_type=sims4.commands.CommandType.Live)
def scan_room(_connection=None):
    output = sims4.commands.CheatOutput(_connection)
    sim = services.get_active_sim()
    zone_id = services.current_zone_id()
    if not sim:
        output("No active Sim found.")
        return

    room_id = build_buy.get_room_id(zone_id, sim.position, sim.level)
    output("Scanning Room ID: {} (Level {})".format(room_id, sim.level))
    count = 0
    for obj in services.object_manager().values():
        if obj.level != sim.level:
            continue
        obj_room = build_buy.get_room_id(zone_id, obj.position, obj.level)
        if obj_room != room_id:
            continue
        pos = obj.position
        output(
            "- {} (Def {}): X={:.2f}, Y={:.2f}, Z={:.2f}".format(
                obj.__class__.__name__,
                obj.definition.id,
                pos.x,
                pos.y,
                pos.z,
            )
        )
        count += 1
    output("Total objects in room: {}".format(count))
