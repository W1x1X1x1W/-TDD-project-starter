import pytest
from unittest.mock import Mock
from ..order_tracker import OrderTracker

# --- Fixtures for Unit Tests ---

@pytest.fixture
def mock_storage():
    """
    Provides a mock storage object for tests.
    This mock will be configured to simulate various storage behaviors.
    """
    mock = Mock()
    # By default, mock get_order to return None (no order found)
    mock.get_order.return_value = None
    # By default, mock get_all_orders to return an empty dict
    mock.get_all_orders.return_value = {}
    return mock

@pytest.fixture
def order_tracker(mock_storage):
    """
    Provides an OrderTracker instance initialized with the mock_storage.
    """
    return OrderTracker(mock_storage)

#
# --- TODO: add test functions below this line ---
#
def test_add_order_successfully(order_tracker, mock_storage):
        """Tests adding a new order with default 'pending' status."""
        order_tracker.add_order("ORD001", "Laptop", 1, "CUST001")
        
        # We expect save_order to be called once
        mock_storage.save_order.assert_called_once()

def test_add_order_raises_error_if_exists(order_tracker, mock_storage):
        """Tests that adding an order with a duplicate ID raises a ValueError."""
        # Simulate that the storage finds an existing order
        mock_storage.get_order.return_value = {"order_id": "ORD_EXISTING"}

        with pytest.raises(ValueError, match="Order with ID 'ORD_EXISTING' already exists."):
            order_tracker.add_order("ORD_EXISTING", "New Item", 1, "CUST001")

def test_add_order_rejects_invalid_quantity(order_tracker, mock_storage):
    with pytest.raises(ValueError, match="Quantity must be a positive integer."):
        order_tracker.add_order("ORD003", "Tablet", -5, "CUST003")

    mock_storage.save_order.assert_not_called()

def test_add_order_rejects_missing_required_fields(order_tracker):
    """Tests that adding an empty string raise an error."""
    with pytest.raises(ValueError, match="Order ID is required."):
        order_tracker.add_order("", "Laptop", 1, "CUST001")

    with pytest.raises(ValueError, match="Item name is required."):
        order_tracker.add_order("ORD004", "", 1, "CUST001")

    with pytest.raises(ValueError, match="Customer ID is required."):
        order_tracker.add_order("ORD005", "Laptop", 1, "")

def test_add_order_rejects_invalid_initial_status(order_tracker, mock_storage):
    with pytest.raises(ValueError, match="Status 'lost' is invalid."):
        order_tracker.add_order("ORD006", "Laptop", 1, "CUST001", status="lost")

    mock_storage.save_order.assert_not_called()

def test_get_order_by_id_returns_existing_order(order_tracker, mock_storage):
    existing_order = {"order_id": "ORD007", "status": "pending"}
    mock_storage.get_order.return_value = existing_order

    assert order_tracker.get_order_by_id("ORD007") == existing_order

def test_get_order_by_id_returns_empty_id(order_tracker):
    with pytest.raises(ValueError, match="Order ID is required."):
        order_tracker.get_order_by_id("")

def test_get_order_by_id_returns_none_if_not_found(order_tracker, mock_storage):
    mock_storage.get_order.return_value = None
    assert order_tracker.get_order_by_id("NONEXISTENT") is None


def test_update_order_status_successfully(order_tracker, mock_storage):
    original_order = {
        "order_id": "ORD008",
        "item_name": "Keyboard",
        "quantity": 1,
        "customer_id": "CUST008",
        "status": "pending",
    }

    mock_storage.get_order.return_value = original_order

    updated_order = order_tracker.update_order_status("ORD008", "shipped")

    mock_storage.get_order.assert_called_once_with("ORD008")
    
    assert updated_order["status"] == "shipped"
    assert updated_order["status"] in order_tracker.VALID_STATUSES 

    mock_storage.save_order.assert_called_once_with("ORD008", updated_order)

def test_update_order_status_rejects_nonexistent_order(order_tracker, mock_storage):
    
    mock_storage.get_order.return_value = None
    
    with pytest.raises(ValueError, match="Order with ID 'NONEXISTENT' not found."):
        order_tracker.update_order_status("NONEXISTENT", "shipped")

def test_update_order_status_rejects_invalid_status(order_tracker, mock_storage):

    mock_storage.get_order.return_value = {"order_id": "ORD009", "status": "pending"}
    
    with pytest.raises(ValueError, match="Status 'unknown_status' is invalid."):
        order_tracker.update_order_status("ORD009", "unknown_status")



def test_list_all_orders_returns_all_orders(order_tracker, mock_storage):
    mock_storage.get_all_orders.return_value = {
        "ORD010": {"order_id": "ORD010", "status": "pending"},
        "ORD011": {"order_id": "ORD011", "status": "shipped"},
    }

    orders = order_tracker.list_all_orders()

    assert {"order_id": "ORD010", "status": "pending"} in orders
    assert {"order_id": "ORD011", "status": "shipped"} in orders
    assert len(orders) == 2

def test_list_orders_by_status_returns_matching_orders(order_tracker, mock_storage):
    mock_storage.get_all_orders.return_value = {
        "ORD012": {"order_id": "ORD012", "status": "pending"},
        "ORD013": {"order_id": "ORD013", "status": "shipped"},
        "ORD014": {"order_id": "ORD014", "status": "pending"},
    }

    orders = order_tracker.list_orders_by_status("pending")

    assert orders == [
        {"order_id": "ORD012", "status": "pending"},
        {"order_id": "ORD014", "status": "pending"},
    ]

def test_list_orders_by_status_returns_empty_list_when_none_match(order_tracker, mock_storage):
    mock_storage.get_all_orders.return_value = {
        "ORD015": {"order_id": "ORD015", "status": "delivered"},
    }

    assert order_tracker.list_orders_by_status("cancelled") == []
    
