from dataclasses import dataclass
from typing import List, Dict


class PointsService:
    def __init__(self, points_repo, user_repo, achievement_service):
        self.points_repo = points_repo
        self.user_repo = user_repo
        self.achievement_service = achievement_service

        # допустимі дії для нарахування
        self.valid_actions = {"LOGIN", "PURCHASE", "DAILY_REWARD", "ACHIEVEMENT"}

    def _ensure_user_exists(self, userId: str):
        if not self.user_repo.exists(userId):
            raise ValueError("User does not exist")

    def awardPoints(self, userId: str, action: str, amount: int):
        self._ensure_user_exists(userId)

        if amount <= 0:
            raise ValueError("Amount must be positive")

        if action not in self.valid_actions:
            raise ValueError("Unknown action")

        self.points_repo.add(userId, action, amount)
        self.achievement_service.check_achievements(userId)

    def redeemPoints(self, userId: str, amount: int):
        self._ensure_user_exists(userId)

        if amount <= 0:
            raise ValueError("Amount must be positive")

        balance = self.points_repo.get_balance(userId)

        if balance < amount:
            raise ValueError("Insufficient balance")

        self.points_repo.subtract(userId, amount)

    def getBalance(self, userId: str) -> int:
        self._ensure_user_exists(userId)
        return self.points_repo.get_balance(userId)

    def getLevelByPoints(self, points: int) -> str:
        if points < 100:
            return "Bronze"
        elif points < 500:
            return "Silver"
        elif points < 1000:
            return "Gold"
        else:
            return "Platinum"

    def getPointsHistory(self, userId: str, limit: int) -> List[Dict]:
        self._ensure_user_exists(userId)

        history = self.points_repo.get_history(userId, limit)

        if limit <= 0:
            return []

        return history[:limit]