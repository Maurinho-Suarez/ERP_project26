import json

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import Currency
from materials.models import Material, MaterialType, Unit
from suppliers.models import Supplier
from core.models import Status

from .models import LinesPurchaseOrder, OrderStatus, PurchaseOrder

# Create your tests here.


class PurchaseApiTests(TestCase):
    def setUp(self):
        self.unit = Unit.objects.create(name='Piece', symbol='PC')
        self.material_type = MaterialType.objects.create(name='Raw Material', symbol='RM')
        self.material_status = Status.objects.create(name='Active', is_active=True)
        self.material = Material.objects.create(
            id_material='MAT-001',
            name='Test material',
            unit=self.unit,
            material_type=self.material_type,
            status=self.material_status,
        )
        self.currency = Currency.objects.create(
            name='US Dollar',
            code='USD',
            symbol='$',
        )
        self.supplier = Supplier.objects.create(
            id_supplier='SUP-001',
            legal_name='Test Supplier',
            name='Test Supplier',
            tax_id='123',
            country='Test',
            state_province='Test',
            city='Test',
            address='Test',
            zip_code=12345,
            phone=123456789,
            email='supplier@example.com',
            contact_name='Test',
            contact_role='Sales',
            category='Materials',
            payment_terms='Net 30',
            currency='USD',
            payment_method='Bank',
            bank_account='123',
            status='Active',
        )
        OrderStatus.objects.create(pk=1, name='Sent', symbol='SE')
        self.order_status = OrderStatus.objects.create(pk=2, name='Draft', symbol='DR')
        self.user = get_user_model().objects.create_user(
            username='buyer',
            password='test-password',
        )

    def test_supplier_details_returns_currency_string(self):
        response = self.client.get(
            f'/purchases/api/supplier/details/{self.supplier.id_supplier}/'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['currency'], 'USD')

    def test_material_details_returns_unit_name(self):
        response = self.client.get(
            f'/purchases/api/material/details/{self.material.id_material}/'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['unit'], 'Piece')

    def test_create_purchase_order_get_renders_form(self):
        response = self.client.get('/purchases/create_order/')

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'purchases/purchase_order_create.html')

    def test_create_purchase_order_accepts_scalar_line_values(self):
        self.client.force_login(self.user)
        payload = {
            'supplier_id': self.supplier.id_supplier,
            'estimated_deliver_date': '2026-12-01',
            'lines': [{
                'id_material': self.material.id_material,
                'unit_material': self.unit.symbol,
                'currency_supplier': self.currency.symbol,
                'quantity': '5',
                'price': '12.50',
                'position': 1,
            }],
        }

        response = self.client.post(
            '/purchases/create_order/',
            data=json.dumps(payload),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 201, response.content)
        line = LinesPurchaseOrder.objects.get()
        self.assertEqual(line.id_material, self.material)
        self.assertEqual(line.unit_material, self.unit)
        self.assertEqual(line.currency_supplier, self.currency)
