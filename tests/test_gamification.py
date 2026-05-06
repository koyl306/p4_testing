import pytest
from unittest.mock import Mock, MagicMock, call
from gamification import PointsService


class TestPointsServiceAwardPoints:
    """Test suite for PointsService.awardPoints method using AAA pattern."""

    @pytest.fixture
    def mocked_dependencies(self):
        """Fixture to provide mocked dependencies."""
        points_repo = Mock()
        user_repo = Mock()
        achievement_service = Mock()
        return points_repo, user_repo, achievement_service

    @pytest.fixture
    def service(self, mocked_dependencies):
        """Fixture to create PointsService with mocked dependencies."""
        points_repo, user_repo, achievement_service = mocked_dependencies
        return PointsService(points_repo, user_repo, achievement_service)

    def test_awardPoints_success_with_valid_inputs(self, service, mocked_dependencies):
        """Test successful points award with valid user, action, and amount."""
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user123"
        action = "LOGIN"
        amount = 10
        user_repo.exists.return_value = True

        # Act
        service.awardPoints(user_id, action, amount)

        # Assert
        user_repo.exists.assert_called_once_with(user_id)
        points_repo.add.assert_called_once_with(user_id, action, amount)
        achievement_service.check_achievements.assert_called_once_with(user_id)

    def test_awardPoints_user_does_not_exist(self, service, mocked_dependencies):
        """Test awardPoints raises ValueError when user does not exist."""
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "non_existent_user"
        user_repo.exists.return_value = False

        # Act & Assert
        with pytest.raises(ValueError, match="User does not exist"):
            service.awardPoints(user_id, "LOGIN", 10)

        # Verify that repositories were not called
        points_repo.add.assert_not_called()
        achievement_service.check_achievements.assert_not_called()

    def test_awardPoints_userId_does_not_exist_raises_valueerror(self, service, mocked_dependencies):
        """
        Test awardPoints raises ValueError when userId does not exist.
        Expects a ValueError with message "User does not exist".

        AAA Pattern:
        - Arrange: Set up user_repo mock to return False for exists check
        - Act: Call awardPoints with non-existent userId
        - Assert: Verify ValueError is raised and dependencies are not called
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        userId = "invalid_user_id"
        action = "LOGIN"
        amount = 15
        user_repo.exists.return_value = False

        # Act & Assert
        with pytest.raises(ValueError, match="User does not exist"):
            service.awardPoints(userId, action, amount)

        # Verify that points were not added and achievement check was not performed
        points_repo.add.assert_not_called()
        achievement_service.check_achievements.assert_not_called()

    def test_awardPoints_negative_amount(self, service, mocked_dependencies):
        """Test awardPoints raises ValueError when amount is negative."""
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user123"
        user_repo.exists.return_value = True

        # Act & Assert
        with pytest.raises(ValueError, match="Amount must be positive"):
            service.awardPoints(user_id, "LOGIN", -5)

        # Verify that repositories were not called after validation failure
        points_repo.add.assert_not_called()
        achievement_service.check_achievements.assert_not_called()

    def test_awardPoints_zero_amount(self, service, mocked_dependencies):
        """Test awardPoints raises ValueError when amount is zero."""
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user123"
        user_repo.exists.return_value = True

        # Act & Assert
        with pytest.raises(ValueError, match="Amount must be positive"):
            service.awardPoints(user_id, "LOGIN", 0)

        # Verify that repositories were not called
        points_repo.add.assert_not_called()
        achievement_service.check_achievements.assert_not_called()

    @pytest.mark.parametrize("amount", [-1, -10, -100, 0])
    def test_awardPoints_amount_not_positive_raises_valueerror(self, service, mocked_dependencies, amount):
        """
        Test awardPoints raises ValueError when amount <= 0.
        Tests multiple invalid amounts: negative values and zero.

        AAA Pattern:
        - Arrange: Set up valid user and action, but with invalid amount
        - Act: Call awardPoints with amount <= 0
        - Assert: Verify ValueError is raised and no repository methods are called
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user123"
        action = "LOGIN"
        user_repo.exists.return_value = True

        # Act & Assert
        with pytest.raises(ValueError, match="Amount must be positive"):
            service.awardPoints(user_id, action, amount)

        # Verify that no repository methods were called
        points_repo.add.assert_not_called()
        achievement_service.check_achievements.assert_not_called()

    def test_awardPoints_invalid_action(self, service, mocked_dependencies):
        """Test awardPoints raises ValueError when action is not valid."""
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user123"
        invalid_action = "INVALID_ACTION"
        user_repo.exists.return_value = True

        # Act & Assert
        with pytest.raises(ValueError, match="Unknown action"):
            service.awardPoints(user_id, invalid_action, 10)

        # Verify that repositories were not called
        points_repo.add.assert_not_called()
        achievement_service.check_achievements.assert_not_called()

    @pytest.mark.parametrize("invalid_action", ["UNKNOWN", "INVALID_ACTION", "DELETE", "HACK", ""])
    def test_awardPoints_unknown_action_raises_valueerror(self, service, mocked_dependencies, invalid_action):
        """
        Test awardPoints raises ValueError with unknown/invalid action.
        Verifies that ValueError is raised and no side effects occur on mocks.

        AAA Pattern:
        - Arrange: Set up valid user and amount, but with unknown action
        - Act: Call awardPoints with unknown action
        - Assert: Verify ValueError is raised and all mocks are unaffected (no calls made)
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user789"
        amount = 20
        user_repo.exists.return_value = True

        # Act & Assert
        with pytest.raises(ValueError, match="Unknown action"):
            service.awardPoints(user_id, invalid_action, amount)

        # Verify no side effects - no repository methods were called
        points_repo.add.assert_not_called()
        achievement_service.check_achievements.assert_not_called()
        # Verify user_repo.exists was called for validation but no further operations occurred
        user_repo.exists.assert_called_once_with(user_id)

    def test_awardPoints_user_exists_and_valid_action(self, service, mocked_dependencies):
        """
        Test awardPoints when user exists and action is valid.
        Verifies that points_repo.add and achievement_service.check_achievements are called.

        AAA Pattern:
        - Arrange: Set up mocks with valid user and action
        - Act: Call awardPoints with valid parameters
        - Assert: Verify points_repo.add and achievement_service.check_achievements were called correctly
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user_valid"
        action = "PURCHASE"
        amount = 25
        user_repo.exists.return_value = True

        # Act
        service.awardPoints(user_id, action, amount)

        # Assert
        points_repo.add.assert_called_once_with(user_id, action, amount)
        achievement_service.check_achievements.assert_called_once_with(user_id)

    @pytest.mark.parametrize("action", ["LOGIN", "PURCHASE", "DAILY_REWARD", "ACHIEVEMENT"])
    def test_awardPoints_all_valid_actions(self, service, mocked_dependencies, action):
        """Test awardPoints works with all valid actions."""
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user123"
        amount = 50
        user_repo.exists.return_value = True

        # Act
        service.awardPoints(user_id, action, amount)

        # Assert
        points_repo.add.assert_called_once_with(user_id, action, amount)
        achievement_service.check_achievements.assert_called_once_with(user_id)

    def test_awardPoints_large_amount(self, service, mocked_dependencies):
        """Test awardPoints works with large amounts."""
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user123"
        amount = 999999
        user_repo.exists.return_value = True

        # Act
        service.awardPoints(user_id, "PURCHASE", amount)

        # Assert
        points_repo.add.assert_called_once_with(user_id, "PURCHASE", amount)
        achievement_service.check_achievements.assert_called_once_with(user_id)

    def test_awardPoints_user_check_before_adding_points(self, service, mocked_dependencies):
        """Test that user existence is checked before adding points."""
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user123"
        call_order = []

        # Track call order using side_effects
        user_repo.exists.side_effect = lambda uid: (call_order.append("user_check"), True)[1]
        points_repo.add.side_effect = lambda uid, action, amount: call_order.append("add_points")

        # Act
        service.awardPoints(user_id, "LOGIN", 10)

        # Assert - user check should happen before points are added
        assert call_order == ["user_check", "add_points"]

    def test_awardPoints_achievement_check_called_after_points_added(self, service, mocked_dependencies):
        """Test that achievement check is called after points are added."""
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user123"
        user_repo.exists.return_value = True
        call_order = []

        points_repo.add.side_effect = lambda uid, action, amount: call_order.append("add_points")
        achievement_service.check_achievements.side_effect = lambda uid: call_order.append("check_achievements")

        # Act
        service.awardPoints(user_id, "LOGIN", 10)

        # Assert
        assert call_order == ["add_points", "check_achievements"]

    def test_awardPoints_specific_user_and_action(self, service, mocked_dependencies):
        """Test awardPoints preserves specific user and action details."""
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user456"
        action = "PURCHASE"
        amount = 75
        user_repo.exists.return_value = True

        # Act
        service.awardPoints(user_id, action, amount)

        # Assert - verify exact parameters
        points_repo.add.assert_called_once_with("user456", "PURCHASE", 75)
        achievement_service.check_achievements.assert_called_once_with("user456")

    def test_awardPoints_integration_all_dependencies_interaction(self, service, mocked_dependencies):
        """
        Integration-style test verifying interaction between all three dependencies.
        Tests the complete workflow: user validation -> points addition -> achievement check.

        AAA Pattern:
        - Arrange: Set up all mocks and expected interactions
        - Act: Call awardPoints with valid parameters
        - Assert: Verify all three dependencies are called in correct order with correct arguments
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "integration_user"
        action = "ACHIEVEMENT"
        amount = 100
        call_sequence = []

        # Set up side effects to track call order
        user_repo.exists.side_effect = lambda uid: (call_sequence.append(("user_repo.exists", uid)), True)[1]
        points_repo.add.side_effect = lambda uid, act, amt: call_sequence.append(("points_repo.add", uid, act, amt))
        achievement_service.check_achievements.side_effect = lambda uid: call_sequence.append(("achievement_service.check_achievements", uid))

        # Act
        service.awardPoints(user_id, action, amount)

        # Assert - verify all dependencies were called
        assert len(call_sequence) == 3

        # Verify call sequence: user validation -> points addition -> achievement check
        assert call_sequence[0] == ("user_repo.exists", user_id)
        assert call_sequence[1] == ("points_repo.add", user_id, action, amount)
        assert call_sequence[2] == ("achievement_service.check_achievements", user_id)

        # Verify each mock was called exactly once
        user_repo.exists.assert_called_once_with(user_id)
        points_repo.add.assert_called_once_with(user_id, action, amount)
        achievement_service.check_achievements.assert_called_once_with(user_id)


class TestPointsServiceRedeemPoints:
    """Test suite for PointsService.redeemPoints method using AAA pattern."""

    @pytest.fixture
    def mocked_dependencies(self):
        """Fixture to provide mocked dependencies."""
        points_repo = Mock()
        user_repo = Mock()
        achievement_service = Mock()
        return points_repo, user_repo, achievement_service

    @pytest.fixture
    def service(self, mocked_dependencies):
        """Fixture to create PointsService with mocked dependencies."""
        points_repo, user_repo, achievement_service = mocked_dependencies
        return PointsService(points_repo, user_repo, achievement_service)

    def test_redeemPoints_successful_deduction_with_sufficient_balance(self, service, mocked_dependencies):
        """
        Test redeemPoints successfully deducts points when user has sufficient balance.
        Verifies that points_repo.subtract is called with correct parameters.

        AAA Pattern:
        - Arrange: Set up user with valid balance greater than redemption amount
        - Act: Call redeemPoints with valid amount
        - Assert: Verify points_repo.subtract is called and balance check is performed
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user_rich"
        redeem_amount = 50
        available_balance = 200
        user_repo.exists.return_value = True
        points_repo.get_balance.return_value = available_balance

        # Act
        service.redeemPoints(user_id, redeem_amount)

        # Assert
        user_repo.exists.assert_called_once_with(user_id)
        points_repo.get_balance.assert_called_once_with(user_id)
        points_repo.subtract.assert_called_once_with(user_id, redeem_amount)

    def test_redeemPoints_balance_exactly_equals_redeem_amount(self, service, mocked_dependencies):
        """
        Test redeemPoints successfully deducts points when balance exactly equals the redeem amount.
        Edge case: user has exactly the amount they want to redeem.

        AAA Pattern:
        - Arrange: Set up user with balance exactly equal to redemption amount
        - Act: Call redeemPoints with amount equal to available balance
        - Assert: Verify points_repo.subtract is called successfully (balance check passes)
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user_exact"
        redeem_amount = 100
        available_balance = 100  # Balance exactly equals redeem amount
        user_repo.exists.return_value = True
        points_repo.get_balance.return_value = available_balance

        # Act
        service.redeemPoints(user_id, redeem_amount)

        # Assert
        user_repo.exists.assert_called_once_with(user_id)
        points_repo.get_balance.assert_called_once_with(user_id)
        points_repo.subtract.assert_called_once_with(user_id, redeem_amount)

    def test_redeemPoints_insufficient_balance_raises_valueerror(self, service, mocked_dependencies):
        """
        Test redeemPoints raises ValueError when balance is lower than requested amount.
        Error case: user tries to redeem more points than they have.

        AAA Pattern:
        - Arrange: Set up user with balance lower than redemption amount
        - Act: Call redeemPoints with amount greater than available balance
        - Assert: Verify ValueError is raised and points_repo.subtract is not called
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user_poor"
        redeem_amount = 150
        available_balance = 50  # Balance is less than redeem amount
        user_repo.exists.return_value = True
        points_repo.get_balance.return_value = available_balance

        # Act & Assert
        with pytest.raises(ValueError, match="Insufficient balance"):
            service.redeemPoints(user_id, redeem_amount)

        # Verify that points were not subtracted
        points_repo.subtract.assert_not_called()

    def test_redeemPoints_negative_amount_raises_valueerror(self, service, mocked_dependencies):
        """
        Test redeemPoints raises ValueError when amount is negative.
        Error case: user tries to redeem with negative amount.

        AAA Pattern:
        - Arrange: Set up valid user but with negative redeem amount
        - Act: Call redeemPoints with negative amount
        - Assert: Verify ValueError is raised and no repository methods are called
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user123"
        redeem_amount = -50
        user_repo.exists.return_value = True

        # Act & Assert
        with pytest.raises(ValueError, match="Amount must be positive"):
            service.redeemPoints(user_id, redeem_amount)

        # Verify that balance check and subtract were not called
        points_repo.get_balance.assert_not_called()
        points_repo.subtract.assert_not_called()

    def test_redeemPoints_subtract_called_with_correct_arguments(self, service, mocked_dependencies):
        """
        Test that points_repo.subtract is called with correct userId and amount arguments.
        Verifies the exact parameters passed to the subtract method.

        AAA Pattern:
        - Arrange: Set up user with sufficient balance and specific redeem amount
        - Act: Call redeemPoints with specific parameters
        - Assert: Verify points_repo.subtract was called with exact userId and amount
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user_subtract_test"
        redeem_amount = 75
        available_balance = 200
        user_repo.exists.return_value = True
        points_repo.get_balance.return_value = available_balance

        # Act
        service.redeemPoints(user_id, redeem_amount)

        # Assert - verify subtract is called with exact arguments (userId, amount)
        points_repo.subtract.assert_called_once_with(user_id, redeem_amount)
        # Verify the call was made exactly once with these specific arguments
        points_repo.subtract.assert_called_once_with("user_subtract_test", 75)

    def test_redeemPoints_balance_retrieved_before_subtraction(self, service, mocked_dependencies):
        """
        Integration test verifying that balance is retrieved before points are subtracted.
        Ensures correct order: get_balance -> validation -> subtract.

        AAA Pattern:
        - Arrange: Set up user with sufficient balance and track call sequence
        - Act: Call redeemPoints with valid parameters
        - Assert: Verify get_balance is called before subtract
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user_order_test"
        redeem_amount = 60
        available_balance = 150
        call_sequence = []

        user_repo.exists.return_value = True

        # Track the order of repository calls using side effects
        points_repo.get_balance.side_effect = lambda uid: (call_sequence.append(("get_balance", uid)), available_balance)[1]
        points_repo.subtract.side_effect = lambda uid, amt: call_sequence.append(("subtract", uid, amt))

        # Act
        service.redeemPoints(user_id, redeem_amount)

        # Assert - verify the correct order of operations
        assert len(call_sequence) == 2
        assert call_sequence[0] == ("get_balance", user_id)
        assert call_sequence[1] == ("subtract", user_id, redeem_amount)

        # Verify both methods were called exactly once
        points_repo.get_balance.assert_called_once_with(user_id)
        points_repo.subtract.assert_called_once_with(user_id, redeem_amount)


class TestPointsServiceGetBalance:
    """Test suite for PointsService.getBalance method using AAA pattern."""

    @pytest.fixture
    def mocked_dependencies(self):
        """Fixture to provide mocked dependencies."""
        points_repo = Mock()
        user_repo = Mock()
        achievement_service = Mock()
        return points_repo, user_repo, achievement_service

    @pytest.fixture
    def service(self, mocked_dependencies):
        """Fixture to create PointsService with mocked dependencies."""
        points_repo, user_repo, achievement_service = mocked_dependencies
        return PointsService(points_repo, user_repo, achievement_service)

    def test_getBalance_returns_value_from_points_repo(self, service, mocked_dependencies):
        """
        Test that getBalance returns the value from points_repo.get_balance.
        Verifies that the method correctly retrieves and returns the balance.

        AAA Pattern:
        - Arrange: Set up user and mock points_repo to return specific balance
        - Act: Call getBalance with userId
        - Assert: Verify the return value matches points_repo.get_balance result
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user_balance"
        expected_balance = 500
        user_repo.exists.return_value = True
        points_repo.get_balance.return_value = expected_balance

        # Act
        result = service.getBalance(user_id)

        # Assert
        assert result == expected_balance
        user_repo.exists.assert_called_once_with(user_id)
        points_repo.get_balance.assert_called_once_with(user_id)

    def test_getBalance_user_does_not_exist_raises_valueerror(self, service, mocked_dependencies):
        """
        Test that getBalance raises ValueError when user does not exist.
        Verifies that user validation happens before balance retrieval.

        AAA Pattern:
        - Arrange: Set up user_repo to return False for exists check
        - Act: Call getBalance with non-existent userId
        - Assert: Verify ValueError is raised and points_repo.get_balance is not called
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "non_existent_user"
        user_repo.exists.return_value = False

        # Act & Assert
        with pytest.raises(ValueError, match="User does not exist"):
            service.getBalance(user_id)

        # Verify that balance was not retrieved
        points_repo.get_balance.assert_not_called()

    def test_getBalance_calls_user_repo_exists(self, service, mocked_dependencies):
        """
        Test that getBalance calls user_repo.exists to validate user existence.
        Verifies that user validation is performed inside getBalance.

        AAA Pattern:
        - Arrange: Set up mocks with valid user
        - Act: Call getBalance with userId
        - Assert: Verify user_repo.exists was called with correct userId
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user_validate"
        expected_balance = 250
        user_repo.exists.return_value = True
        points_repo.get_balance.return_value = expected_balance

        # Act
        service.getBalance(user_id)

        # Assert - verify user_repo.exists was called exactly once with the userId
        user_repo.exists.assert_called_once_with(user_id)


