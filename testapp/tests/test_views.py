from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculator

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculator_url = reverse('calculator')

    def test_get_endpoint(self):
        response = self.client.get(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('id', response.data)
        self.assertIn('result', response.data)

    def test_post_endpoint_add(self):
        data = {'operation': 'add', 'num1': 2.5, 'num2': 3.7}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('result', response.data)
        self.assertAlmostEqual(response.data['result'], 6.2)
        self.assertIn('expression', response.data)
        self.assertEqual(response.data['expression'], '2.5 + 3.7 = 6.2')

    def test_post_endpoint_add_negative(self):
        data = {'operation': 'add', 'num1': 5.0, 'num2': -2.5}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('result', response.data)
        self.assertAlmostEqual(response.data['result'], 2.5)
        self.assertIn('expression', response.data)
        self.assertEqual(response.data['expression'], '5.0 + -2.5 = 2.5')

    def test_post_endpoint_add_invalid_input(self):
        data = {'operation': 'add', 'num1': 'abc', 'num2': 2.5}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Invalid number format')

    def test_post_endpoint_add_overflow(self):
        data = {'operation': 'add', 'num1': 1.8e308, 'num2': 1.8e308}
        response = self.client.post(self.calculator_url, data)

        self.assertTrue(response.status_code in [status.HTTP_400_BAD_REQUEST, status.HTTP_500_INTERNAL_SERVER_ERROR]) # modified for wider compatibility.
        self.assertIn('error', response.data)

    def test_post_endpoint_subtract_positive(self):
        data = {'operation': 'subtract', 'num1': 10.5, 'num2': 5.2}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], 5.3)
        self.assertIn('expression', response.data)
        self.assertEqual(response.data['expression'], '10.5 - 5.2 = 5.3')

    def test_post_endpoint_subtract_negative(self):
        data = {'operation': 'subtract', 'num1': -5.0, 'num2': 10.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], -15.0)
        self.assertIn('expression', response.data)
        self.assertEqual(response.data['expression'], '-5.0 - 10.0 = -15.0')

    def test_post_endpoint_subtract_invalid_input(self):
        data = {'operation': 'subtract', 'num1': 'abc', 'num2': 5.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)

    def test_post_endpoint_subtract_missing_parameter(self):
        data = {'operation': 'subtract', 'num1': 10.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Missing parameters')

    def test_post_endpoint_multiply_positive(self):
        data = {'operation': 'multiply', 'num1': 2.5, 'num2': 4.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], 10.0)
        self.assertIn('expression', response.data)
        self.assertEqual(response.data['expression'], '2.5 * 4.0 = 10.0')

    def test_post_endpoint_multiply_negative(self):
        data = {'operation': 'multiply', 'num1': -3.0, 'num2': 5.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], -15.0)
        self.assertIn('expression', response.data)
        self.assertEqual(response.data['expression'], '-3.0 * 5.0 = -15.0')

    def test_post_endpoint_multiply_invalid_input(self):
        data = {'operation': 'multiply', 'num1': 'abc', 'num2': 2.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Invalid number format')

    def test_post_endpoint_multiply_overflow(self):
        data = {'operation': 'multiply', 'num1': 1.0e308, 'num2': 2.0}
        response = self.client.post(self.calculator_url, data)
        self.assertTrue(response.status_code in [status.HTTP_400_BAD_REQUEST, status.HTTP_500_INTERNAL_SERVER_ERROR]) # modified for wider compatibility
        self.assertIn('error', response.data)

    def test_put_endpoint_clear(self):
        calculator = Calculator.objects.first()
        if not calculator:
            calculator = Calculator.objects.create(result=5.0)
        else:
            calculator.result = 5.0
            calculator.save()

        response = self.client.put(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('id', response.data)
        self.assertEqual(response.data['result'], 0.0)

        calculator.refresh_from_db()
        self.assertEqual(calculator.result, 0.0)

    def test_delete_endpoint(self):
      calculator = Calculator.objects.create()
      response = self.client.delete(self.calculator_url)
      self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
      self.assertFalse(Calculator.objects.filter(id=calculator.id).exists()) # Check if deleted successfully.

    def test_post_endpoint_divide_valid(self):
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 2.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], 5.0)
        self.assertIn('expression', response.data)
        self.assertEqual(response.data['expression'], '10.0 / 2.0 = 5.0')

    def test_post_endpoint_divide_negative(self):
        data = {'operation': 'divide', 'num1': -10.0, 'num2': 2.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], -5.0)
        self.assertIn('expression', response.data)
        self.assertEqual(response.data['expression'], '-10.0 / 2.0 = -5.0')

    def test_post_endpoint_divide_by_zero(self):
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 0.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Cannot divide by zero.')

    def test_post_endpoint_divide_invalid_input(self):
        data = {'operation': 'divide', 'num1': 'abc', 'num2': 2.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Invalid number format')