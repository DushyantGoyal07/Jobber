class BasePlatform:
    def __init__(self, page, profile):
        """
        Initialize with a Playwright Page object and the user's profile JSON data.
        """
        self.page = page
        self.profile = profile

    async def login(self):
        """
        Navigate to login page, fill credentials if necessary.
        (Ideally handled by saved state, but fallback logic can go here).
        """
        raise NotImplementedError("Login method must be implemented by subclasses.")

    async def discover_jobs(self, search_query, location):
        """
        Search for jobs based on query and location.
        Returns a list of job URLs/metadata.
        """
        raise NotImplementedError("Discover jobs method must be implemented by subclasses.")

    async def extract_job_description(self, job_url):
        """
        Navigate to the job URL and extract the full raw text JD.
        """
        raise NotImplementedError("Extract JD method must be implemented.")

    async def apply_to_job(self, job_url, ai_matcher):
        """
        Navigate to the form, answer questions using AI, upload resume, and apply.
        """
        raise NotImplementedError("Apply to job method must be implemented.")
