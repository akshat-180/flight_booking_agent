import httpx

from app.core.config import settings
from app.models.flight import FlightSearchRequest


class DuffelService:

    BASE_URL = settings.DUFFEL_BASE_URL

    def __init__(self):
        self.headers = {
            "Authorization": f"Bearer {settings.DUFFEL_API_TOKEN}",
            "Duffel-Version": "v2",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }

    async def search_flights(
        self,
        search: FlightSearchRequest
    ):

        slices = [
            {
                "origin": search.origin,
                "destination": search.destination,
                "departure_date": search.departure_date.isoformat()
            }
        ]

        # Add another slice for a return journey
        if search.return_date:
            slices.append({
                "origin": search.destination,
                "destination": search.origin,
                "departure_date": search.return_date.isoformat()
            })

        passengers = [
            {"type": "adult"}
            for _ in range(search.adults)
        ]

        payload = {
            "data": {
                "slices": slices,
                "passengers": passengers,
                "cabin_class": search.cabin_class,
                "max_connections": search.max_connections
            }
        }

        url = f"{self.BASE_URL}/air/offer_requests"

        params = {
            "return_offers": "true",
            "supplier_timeout": 15000,
            "view": "offers"
        }

        async with httpx.AsyncClient(timeout=25.0) as client:

            response = await client.post(
                url,
                headers=self.headers,
                params=params,
                json=payload
            )

            if response.is_error:
                try:
                    error_data = response.json()
                except ValueError:
                    error_data = {"message": response.text[:500]}

                raise DuffelAPIError(
                    response.status_code,
                    error_data
                )

            return response.json()


class DuffelAPIError(Exception):

    def __init__(self, status_code, details):
        self.status_code = status_code
        self.details = details

        super().__init__(
            f"Duffel API error: {status_code}"
        )
