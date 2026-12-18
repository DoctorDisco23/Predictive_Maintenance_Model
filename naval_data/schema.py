"""Canonical schema for the UCI 316 payload, in file order."""

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Variable:
    index: int
    identifier: str
    description: str
    published_unit: str | None
    unit_status: Literal["published", "unspecified", "ambiguous", "dimensionless"]
    legacy_aliases: tuple[str, ...]
    role: Literal["predictor", "target"] = "predictor"
    operating_context: bool = False
    coefficient_levels: range | None = None  # Inclusive limits represented in thousandths


SCHEMA = (
    Variable(1, "lp", "Propulsion lever setting", None, "unspecified",
             ("Lever_Position", "Lever_Pos"), operating_context=True),
    Variable(2, "v", "Steady-state ship speed", "knots", "published",
             ("Ship_Speed", "Speed"), operating_context=True),
    Variable(3, "GTT", "Gas turbine output shaft torque", "kN m", "ambiguous",
             ("GT_Torque", "Torque")),
    Variable(4, "GTn", "Gas turbine output shaft rotational speed", "rpm", "published",
             ("GT_RPM",)),
    Variable(5, "GGn", "Gas generator shaft rotational speed", "rpm", "published",
             ("GG_RPM",)),
    Variable(6, "Ts", "Starboard propeller torque channel", "kN", "ambiguous",
             ("Starboard_Torque", "STBD_Torque")),
    Variable(7, "Tp", "Port propeller torque channel", "kN", "ambiguous",
             ("Port_Torque",)),
    Variable(8, "T48", "High-pressure turbine exit gas temperature", "°C", "ambiguous",
             ("GT_Turbine_Exit_Temp", "GT_Turbine_Temp")),
    Variable(9, "T1", "Gas turbine compressor inlet air temperature", "°C", "ambiguous",
             ("Comp_Inlet_Temp", "C_In_Temp")),
    Variable(10, "T2", "Gas turbine compressor outlet air temperature", "°C", "ambiguous",
             ("Comp_Outlet_Temp", "C_Out_Temp")),
    Variable(11, "P48", "High-pressure turbine exit gas pressure", "bar", "published",
             ("Turbine_Exit_Pressure", "T_Exit_Press")),
    Variable(12, "P1", "Gas turbine compressor inlet air pressure", "bar", "published",
             ("Comp_Inlet_Pressure", "C_In_Press")),
    Variable(13, "P2", "Gas turbine compressor outlet air pressure", "bar", "published",
             ("Comp_Outlet_Pressure", "C_Out_Press")),
    Variable(14, "Pexh", "Gas turbine exhaust gas pressure", "bar", "published",
             ("Exhaust_Pressure", "Exh_Press")),
    Variable(15, "TIC", "Turbine injection control signal", "%", "published",
             ("Turbine_Control", "Control_Val")),
    Variable(16, "mf", "Fuel mass flow rate", "kg/s", "published",
             ("Fuel_Flow",)),
    Variable(17, "kMc", "Compressor airflow capacity multiplier", None, "dimensionless",
             ("Compressor_Health",), role="target", coefficient_levels=range(950, 1001)),
    Variable(18, "kMt", "Turbine gas-flow capacity multiplier", None, "dimensionless",
             ("Turbine_Health",), role="target", coefficient_levels=range(975, 1001)),
)

PREDICTORS = tuple(variable for variable in SCHEMA if variable.role == "predictor")
TARGETS = tuple(variable for variable in SCHEMA if variable.role == "target")
OPERATING_CONTEXT = tuple(variable for variable in SCHEMA if variable.operating_context)

OFFICIAL_SHA256 = "de0ea69da1efaab8b9655ffed828547d10dd68c1fb8c6e0163e6a988def393a6"
OFFICIAL_OPERATING_POINTS = (
    (1.138, 3), (2.088, 6), (3.144, 9), (4.161, 12), (5.140, 15),
    (6.175, 18), (7.148, 21), (8.206, 24), (9.300, 27),
)
