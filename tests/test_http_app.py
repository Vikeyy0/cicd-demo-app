"""Tests for the HTTP application logic."""

import unittest

from src.http_app import route


class HttpTests(unittest.TestCase):
    def test_health(self):
        self.assertEqual(route("/health"), (200, {"status": "ok"}))

    def test_add(self):
        self.assertEqual(route("/add?a=2&b=3"), (200, {"result": 5}))

    def test_invalid_numbers(self):
        for target in (
            "/add?a=abc&b=3",
            "/add?a=2",
            "/add?a=&b=3",
            "/add?a=nan&b=3",
            "/add?a=inf&b=3",
            "/add?a=1&b=2&b=3",
        ):
            with self.subTest(target=target):
                self.assertEqual(route(target)[0], 400)

    def test_unknown_path(self):
        self.assertEqual(route("/missing")[0], 404)
