"""Shared SEC EDGAR fixtures and mock httpx transport for offline deterministic tests."""

from __future__ import annotations

import json
import httpx
import pytest


SAMPLE_FORM_D_XML = """<?xml version="1.0"?>
<edgarSubmission>
  <schemaVersion>X0708</schemaVersion>
  <submissionType>D</submissionType>
  <primaryIssuer>
    <cik>0001987654</cik>
    <entityName>Apex Cloud Robotics Inc.</entityName>
    <jurisdictionOfInc>DE</jurisdictionOfInc>
    <entityType>Corporation</entityType>
  </primaryIssuer>
  <relatedPersonsList>
    <relatedPersonInfo>
      <relatedPersonName>
        <firstName>Elena</firstName>
        <lastName>Vance</lastName>
      </relatedPersonName>
      <relatedPersonAddress>
        <city>San Francisco</city>
        <stateOrCountry>CA</stateOrCountry>
        <stateOrCountryDescription>CALIFORNIA</stateOrCountryDescription>
      </relatedPersonAddress>
      <relatedPersonRelationshipList>
        <relationship>Executive Officer</relationship>
        <relationship>Director</relationship>
      </relatedPersonRelationshipList>
    </relatedPersonInfo>
    <relatedPersonInfo>
      <relatedPersonName>
        <firstName>Marcus</firstName>
        <lastName>Chen</lastName>
      </relatedPersonName>
      <relatedPersonAddress>
        <city>Austin</city>
        <stateOrCountry>TX</stateOrCountry>
        <stateOrCountryDescription>TEXAS</stateOrCountryDescription>
      </relatedPersonAddress>
      <relatedPersonRelationshipList>
        <relationship>Director</relationship>
      </relatedPersonRelationshipList>
    </relatedPersonInfo>
  </relatedPersonsList>
  <offeringData>
    <industryGroup>
      <industryGroupType>Technology</industryGroupType>
    </industryGroup>
    <typeOfFiling>
      <newOrAmendment>
        <dateOfFirstSale>
          <value>2026-11-18</value>
        </dateOfFirstSale>
      </newOrAmendment>
    </typeOfFiling>
    <offeringSalesAmounts>
      <totalOfferingAmount>12500000</totalOfferingAmount>
      <totalAmountSold>8250000</totalAmountSold>
      <totalRemaining>4250000</totalRemaining>
      <isTotalOfferingAmountIndefinite>false</isTotalOfferingAmountIndefinite>
    </offeringSalesAmounts>
  </offeringData>
</edgarSubmission>
"""

SAMPLE_FORM_D_SMALL_XML = """<?xml version="1.0"?>
<edgarSubmission>
  <submissionType>D/A</submissionType>
  <primaryIssuer>
    <cik>0001112223</cik>
    <entityName>Small Bio Labs LLC</entityName>
    <jurisdictionOfInc>NY</jurisdictionOfInc>
    <entityType>Limited Liability Company</entityType>
  </primaryIssuer>
  <offeringData>
    <industryGroup>
      <industryGroupType>Biotechnology</industryGroupType>
    </industryGroup>
    <offeringSalesAmounts>
      <totalOfferingAmount>250000</totalOfferingAmount>
      <totalAmountSold>250000</totalAmountSold>
      <totalRemaining>0</totalRemaining>
      <isTotalOfferingAmountIndefinite>false</isTotalOfferingAmountIndefinite>
    </offeringSalesAmounts>
  </offeringData>
</edgarSubmission>
"""

SAMPLE_EFTS_RESPONSE = {
    "hits": {
        "total": {"value": 3},
        "hits": [
            {
                "_id": "0001987654-26-000010:primary_doc.xml",
                "_source": {
                    "adsh": "0001987654-26-000010",
                    "form": "D",
                    "ciks": ["0001987654"],
                    "display_names": ["Apex Cloud Robotics Inc."],
                    "file_date": "2026-12-01",
                    "items": [],
                    "file_num": ["021-500001"],
                    "biz_locations": ["San Francisco, CA"],
                    "sics": [],
                },
            },
            {
                "_id": "0001112223-26-000004:primary_doc.xml",
                "_source": {
                    "adsh": "0001112223-26-000004",
                    "form": "D/A",
                    "ciks": ["0001112223"],
                    "display_names": ["Small Bio Labs LLC"],
                    "file_date": "2026-11-28",
                    "items": [],
                    "file_num": ["021-500002"],
                    "biz_locations": ["New York, NY"],
                    "sics": [],
                },
            },
            {
                "_id": "0001318605-26-000099:tm2600099d1_8k.htm",
                "_source": {
                    "adsh": "0001318605-26-000099",
                    "form": "8-K",
                    "ciks": ["0001318605"],
                    "display_names": ["Enterprise Grid Corp"],
                    "file_date": "2026-12-02",
                    "items": ["5.02", "1.01"],
                    "file_num": ["001-34756"],
                    "biz_locations": ["Austin, TX"],
                    "sics": ["7372"],
                },
            },
        ],
    }
}

SAMPLE_SUBMISSIONS_RESPONSE = {
    "cik": "0001318605",
    "name": "Enterprise Grid Corp",
    "sicDescription": "Prepackaged Software",
    "stateOfIncorporation": "DE",
    "filings": {
        "recent": {
            "form": ["8-K", "10-Q", "D"],
            "filingDate": ["2026-12-02", "2026-11-10", "2026-10-15"],
            "accessionNumber": [
                "0001318605-26-000099",
                "0001318605-26-000080",
                "0001987654-26-000010",
            ],
            "primaryDocument": [
                "tm2600099d1_8k.htm",
                "tm2600080d1_10q.htm",
                "xslFormDX01/primary_doc.xml",
            ],
            "items": [["5.02", "1.01"], [], []],
        }
    },
}


def build_mock_transport() -> httpx.MockTransport:
    """Create a deterministic httpx.MockTransport simulating SEC EDGAR APIs."""

    def handler(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        if "efts.sec.gov/LATEST/search-index" in url:
            forms_param = request.url.params.get("forms", "")
            requested_forms = set(forms_param.split(",")) if forms_param else set()
            filtered_hits = [
                h
                for h in SAMPLE_EFTS_RESPONSE["hits"]["hits"]
                if not requested_forms or h["_source"]["form"] in requested_forms
            ]
            return httpx.Response(
                200,
                json={"hits": {"total": {"value": len(filtered_hits)}, "hits": filtered_hits}},
            )
        if "data.sec.gov/submissions/CIK0001318605.json" in url:
            return httpx.Response(200, json=SAMPLE_SUBMISSIONS_RESPONSE)
        if "1987654/000198765426000010/primary_doc.xml" in url or "1318605/000198765426000010/primary_doc.xml" in url:
            return httpx.Response(200, text=SAMPLE_FORM_D_XML)
        if "1112223/000111222326000004/primary_doc.xml" in url:
            return httpx.Response(200, text=SAMPLE_FORM_D_SMALL_XML)
        return httpx.Response(404, json={"error": f"Unhandled mock URL: {url}"})

    return httpx.MockTransport(handler)


@pytest.fixture
def mock_transport() -> httpx.MockTransport:
    return build_mock_transport()