class TestPointsServiceGetLevelByPoints:
    """Test suite for PointsService.getLevelByPoints method using AAA pattern."""

    @pytest.fixture
    def mocked_dependencies(self):
        """Fixture to provide mocked dependencies."""
        points_repo = Mock()
        user_repo = Mock()
        achievement_service = Mock()
        return points_repo, user_repo, achievement_service

    @pytest.fixture
    def service(self, mocked_dependencies):
        """Fixture to create PointsService with mocked dependencies."""
        points_repo, user_repo, achievement_service = mocked_dependencies
        return PointsService(points_repo, user_repo, achievement_service)

    def test_getLevelByPoints_bronze_when_points_less_than_100(self, service):
        """
        Test that getLevelByPoints returns "Bronze" when points < 100.
        Verifies the correct level classification for low point values.

        AAA Pattern:
        - Arrange: Set up test with points less than 100
        - Act: Call getLevelByPoints with low points value
        - Assert: Verify the return value is "Bronze"
        """
        # Arrange
        points = 50

        # Act
        result = service.getLevelByPoints(points)

        # Assert
        assert result == "Bronze"

    def test_getLevelByPoints_silver_when_points_between_100_and_499(self, service):
        """
        Test that getLevelByPoints returns "Silver" when 100 <= points < 500.
        Verifies the correct level classification for mid-range point values.

        AAA Pattern:
        - Arrange: Set up test with points between 100 and 499
        - Act: Call getLevelByPoints with mid-range points value
        - Assert: Verify the return value is "Silver"
        """
        # Arrange
        points = 250

        # Act
        result = service.getLevelByPoints(points)

        # Assert
        assert result == "Silver"

    def test_getLevelByPoints_gold_when_points_between_500_and_999(self, service):
        """
        Test that getLevelByPoints returns "Gold" when 500 <= points < 1000.
        Verifies the correct level classification for high point values.

        AAA Pattern:
        - Arrange: Set up test with points between 500 and 999
        - Act: Call getLevelByPoints with high points value
        - Assert: Verify the return value is "Gold"
        """
        # Arrange
        points = 750

        # Act
        result = service.getLevelByPoints(points)

        # Assert
        assert result == "Gold"

    def test_getLevelByPoints_platinum_when_points_greater_than_or_equal_1000(self, service):
        """
        Test that getLevelByPoints returns "Platinum" when points >= 1000.
        Verifies the correct level classification for highest point values.

        AAA Pattern:
        - Arrange: Set up test with points greater than or equal to 1000
        - Act: Call getLevelByPoints with highest points value
        - Assert: Verify the return value is "Platinum"
        """
        # Arrange
        points = 1500

        # Act
        result = service.getLevelByPoints(points)

        # Assert
        assert result == "Platinum"


