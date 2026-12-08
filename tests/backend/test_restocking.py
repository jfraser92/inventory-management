"""
Tests for restocking API endpoints (recommendations and submitted orders).
"""
import pytest


class TestRestockingRecommendations:
    """Test suite for the restock recommendations endpoint."""

    def test_zero_budget_has_no_items_but_reports_max_needed(self, client):
        """Test that a zero budget recommends nothing but still reports the full cost needed."""
        response = client.get("/api/restocking/recommendations?budget=0")
        assert response.status_code == 200

        data = response.json()
        assert data["items"] == []
        assert data["total_cost"] == 0
        assert data["remaining_budget"] == 0
        assert data["max_budget_needed"] > 0

    def test_recommendations_structure(self, client):
        """Test that recommended items have the expected fields and types."""
        response = client.get("/api/restocking/recommendations?budget=5000")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data["items"], list)
        assert len(data["items"]) > 0

        item = data["items"][0]
        for field in [
            "item_sku", "item_name", "category", "warehouse", "current_demand",
            "forecasted_demand", "trend", "unit_cost", "recommended_quantity",
            "line_total", "is_partial"
        ]:
            assert field in item

        assert isinstance(item["recommended_quantity"], int)
        assert item["recommended_quantity"] > 0
        assert isinstance(item["unit_cost"], (int, float))
        assert isinstance(item["is_partial"], bool)

    def test_excludes_decreasing_trend_items(self, client):
        """Test that items with flat/decreasing demand are never recommended."""
        response = client.get("/api/restocking/recommendations?budget=1000000")
        data = response.json()

        skus = [item["item_sku"] for item in data["items"]]
        # MTR-304 has a decreasing trend (forecasted_demand < current_demand)
        assert "MTR-304" not in skus

    def test_items_sorted_by_urgency_descending(self, client):
        """Test that recommended items are ranked by forecast growth, most urgent first."""
        response = client.get("/api/restocking/recommendations?budget=1000000")
        data = response.json()

        deltas = [item["forecasted_demand"] - item["current_demand"] for item in data["items"]]
        assert deltas == sorted(deltas, reverse=True)

    def test_budget_is_never_exceeded(self, client):
        """Test that the total cost of recommended items never exceeds the budget."""
        for budget in [50, 500, 3000, 50000]:
            response = client.get(f"/api/restocking/recommendations?budget={budget}")
            data = response.json()
            assert data["total_cost"] <= budget
            assert data["remaining_budget"] == pytest.approx(budget - data["total_cost"], abs=0.01)

    def test_larger_budget_recommends_at_least_as_much(self, client):
        """Test that increasing the budget never recommends a lower total cost."""
        small = client.get("/api/restocking/recommendations?budget=500").json()
        large = client.get("/api/restocking/recommendations?budget=8000").json()
        assert large["total_cost"] >= small["total_cost"]

    def test_negative_budget_is_rejected(self, client):
        """Test that a negative budget fails validation instead of producing a negative allocation."""
        response = client.get("/api/restocking/recommendations?budget=-100")
        assert response.status_code == 422

    def test_small_budget_marks_partial_fulfillment(self, client):
        """Test that a budget too small to fully cover the top item's forecasted growth is flagged partial."""
        response = client.get("/api/restocking/recommendations?budget=200")
        data = response.json()

        assert len(data["items"]) > 0
        top_item = data["items"][0]
        assert top_item["is_partial"] is True
        assert top_item["recommended_quantity"] < (top_item["forecasted_demand"] - top_item["current_demand"])

    def test_filter_by_category(self, client):
        """Test that category filtering narrows recommendations correctly."""
        response = client.get("/api/restocking/recommendations?budget=1000000&category=Actuators")
        data = response.json()

        assert len(data["items"]) > 0
        for item in data["items"]:
            assert item["category"].lower() == "actuators"

    def test_filter_by_warehouse(self, client):
        """Test that warehouse filtering narrows recommendations correctly."""
        response = client.get("/api/restocking/recommendations?budget=1000000&warehouse=Tokyo")
        data = response.json()

        assert len(data["items"]) > 0
        for item in data["items"]:
            assert item["warehouse"] == "Tokyo"

    def test_filter_with_no_matches_returns_empty(self, client):
        """Test that a filter combination with no matching items returns an empty list, not an error."""
        response = client.get("/api/restocking/recommendations?budget=1000000&warehouse=London&category=Power Supplies")
        assert response.status_code == 200
        assert response.json()["items"] == []

    def test_missing_budget_param_is_required(self, client):
        """Test that omitting the required budget query param returns a validation error."""
        response = client.get("/api/restocking/recommendations")
        assert response.status_code == 422


class TestRestockingOrders:
    """Test suite for submitting and listing restocking orders."""

    def test_create_order_with_sufficient_budget(self, client):
        """Test that placing an order with a workable budget returns a populated order."""
        response = client.post("/api/restocking/orders", json={"budget": 3000})
        assert response.status_code == 200

        order = response.json()
        assert order["status"] == "Submitted"
        assert len(order["items"]) > 0
        assert order["total_value"] > 0
        assert order["total_value"] <= 3000
        assert order["lead_time_days"] > 0
        assert "order_number" in order
        assert "submitted_date" in order
        assert "expected_delivery" in order
        assert order["expected_delivery"] > order["submitted_date"]

    def test_create_order_rejects_zero_budget(self, client):
        """Test that a budget too small to afford anything is rejected with a 400."""
        response = client.post("/api/restocking/orders", json={"budget": 0})
        assert response.status_code == 400

        data = response.json()
        assert "detail" in data

    def test_create_order_rejects_negative_budget(self, client):
        """Test that a negative budget fails request validation before reaching order logic."""
        response = client.post("/api/restocking/orders", json={"budget": -500})
        assert response.status_code == 422

    def test_lead_time_matches_category_lookup(self, client):
        """Test that lead time reflects the slowest category among the ordered items."""
        response = client.post(
            "/api/restocking/orders",
            json={"budget": 1000000, "category": "Sensors"}
        )
        assert response.status_code == 200

        order = response.json()
        # Sensors category has a 7-day lead time per the fixed lookup table
        assert order["lead_time_days"] == 7
        for item in order["items"]:
            assert item["category"].lower() == "sensors"

    def test_created_order_appears_in_order_list(self, client):
        """Test that a submitted order shows up in GET /api/restocking/orders."""
        created = client.post("/api/restocking/orders", json={"budget": 2000}).json()

        response = client.get("/api/restocking/orders")
        assert response.status_code == 200

        all_orders = response.json()
        order_ids = [o["id"] for o in all_orders]
        assert created["id"] in order_ids

    def test_order_total_matches_sum_of_line_totals(self, client):
        """Test that the order's total_value equals the sum of its line totals."""
        order = client.post("/api/restocking/orders", json={"budget": 4000}).json()

        calculated_total = sum(item["line_total"] for item in order["items"])
        assert order["total_value"] == pytest.approx(calculated_total, abs=0.01)
