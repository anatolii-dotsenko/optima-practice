"""Locust load and stress testing scenarios for Optima Coffee."""

from locust import HttpUser, between, task


class CoffeeShopUser(HttpUser):
    """Simulated coffee shop visitor browsing menu and checking service health."""

    wait_time = between(0.2, 0.8)

    @task(3)
    def get_menu_items(self) -> None:
        self.client.get("/api/v1/menu/items")

    @task(2)
    def get_categories(self) -> None:
        self.client.get("/api/v1/menu/categories")

    @task(1)
    def get_homepage(self) -> None:
        self.client.get("/")

    @task(1)
    def get_health(self) -> None:
        self.client.get("/health")
