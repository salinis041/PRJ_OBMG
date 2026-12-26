import os
import time
import httpx


class DataProxyClient:

    def __init__(self):

        self.base_url = os.getenv(
            "DP_BASE_URL",
            "http://127.0.0.1:5001"
        )

        self.client_id = os.getenv("DP_CLIENT_ID")
        self.client_secret = os.getenv("DP_CLIENT_SECRET")

        self.access_token = None
        self.token_expiry = 0
        self.token_scope = set()

        self.http = httpx.Client(
            base_url=self.base_url,
            timeout=httpx.Timeout(15.0, connect=5.0)
        )

    # ---------------------------------------
    # GET AUTHENTICATION TOKEN
    # ---------------------------------------
    def get_access_token(self, scope):

        requested_scopes = set(scope.split())

        # Reuse token if it is valid and has all requested scopes
        if (
            self.access_token
            and time.monotonic() < self.token_expiry
            and requested_scopes.issubset(self.token_scope)
        ):
            return self.access_token

        if not self.client_id or not self.client_secret:
            raise RuntimeError(
                "Data Proxy credentials are not configured"
            )

        response = self.http.post(
            "/oauth/token",
            auth=(self.client_id, self.client_secret),
            data={
                "grant_type": "client_credentials",
                "scope": scope
            }
        )

        response.raise_for_status()

        token_data = response.json()

        self.access_token = token_data["access_token"]

        self.token_scope = set(
            token_data.get("scope", "").split()
        )

        expires_in = int(token_data.get("expires_in", 300))

        self.token_expiry = (
            time.monotonic() + max(0, expires_in - 30)
        )

        return self.access_token

    # ---------------------------------------
    # COMMON HTTP REQUEST
    # ---------------------------------------
    def request(self, method, endpoint, scope, **kwargs):

        print("DATA PROXY REQUEST STARTED")
        print("URL:", self.base_url + endpoint)

        try:
            print("Getting OAuth token...")
            token = self.get_access_token(scope)
            print("OAuth token received successfully")

            headers = dict(kwargs.pop("headers", {}) or {})
            headers["Authorization"] = f"Bearer {token}"

            print("Calling Data Proxy API...")

            response = self.http.request(
                method,
                endpoint,
                headers=headers,
                timeout=httpx.Timeout(30.0, connect=5.0),
                **kwargs
            )

            print("API STATUS:", response.status_code)

            response.raise_for_status()

            if response.status_code == 204 or not response.content:
                return {}

            return response.json()

        except httpx.ReadTimeout:
            print("ERROR: Data Proxy response timed out")
            raise

        except httpx.ConnectError:
            print("ERROR: Cannot connect to Data Proxy")
            raise

        except Exception as e:
            print("DATA PROXY ERROR:", repr(e))
            raise
    # def request(
    #         self,
    #         method,
    #         endpoint,
    #         scope,
    #         **kwargs
    # ):
    #
    #     token = self.get_access_token(scope)
    #
    #     headers = dict(kwargs.pop("headers", {}) or {})
    #     headers["Authorization"] = f"Bearer {token}"
    #
    #     # Build complete Data Proxy URL
    #     url = f"{self.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
    #
    #     response = self.http.request(
    #         method,
    #         url,
    #         headers=headers,
    #         **kwargs
    #     )
    #
    #     # Refresh token and retry once on 401
    #     if response.status_code == 401:
    #         self.access_token = None
    #         self.token_expiry = 0
    #         self.token_scope = set()
    #
    #         token = self.get_access_token(scope)
    #         headers["Authorization"] = f"Bearer {token}"
    #
    #         response = self.http.request(
    #             method,
    #             url,
    #             headers=headers,
    #             **kwargs
    #         )
    #
    #     response.raise_for_status()
    #
    #     if response.status_code == 204 or not response.content:
    #         return {}
    #
    #     return response.json()
    # ---------------------------------------
    # CLOSE HTTP CONNECTION
    # ---------------------------------------
    def close(self):
        self.http.close()
data_proxy_client = DataProxyClient()