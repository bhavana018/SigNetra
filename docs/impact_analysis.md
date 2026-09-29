Small UI Fix for Model Status
1. **Restate**: Update the UI header to conditionally show "MODEL · none" (in a neutral/UNAVAILABLE style) instead of a hardcoded "MODEL HASH ✓". It will only show the green check if the `model_hash_valid` flag from `/api/system` is true. We will ensure `/api/system` calculates this by checking if a file in `data/models/` matches the `model_sha256` specified in the config. We will also ensure `ENGINE`, `CATALOGUE` and `OFFLINE` are pulled dynamically from the API rather than hard-coded.
2. **Impact analysis**:
   - Files changed: `web/src/pages/HomePage.tsx` (to add the conditional UI logic and confirm other chips use API data) and `server/app.py` (to calculate `model_hash_valid` dynamically by hashing the files in `data/models/`).
   - Tests: Update any related server-side test for `/api/system` if it exists.
   - Effect: API `/api/system` will provide accurate `model_hash_valid`. UI will reflect it accurately.
   - Rules/SPEC: Aligns with non-negotiable rule #2 (Never fabricate a result, show actual status).
   - Size: Small (< 15 mins).
