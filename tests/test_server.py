import asyncio

import pytest
from fastmcp import Client

from trip_splitter.server import mcp


@pytest.fixture(autouse=True)
def temporary_database(tmp_path, monkeypatch):
    monkeypatch.setenv("TRIP_SPLITTER_DB", str(tmp_path / "trips.db"))
    monkeypatch.delenv("DATABASE_URL", raising=False)


def run(scenario):
    async def connect():
        async with Client(mcp) as client:
            async def call(tool, **arguments):
                return (await client.call_tool(tool, arguments)).structured_content

            await scenario(call)

    asyncio.run(connect())


async def goa_trip(call):
    trip = await call("create_trip", name="Goa", members=["Asha", "Ben", "Chitra"])
    return trip["id"]


def test_trip_from_expenses_to_settlement():
    async def scenario(call):
        trip_id = await goa_trip(call)
        await call("add_expense", trip_id=trip_id, description="Hotel", amount="9000", paid_by="Asha")
        await call("add_expense", trip_id=trip_id, description="Dinner", amount="1500", paid_by="Ben",
                   split_between=["Asha", "Ben"])
        await call("add_expense", trip_id=trip_id, description="Scooters", amount="1200", paid_by="Chitra",
                   exact_amounts={"Asha": "500", "Ben": "300", "Chitra": "400"})

        result = await call("get_balances", trip_id=trip_id)
        assert result["balances"] == {"Asha": "4750.00", "Ben": "-2550.00", "Chitra": "-2200.00"}
        result = await call("settle_up", trip_id=trip_id)
        assert result["payments"] == [
            {"from": "Ben", "to": "Asha", "amount": "2550.00"},
            {"from": "Chitra", "to": "Asha", "amount": "2200.00"},
        ]

    run(scenario)


def test_duplicate_needs_permission():
    async def scenario(call):
        trip_id = await goa_trip(call)
        dinner = {"trip_id": trip_id, "description": "Dinner", "amount": "1500", "paid_by": "Ben"}
        await call("add_expense", **dinner)
        assert (await call("add_expense", **dinner))["saved"] is False
        assert (await call("list_expenses", trip_id=trip_id))["expense_count"] == 1
        await call("add_expense", **dinner, allow_duplicate=True)
        assert (await call("list_expenses", trip_id=trip_id))["expense_count"] == 2

    run(scenario)


def test_delete_needs_confirmation():
    async def scenario(call):
        trip_id = await goa_trip(call)
        expense = await call("add_expense", trip_id=trip_id, description="Taxi", amount="300", paid_by="Asha")
        target = {"trip_id": trip_id, "expense_id": expense["id"]}
        assert (await call("delete_expense", **target))["deleted"] is None
        assert (await call("list_expenses", trip_id=trip_id))["expense_count"] == 1
        assert (await call("delete_expense", **target, confirm=True))["deleted"]["id"] == expense["id"]
        assert (await call("list_expenses", trip_id=trip_id))["expense_count"] == 0

    run(scenario)
