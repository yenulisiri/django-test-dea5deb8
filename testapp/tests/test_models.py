from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculator

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculator = Calculator.objects.create()

    def test_model_creation(self):
        calculator = Calculator.objects.create()
        self.assertIsInstance(calculator, Calculator)
        self.assertEqual(calculator.result, 0.0)

    def test_model_methods(self):
        calculator = self.calculator  # Use the instance created in setUp
        self.assertEqual(calculator.add(2, 3), 5)
        self.assertEqual(calculator.subtract(5, 2), 3)
        self.assertEqual(calculator.multiply(4, 2), 8)
        self.assertEqual(calculator.divide(10, 2), 5)

        with self.assertRaises(ValueError):
            calculator.divide(5, 0)

        calculator.result = 10.0
        self.assertEqual(calculator.get_result(), 10.0)

        calculator.clear()
        self.assertEqual(calculator.result, 0.0)

    def test_model_string_representation(self):
        calculator = self.calculator # Use the instance created in setUp
        self.assertEqual(str(calculator), f"Calculator (Result: {calculator.result})")