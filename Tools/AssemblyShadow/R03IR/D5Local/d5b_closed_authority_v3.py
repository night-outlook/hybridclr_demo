"""Terminal authority boundary for the source-only version of the V3 runner."""


def deny_admission():
    # No input to this version represents a verified live controller session.
    return {
        "result": "DryAdmissionDenied",
        "missing": ["ExternallyPinnedQ", "AuthenticatedUserDecision",
                    "IndependentExecutableReview", "PhysicalCustody", "LiveControllerSession"],
        "canDispatch": False, "canWrite": False, "outputCreated": False,
        "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": "NotAuthorized",
        "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
    }
