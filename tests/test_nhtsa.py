import httpx
import pytest

from carmech.nhtsa import NHTSAClient, NHTSAError

RECALLS = {"Count": 1, "Message": "Results returned successfully", "results": [{
    "NHTSACampaignNumber": "19V182000", "parkIt": True, "Component": "AIR BAGS:FRONTAL:DRIVER SIDE:INFLATOR MODULE",
    "Summary": "Inflator may explode.", "Consequence": "Sharp fragments.", "Remedy": "Replace inflator.",
}]}

COMPLAINTS = {"count": 1, "message": "Results returned successfully", "results": [{
    "odiNumber": 11697171, "crash": False, "fire": False,
    "components": "SERVICE BRAKES, HYDRAULIC:FOUNDATION COMPONENTS, STEERING",
    "summary": "Grinding when braking and steering pulls left.",
}]}

VIN = {"Results": [{"Make": "HONDA", "Model": "Civic", "ModelYear": "2015", "DisplacementL": "1.8",
                    "EngineCylinders": "4", "DriveType": "FWD"}]}


def client_for(handler):
    return NHTSAClient(httpx.Client(transport=httpx.MockTransport(handler)), retries=0)


def test_recalls_parsed():
    c = client_for(lambda req: httpx.Response(200, json=RECALLS))
    recalls = c.recalls("acura", "rdx", 2012)
    assert recalls[0].campaign_number == "19V182000"
    assert recalls[0].park_it is True


def test_complaints_parsed_with_systems():
    c = client_for(lambda req: httpx.Response(200, json=COMPLAINTS))
    comp = c.complaints("honda", "civic", 2015)[0]
    assert comp.systems == ["SERVICE BRAKES", "STEERING"]


def test_sends_case_sensitive_params():
    seen = {}

    def handler(req):
        seen.update(req.url.params)
        return httpx.Response(200, json=RECALLS)

    client_for(handler).recalls("honda", "civic", 2015)
    assert seen == {"make": "honda", "model": "civic", "modelYear": "2015"}


def test_no_data_returns_empty():
    c = client_for(lambda req: httpx.Response(400, json={"message": "No results"}))
    assert c.complaints("nope", "car", 1990) == []


def test_decode_vin():
    c = client_for(lambda req: httpx.Response(200, json=VIN))
    v = c.decode_vin("2hgfb2f50fh000000")
    assert (v.make, v.year, v.engine) == ("HONDA", 2015, "1.8L 4 cyl")


def test_bad_vin_length():
    with pytest.raises(ValueError):
        client_for(lambda req: httpx.Response(200, json=VIN)).decode_vin("123")


def test_server_error_raises():
    with pytest.raises(NHTSAError):
        client_for(lambda req: httpx.Response(503)).recalls("a", "b", 2020)
