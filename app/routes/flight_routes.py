
from fastapi import APIRouter, HTTPException

from app.models.flight import FlightSearchRequest
from app.services.duffel_service import (
    DuffelService,
    DuffelAPIError
)

router = APIRouter(prefix="/api/flights", tags=["Flights"])

duffel_service = DuffelService()


def format_offer(offer):

    journeys = []

    for slice_data in offer.get("slices", []):

        segments = []

        for segment in slice_data.get("segments", []):

            origin = segment.get("origin") or {}
            destination = segment.get("destination") or {}
            carrier = segment.get("operating_carrier") or {}

            segments.append({
                "airline": carrier.get("name"),
                "flight_number": segment.get("marketing_carrier_flight_number"),
                "origin": origin.get("iata_code"),
                "destination": destination.get("iata_code"),
                "departure": segment.get("departing_at"),
                "arrival": segment.get("arriving_at")
            })

        journeys.append({
            "segments": segments
        })

    owner = offer.get("owner") or {}

    return {
        "offer_id": offer.get("id"),
        "airline": owner.get("name"),
        "price": offer.get("total_amount"),
        "currency": offer.get("total_currency"),
        "expires_at": offer.get("expires_at"),
        "journeys": journeys
    }


@router.post("/search")
async def search_flights(search: FlightSearchRequest):

    try:

        result = await duffel_service.search_flights(search)

        data = result.get("data", {})
        offers = data.get("offers", [])

        formatted_offers = [
            format_offer(offer)
            for offer in offers
        ]

        return {
            "offer_request_id": data.get("id"),
            "total_offers": len(formatted_offers),
            "offers": formatted_offers
        }

    except DuffelAPIError as e:

        raise HTTPException(
            status_code=502,
            detail={
                "message": "Flight provider request failed",
                "provider_status": e.status_code,
                "provider_error": e.details
            }
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )
