"""CONGELA comportamiento actual: el cobro de un pedido de mesa de punta a punta
(flujo crítico 1 de `docs/auditoria-legado.md`) — `checkout.pay_order` →
`build_sale` → `issue_for_sale`, con la respuesta que serializa la API.

Describe lo que el código hace HOY, no lo que debería hacer. Dos puntos que
llaman la atención quedan fijados a propósito, sin juzgarlos:

  - La factura sale SIN el prefijo configurado en el negocio (`checkout.py` no
    pasa `invoice_prefix` a `build_sale`).
  - Cobrar dos veces el mismo pedido se acepta y emite una segunda venta y una
    segunda factura.

Si este test falla tras un cambio, la pregunta es si el negocio autorizó ese
cambio de comportamiento.

Ejecutar solo este módulo:

    python -m unittest app.characterization_tests.test_cobro_venta_factura -v
"""
import unittest
from decimal import Decimal
from uuid import UUID

from sqlalchemy import select

from app.characterization_tests import orders_fixtures as fx
from app.api.v1.invoices import service as invoices
from app.api.v1.orders import checkout
from app.api.v1.orders.schemas import PayIn
from app.api.v1.sales.schemas import PaymentIn, SaleResponse
from app.models.inventory_movement import InventoryMovement

# Identificadores fijos para que la salida se pueda comparar literalmente. Llevan letras porque
# SQLite convierte en número un UUID formado solo por dígitos.
def _id(n: int) -> UUID:
    return UUID(f"aaaaaaaa-0000-4000-8000-{n:012d}")


CAJERO = _id(1)
TURNO = _id(2)
MESA = _id(3)
PEDIDO = _id(4)
HAMBURGUESA = _id(5)
LIMONADA = _id(6)
TARJETA = _id(7)
EFECTIVO = _id(8)


