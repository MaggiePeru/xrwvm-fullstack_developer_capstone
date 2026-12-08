"""Pruebas de la app Django. Los servicios externos (Express/Mongo y el
analizador de sentimientos) se simulan con mock, así que no hace falta
tenerlos encendidos."""
import json
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import CarMake, CarModel


class ModelosTest(TestCase):
    def setUp(self):
        self.marca = CarMake.objects.create(name='Toyota', description='x')

    def test_str_devuelve_el_nombre(self):
        modelo = CarModel.objects.create(car_make=self.marca, name='Corolla')
        self.assertEqual(str(self.marca), 'Toyota')
        self.assertEqual(str(modelo), 'Corolla')

    def test_el_anio_debe_estar_entre_2015_y_2023(self):
        for anio in (2014, 2024):
            modelo = CarModel(car_make=self.marca, name='X', year=anio)
            with self.assertRaises(ValidationError):
                modelo.full_clean()
        CarModel(car_make=self.marca, name='X', year=2020).full_clean()


class AutenticacionTest(TestCase):
    def post_json(self, ruta, datos):
        return self.client.post(
            ruta, data=json.dumps(datos), content_type='application/json'
        )

    def test_registro_crea_el_usuario_y_abre_sesion(self):
        res = self.post_json('/djangoapp/register', {
            'userName': 'ana', 'password': 'Clave#123', 'firstName': 'Ana',
            'lastName': 'Perez', 'email': 'ana@example.com',
        })
        self.assertEqual(res.json()['status'], 'Authenticated')
        self.assertTrue(User.objects.filter(username='ana').exists())

    def test_registro_rechaza_usuario_repetido(self):
        User.objects.create_user('ana', password='x')
        res = self.post_json('/djangoapp/register', {
            'userName': 'ana', 'password': 'x', 'firstName': 'A',
            'lastName': 'B', 'email': 'a@example.com',
        })
        self.assertEqual(res.json()['error'], 'Already Registered')

    def test_login_correcto_e_incorrecto(self):
        User.objects.create_user('ana', password='Clave#123')
        ok = self.post_json(
            '/djangoapp/login', {'userName': 'ana', 'password': 'Clave#123'}
        )
        self.assertEqual(ok.json()['status'], 'Authenticated')
        mal = self.post_json(
            '/djangoapp/login', {'userName': 'ana', 'password': 'otra'}
        )
        self.assertNotIn('status', mal.json())

    def test_logout_limpia_el_usuario(self):
        res = self.client.get('/djangoapp/logout')
        self.assertEqual(res.json(), {'userName': ''})


class AutosTest(TestCase):
    def test_get_cars_carga_los_datos_iniciales_la_primera_vez(self):
        self.assertEqual(CarMake.objects.count(), 0)
        res = self.client.get('/djangoapp/get_cars')
        self.assertEqual(res.status_code, 200)
        self.assertGreater(len(res.json()['CarModels']), 0)
        self.assertGreater(CarMake.objects.count(), 0)


class ConcesionariosTest(TestCase):
    @patch('djangoapp.views.get_request')
    def test_lista_todos_los_concesionarios(self, get_request):
        get_request.return_value = [{'id': 1, 'state': 'Texas'}]
        res = self.client.get('/djangoapp/get_dealers/')
        get_request.assert_called_once_with('/fetchDealers')
        self.assertEqual(res.json()['dealers'], [{'id': 1, 'state': 'Texas'}])

    @patch('djangoapp.views.get_request')
    def test_filtra_por_estado(self, get_request):
        get_request.return_value = []
        self.client.get('/djangoapp/get_dealers/Kansas')
        get_request.assert_called_once_with('/fetchDealers/Kansas')

    @patch('djangoapp.views.get_request')
    def test_detalle_de_un_concesionario(self, get_request):
        get_request.return_value = [{'id': 7}]
        res = self.client.get('/djangoapp/dealer/7')
        get_request.assert_called_once_with('/fetchDealer/7')
        self.assertEqual(res.json()['status'], 200)

    @patch('djangoapp.views.analyze_review_sentiments')
    @patch('djangoapp.views.get_request')
    def test_las_resenas_incluyen_el_sentimiento(self, get_request, analizar):
        get_request.return_value = [{'review': 'Excelente servicio'}]
        analizar.return_value = {'sentiment': 'positive'}
        res = self.client.get('/djangoapp/reviews/dealer/3')
        get_request.assert_called_once_with('/fetchReviews/dealer/3')
        self.assertEqual(res.json()['reviews'][0]['sentiment'], 'positive')


class ResenasTest(TestCase):
    def test_no_se_puede_publicar_sin_iniciar_sesion(self):
        res = self.client.post(
            '/djangoapp/add_review', data=json.dumps({'review': 'hola'}),
            content_type='application/json',
        )
        self.assertEqual(res.json()['status'], 403)

    @patch('djangoapp.views.post_review')
    def test_con_sesion_iniciada_envia_la_resena(self, post_review):
        User.objects.create_user('ana', password='x')
        self.client.login(username='ana', password='x')
        res = self.client.post(
            '/djangoapp/add_review', data=json.dumps({'review': 'hola'}),
            content_type='application/json',
        )
        self.assertEqual(res.json()['status'], 200)
        post_review.assert_called_once_with({'review': 'hola'})
