from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate, Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDateEdit,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ...database import Database
from ...services.formatting import money
from ..dialogs import TransactionDialog
from ..widgets import MetricCard


class FinancePage(QWidget):
    data_changed = Signal()

    def __init__(self, db: Database, parent=None) -> None:
        super().__init__(parent)
        self.db = db

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 28)
        root.setSpacing(16)

        top = QHBoxLayout()
        labels = QVBoxLayout()
        title = QLabel("Finanzas")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Registra ingresos, gastos y controla tu balance mensual.")
        subtitle.setObjectName("muted")
        labels.addWidget(title)
        labels.addWidget(subtitle)
        top.addLayout(labels)
        top.addStretch()

        self.month_input = QDateEdit()
        self.month_input.setDisplayFormat("MMMM yyyy")
        self.month_input.setCalendarPopup(True)
        self.month_input.setDate(QDate.currentDate())
        self.month_input.dateChanged.connect(lambda _date: self.refresh())
        add_button = QPushButton("+ Nuevo movimiento")
        add_button.setObjectName("primaryButton")
        add_button.clicked.connect(self.add_transaction)
        top.addWidget(self.month_input)
        top.addWidget(add_button)
        root.addLayout(top)

        metrics = QGridLayout()
        metrics.setHorizontalSpacing(14)
        self.income_card = MetricCard("Ingresos")
        self.expense_card = MetricCard("Gastos")
        self.balance_card = MetricCard("Balance")
        metrics.addWidget(self.income_card, 0, 0)
        metrics.addWidget(self.expense_card, 0, 1)
        metrics.addWidget(self.balance_card, 0, 2)
        root.addLayout(metrics)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Fecha", "Tipo", "Categoría", "Descripción", "Monto"])
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        root.addWidget(self.table, 1)

        actions = QHBoxLayout()
        delete = QPushButton("Eliminar movimiento")
        delete.setObjectName("dangerButton")
        delete.clicked.connect(self.delete_transaction)
        actions.addStretch()
        actions.addWidget(delete)
        root.addLayout(actions)

    def _month_prefix(self) -> str:
        return self.month_input.date().toString("yyyy-MM")

    def add_transaction(self) -> None:
        dialog = TransactionDialog(self)
        if dialog.exec():
            self.db.add_transaction(**dialog.values())
            self.month_input.setDate(QDate.fromString(dialog.values()["tx_date"], "yyyy-MM-dd"))
            self.refresh()
            self.data_changed.emit()

    def delete_transaction(self) -> None:
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Selecciona un movimiento", "Selecciona el movimiento que deseas eliminar.")
            return
        transaction_id = self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        answer = QMessageBox.question(self, "Eliminar movimiento", "¿Eliminar este movimiento financiero?")
        if answer == QMessageBox.StandardButton.Yes:
            self.db.delete_transaction(int(transaction_id))
            self.refresh()
            self.data_changed.emit()

    def refresh(self) -> None:
        month = self._month_prefix()
        summary = self.db.finance_summary(month)
        self.income_card.set_value(money(summary["income"]), "Total del mes")
        self.expense_card.set_value(money(summary["expenses"]), "Total del mes")
        self.balance_card.set_value(money(summary["balance"]), "Ingresos menos gastos")

        transactions = self.db.list_transactions(month)
        self.table.setRowCount(len(transactions))
        for row, tx in enumerate(transactions):
            date_item = QTableWidgetItem(tx["tx_date"])
            date_item.setData(Qt.ItemDataRole.UserRole, int(tx["id"]))
            signed_amount = tx["amount"] if tx["kind"] == "Ingreso" else -tx["amount"]
            values = [
                date_item,
                QTableWidgetItem(tx["kind"]),
                QTableWidgetItem(tx["category"]),
                QTableWidgetItem(tx["description"] or "—"),
                QTableWidgetItem(money(signed_amount)),
            ]
            for column, item in enumerate(values):
                self.table.setItem(row, column, item)
        for column in (0, 1, 2, 4):
            self.table.resizeColumnToContents(column)
