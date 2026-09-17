"""Monthly budget per user (upsert by year + month)."""

from typing import Optional


def set_monthly_budget(db, user_id: int, year: int, month: int, amount: float) -> None:
    """Insert or replace budget for that month."""
    db.execute(
        """
        INSERT INTO monthly_budgets (user_id, year, month, amount, updated_at)
        VALUES (?, ?, ?, ?, datetime('now'))
        ON CONFLICT(user_id, year, month) DO UPDATE SET
            amount = excluded.amount,
            updated_at = datetime('now')
        """,
        (user_id, year, month, amount),
    )
    db.commit()


def get_monthly_budget(db, user_id: int, year: int, month: int) -> Optional[float]:
    """Return budget amount or None if not set."""
    row = db.execute(
        """
        SELECT amount FROM monthly_budgets
        WHERE user_id = ? AND year = ? AND month = ?
        """,
        (user_id, year, month),
    ).fetchone()

    if row is None:
        return None

    return float(row["amount"])