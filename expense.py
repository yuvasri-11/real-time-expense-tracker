"""Expense CRUD scoped to a user."""

from datetime import date
from typing import Optional


def create_expense(db, user_id: int, amount: float, category: str, description: str, expense_date: str):
    """Insert expense; returns new id. expense_date should be YYYY-MM-DD."""
    cur = db.execute(
        """
        INSERT INTO expenses (user_id, amount, category, description, expense_date)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, amount, category.strip() or "general", (description or "").strip(), expense_date),
    )
    db.commit()
    return cur.lastrowid


def list_expenses(db, user_id: int, year: Optional[int] = None, month: Optional[int] = None):
    """List expenses for user, optional calendar month filter."""
    if year is not None and month is not None:
        start = date(year, month, 1).isoformat()
        if month == 12:
            end_exclusive = date(year + 1, 1, 1).isoformat()
        else:
            end_exclusive = date(year, month + 1, 1).isoformat()

        rows = db.execute(
            """
            SELECT id, user_id, amount, category, description, expense_date, created_at
            FROM expenses
            WHERE user_id = ? AND expense_date >= ? AND expense_date < ?
            ORDER BY expense_date DESC, id DESC
            """,
            (user_id, start, end_exclusive),
        ).fetchall()
    else:
        rows = db.execute(
            """
            SELECT id, user_id, amount, category, description, expense_date, created_at
            FROM expenses
            WHERE user_id = ?
            ORDER BY expense_date DESC, id DESC
            """,
            (user_id,),
        ).fetchall()

    return rows


def get_expense_for_user(db, expense_id: int, user_id: int):
    """Single expense if it belongs to user."""
    return db.execute(
        """
        SELECT id, user_id, amount, category, description, expense_date, created_at
        FROM expenses WHERE id = ? AND user_id = ?
        """,
        (expense_id, user_id),
    ).fetchone()


def update_expense(db, expense_id: int, user_id: int, amount: float, category: str, description: str, expense_date: str) -> bool:
    """Update expense; returns True if a row was updated."""
    cur = db.execute(
        """
        UPDATE expenses
        SET amount = ?, category = ?, description = ?, expense_date = ?
        WHERE id = ? AND user_id = ?
        """,
        (
            amount,
            category.strip() or "general",
            (description or "").strip(),
            expense_date,
            expense_id,
            user_id,
        ),
    )
    db.commit()
    return cur.rowcount > 0


def delete_expense(db, expense_id: int, user_id: int) -> bool:
    """Delete expense; returns True if a row was removed."""
    cur = db.execute(
        "DELETE FROM expenses WHERE id = ? AND user_id = ?",
        (expense_id, user_id),
    )
    db.commit()
    return cur.rowcount > 0


def sum_and_by_category_for_month(db, user_id: int, year: int, month: int):
    """Total spent and per-category totals for a calendar month."""
    start = date(year, month, 1).isoformat()

    if month == 12:
        end_exclusive = date(year + 1, 1, 1).isoformat()
    else:
        end_exclusive = date(year, month + 1, 1).isoformat()

    total_row = db.execute(
        """
        SELECT COALESCE(SUM(amount), 0) AS total
        FROM expenses
        WHERE user_id = ? AND expense_date >= ? AND expense_date < ?
        """,
        (user_id, start, end_exclusive),
    ).fetchone()

    cat_rows = db.execute(
        """
        SELECT category, COALESCE(SUM(amount), 0) AS total
        FROM expenses
        WHERE user_id = ? AND expense_date >= ? AND expense_date < ?
        GROUP BY category
        ORDER BY total DESC
        """,
        (user_id, start, end_exclusive),
    ).fetchall()

    return float(total_row["total"]), [(r["category"], float(r["total"])) for r in cat_rows]