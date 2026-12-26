class CVRConnector:
    """Connector boundary. Live CVR/Datafordeleren access requires configured credentials
    and a verified current API contract. This placeholder intentionally does not fabricate data.
    """
    def search_companies(self, **filters):
        raise NotImplementedError(
            "CVR connector is not configured. Add Datafordeleren credentials and implement "
            "the current CVR GraphQL contract before enabling discovery."
        )
