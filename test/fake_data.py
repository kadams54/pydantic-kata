from typing import Any


def valid_request() -> dict[str, Any]:
    return {
        "id": "42d1d28f-26bc-4431-811e-2bfd12d16b43",
        "employee_number": "123456",
        "name": "Mickey Mouse",
        "type": "full-time",
        "years_worked": 5,
        "start_date": "2022-03-01T19:50:06Z",
        "phones": [
            valid_work_phone(),
            valid_home_phone(),
        ],
    }


def valid_work_phone() -> dict[str, Any]:
    return {
        "type": "work",
        "number": "123-456-7890",
        "extension": "123",
    }


def valid_home_phone() -> dict[str, Any]:
    return {
        "type": "home",
        "number": "098-765-4321",
    }
