"""Публичные модели аэропорта из модулей флота, рейсов, продаж и кадров"""

from .fleet import Aircraft, AircraftModel, AircraftRepair, Airport, Company
from .flights import (
    Flight,
    FlightCrew,
    FlightSeat,
    FlightStop,
    Route,
    RouteAircraftModel,
)
from .sales import (
    BookingOrder,
    Passenger,
    PassengerPassport,
    Service,
    Ticket,
    TicketOffice,
    TicketService,
)
from .staff import (
    Crew,
    CrewMember,
    Employee,
    EmployeePassport,
    EmployeePosition,
    Employment,
    JobPosition,
)

__all__ = [
    "Company",
    "Airport",
    "AircraftModel",
    "Aircraft",
    "AircraftRepair",
    "Employee",
    "EmployeePassport",
    "Employment",
    "JobPosition",
    "EmployeePosition",
    "Crew",
    "CrewMember",
    "Route",
    "RouteAircraftModel",
    "Flight",
    "FlightStop",
    "FlightSeat",
    "FlightCrew",
    "Passenger",
    "PassengerPassport",
    "TicketOffice",
    "BookingOrder",
    "Ticket",
    "Service",
    "TicketService",
]