class TestPointsServiceGetPointsHistory:
    """Test suite for PointsService.getPointsHistory method using AAA pattern."""

    @pytest.fixture
    def mocked_dependencies(self):
        """Fixture to provide mocked dependencies."""
        points_repo = Mock()
        user_repo = Mock()
        achievement_service = Mock()
        return points_repo, user_repo, achievement_service

    @pytest.fixture
    def service(self, mocked_dependencies):
        """Fixture to create PointsService with mocked dependencies."""
        points_repo, user_repo, achievement_service = mocked_dependencies
        return PointsService(points_repo, user_repo, achievement_service)

    def test_getPointsHistory_returns_sliced_list_according_to_limit(self, service, mocked_dependencies):
        """
        Test that getPointsHistory returns a list sliced according to the limit parameter.
        Verifies that the method correctly limits the returned history items.

        AAA Pattern:
        - Arrange: Set up user with full history and specific limit
        - Act: Call getPointsHistory with limit parameter
        - Assert: Verify the returned list is sliced to the limit size
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user_history"
        limit = 3
        full_history = [
            {"action": "LOGIN", "points": 10},
            {"action": "PURCHASE", "points": 50},
            {"action": "LOGIN", "points": 10},
            {"action": "DAILY_REWARD", "points": 5},
            {"action": "PURCHASE", "points": 75},
        ]
        user_repo.exists.return_value = True
        points_repo.get_history.return_value = full_history

        # Act
        result = service.getPointsHistory(user_id, limit)

        # Assert
        assert len(result) == limit
        assert result == full_history[:limit]
        user_repo.exists.assert_called_once_with(user_id)
        points_repo.get_history.assert_called_once_with(user_id, limit)

    def test_getPointsHistory_returns_empty_list_when_limit_is_zero(self, service, mocked_dependencies):
        """
        Test that getPointsHistory returns an empty list when limit is 0.
        Verifies the method correctly handles zero limit as an edge case.

        AAA Pattern:
        - Arrange: Set up user with history and limit of 0
        - Act: Call getPointsHistory with limit=0
        - Assert: Verify the returned list is empty
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user_empty_history"
        limit = 0
        full_history = [
            {"action": "LOGIN", "points": 10},
            {"action": "PURCHASE", "points": 50},
            {"action": "LOGIN", "points": 10},
        ]
        user_repo.exists.return_value = True
        points_repo.get_history.return_value = full_history

        # Act
        result = service.getPointsHistory(user_id, limit)

        # Assert
        assert result == []
        assert len(result) == 0
        user_repo.exists.assert_called_once_with(user_id)

    def test_getPointsHistory_calls_points_repo_get_history_with_correct_arguments(self, service, mocked_dependencies):
        """
        Test that getPointsHistory calls points_repo.get_history with correct userId and limit.
        Verifies the exact parameters passed to the repository method.

        AAA Pattern:
        - Arrange: Set up user and limit parameters
        - Act: Call getPointsHistory with specific parameters
        - Assert: Verify points_repo.get_history was called with exact userId and limit
        """
        # Arrange
        points_repo, user_repo, achievement_service = mocked_dependencies
        user_id = "user_repo_test"
        limit = 5
        mock_history = [
            {"action": "LOGIN", "points": 10},
            {"action": "PURCHASE", "points": 50},
            {"action": "LOGIN", "points": 10},
            {"action": "DAILY_REWARD", "points": 5},
            {"action": "PURCHASE", "points": 75},
        ]
        user_repo.exists.return_value = True
        points_repo.get_history.return_value = mock_history

        # Act
        service.getPointsHistory(user_id, limit)

        # Assert - verify get_history was called with exact parameters
        points_repo.get_history.assert_called_once_with(user_id, limit)
