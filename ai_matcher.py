import os
import logging
from google import genai
from dotenv import load_dotenv

load_dotenv()

class AIMatcher:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key or self.api_key == "your_api_key_here":
            logging.warning("GEMINI_API_KEY is not set or is the default value.")
            
        self.client = genai.Client(api_key=self.api_key)

    def evaluate_fit(self, job_description, profile_json):
        """
        Takes the JD and the user's JSON profile.
        Returns a score from 1-100 indicating match quality.
        """
        prompt = (
            f"""Act as an expert recruiter. Given the following job description and the candidate's profile,
            score the match between 1 and 100,\n\n
            Job Description: {job_description}\n\n
            Candidate Profile: {profile_json}\n\n
            Return ONLY the numeric score."""
        )
        try:
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
            )
            score = int(response.text.strip())
            return score
        except Exception as e:
            logging.error(f"Error evaluating fit: {e}")
            return 0  # Default to 0 if we can't parse or API fails

    def generate_cover_letter(self, job_description, profile_json, company_name):
        """
        Generates a concise, customized cover letter for the given JD.
        """
        prompt = (
            f"""Write a concise and professional cover letter for the company {company_name}
            based on the following Job Description and Candidate Profile.
            Keep it under 250 words, focusing on how the candidate's specific skills in their profile
            match the job's requirements.\n\n
            Job Description:\n{job_description}\n\n
            Profile:\n{profile_json}"""
        )
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logging.error(f"Error generating cover letter: {e}")
            return "Could not generate cover letter."

    def answer_question(self, question, job_description, profile_json):
        """
        Answers specific application questions (e.g., 'Why do you want to work here?').
        """
        prompt = (
            f"""You are the candidate applying for a job. Answer this application question professionally
            and accurately based on your profile and the job description.\n\n
            Question: {question}\n\n
            Job Description: {job_description}\n\n
            Profile: {profile_json}\n\n
            Keep the answer under 100 words."""
        )
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logging.error(f"Error answering question: {e}")
            return "Could not answer."
