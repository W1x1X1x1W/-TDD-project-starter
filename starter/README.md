# Udatracker Starter Code

## Reflection

- I kept the business rules inside `OrderTracker` and made the Flask routes thin wrappers around it. That keeps validation, duplicate checks, and status updates testable without depending on HTTP.
- A useful testing insight was that the first API failures clearly showed the route functions returning `None`. The failing tests made the next implementation step obvious: return JSON responses with the right status codes.
- The unit tests also shaped the update logic. Copying the stored order before changing its status avoids accidental in-place mutation and makes the behavior easier to reason about.
- If I continued the project, I would add persistent storage and a `DELETE` endpoint, then expand API tests for invalid request bodies and duplicate order responses.

