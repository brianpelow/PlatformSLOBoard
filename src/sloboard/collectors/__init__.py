"""Data collectors.

No credentials: labelled sample data. Credentials present but the call fails:
CollectorError, which the API returns as 502. Sample numbers never stand in for
a failed read.
"""


class CollectorError(RuntimeError):
    """A configured source could not be read."""