class TestCobroVentaFactura(unittest.TestCase):
    maxDiff = None

    def _sin_azar(self, datos: dict, *claves: str) -> dict:
        """Quita los ids y fechas que cambian en cada ejecución, exigiendo que vengan."""
        for clave in claves:
            self.assertIsNotNone(datos.pop(clave), clave)
        return datos

    def test_cobro_de_pedido_de_mesa_con_pago_mixto(self):
        # ------------------------------------------------------------ Escenario
        db = fx.new_session()
        mesa = fx.make_dining_table(db, id=MESA, number=7, name="Terraza 7", status="ocupada")
        sesion = fx.make_table_session(db, table=mesa)
        categoria = fx.make_category(db)
        hamburguesa = fx.make_variant(
            db, id=HAMBURGUESA, price=Decimal("18000"), name="Sencilla",
            product=fx.make_product(db, category=categoria, name="Hamburguesa"),
        )
        limonada = fx.make_variant(
            db, id=LIMONADA, price=Decimal("4500"), name="Vaso",
            product=fx.make_product(db, category=categoria, name="Limonada"),
        )
        pedido = fx.make_customer_order(
            db, sesion, id=PEDIDO, status="entregada", customer_name="Ana",
        )
        fx.make_order_item(db, pedido, hamburguesa, quantity=2)
        fx.make_order_item(db, pedido, limonada, quantity=3)
        promocion = fx.make_promotion(db, status="active")
        fx.add_rule_to_promotion(
            db, promocion, type="percent", value=Decimal("10"), min_qty=1, variants=[limonada],
        )
        fx.make_cash_shift(db, id=TURNO)
        fx.make_payment_method(db, id=TARJETA, name="Tarjeta", is_cash=False)
        fx.make_payment_method(db, id=EFECTIVO, name="Efectivo", is_cash=True)
        db.commit()

        cajero = fx.make_user_double(id=CAJERO, name="Caro")
        negocio = fx.make_tenant_double(invoice_prefix="FAC")
        entrada = PayIn(
            cash_shift_id=TURNO,
            discount=Decimal("500"),
            tax=Decimal("2000"),
            tip=Decimal("5000"),
            payments=[
                PaymentIn(payment_method_id=TARJETA, amount=Decimal("30000"), reference="VOUCHER-123"),
                PaymentIn(payment_method_id=EFECTIVO, amount=Decimal("30000")),
            ],
        )

        # ---------------------------------------------------------------- Cobro
        venta = checkout.pay_order(db, PEDIDO, entrada, cajero, negocio)
        respuesta = SaleResponse.model_validate(venta).model_dump(mode="json")

        self._sin_azar(respuesta, "id", "sold_at", "promotion_evaluated_at")
        lineas = sorted(
            (self._sin_azar(linea, "id") for linea in respuesta.pop("items")),
            key=lambda linea: linea["description"],
        )
        pagos = sorted(
            (self._sin_azar(pago, "id", "paid_at") for pago in respuesta.pop("payments")),
            key=lambda pago: pago["payment_method_name"],
        )

        self.assertEqual(respuesta, {
            "cash_shift_id": str(TURNO),
            "user_id": str(CAJERO),
            "user_name": "Caro",
            "customer_name": "Ana",
            "subtotal": "49500.00",
            # 500 manual + 1350 de la promoción (10 % sobre 13500 de limonadas).
            "discount": "1850.00",
            "tax": "2000.00",
            "tip": "5000.00",
            "total": "54650.00",
            "paid_amount": "60000.00",
            "change_given": "5350.00",
            "status": "paid",
            "invoice": {"prefix": "", "number": 1},  # el negocio tiene "FAC"
            "dining_table": {"id": str(MESA), "number": 7, "name": "Terraza 7"},
        })
        lineas_esperadas = [
            {
                "product_variant_id": str(HAMBURGUESA), "description": "Hamburguesa - Sencilla",
                "options": [], "quantity": 2, "unit_price": "18000.00",
                "line_total": "36000.00", "combo_id": None,
            },
            {
                "product_variant_id": str(LIMONADA), "description": "Limonada - Vaso",
                "options": [], "quantity": 3, "unit_price": "4500.00",
                "line_total": "13500.00", "combo_id": None,
            },
        ]
        self.assertEqual(lineas, lineas_esperadas)
        self.assertEqual(pagos, [
            {
                "payment_method_id": str(EFECTIVO), "payment_method_name": "Efectivo",
                "is_cash": True, "amount": "30000.00", "reference": None,
            },
            {
                "payment_method_id": str(TARJETA), "payment_method_name": "Tarjeta",
                "is_cash": False, "amount": "30000.00", "reference": "VOUCHER-123",
            },
        ])

        # -------------------------------------------------------------- Factura
        facturas = invoices.list_invoices(db, order_id=PEDIDO)
        self.assertEqual(len(facturas), 1)
        factura = facturas[0].model_dump(mode="json")
        self._sin_azar(factura, "id", "sale_id", "issued_at")
        lineas_factura = sorted(factura.pop("items"), key=lambda linea: linea["description"])

        self.assertEqual(factura, {
            "customer_order_id": str(PEDIDO),
            "prefix": "",
            "number": 1,
            "full_number": "000001",
            "customer_name": "Ana",
            "subtotal": "49500.00",
            "discount": "1850.00",
            "tax": "2000.00",
            "tip": "5000.00",
            "total": "54650.00",
            "status": "issued",
            "user_name": "Caro",
            "cufe": None,
            "dian_status": None,
        })
        self.assertEqual(
            lineas_factura,
            [{k: v for k, v in linea.items() if k != "combo_id"} for linea in lineas_esperadas],
        )

        # ------------------------------------------- Efectos fuera de la venta
        db.refresh(pedido)
        self.assertEqual(pedido.payment_status, "PAID")
        self.assertEqual(pedido.status, "entregada")
        # El cobro no mueve inventario.
        self.assertEqual(db.execute(select(InventoryMovement)).all(), [])

        # ------------------------------------- Segundo cobro del mismo pedido
        segunda = checkout.pay_order(db, PEDIDO, entrada, cajero, negocio)

        self.assertNotEqual(segunda.id, venta.id)
        self.assertEqual(segunda.total, Decimal("54650.00"))
        self.assertEqual(
            sorted(f.number for f in invoices.list_invoices(db, order_id=PEDIDO)), [1, 2],
        )


if __name__ == "__main__":
    unittest.main()
