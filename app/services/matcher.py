"""
Service for matching resumes with job descriptions
"""

class ResumeMatcher:
    """Matches candidates to job descriptions"""
    
    @staticmethod
    def calculate_match_score(resume_data: dict, job_data: dict) -> float:
        """
        Calculate compatibility score between a resume and job description
        """
        resume_skills = set([s.lower() for s in resume_data.get("skills", [])])
        job_skills = set([s.lower() for s in job_data.get("required_skills", [])])
        
        if not job_skills:
            return 0.0
            
        # Skill match ratio
        matching_skills = resume_skills.intersection(job_skills)
        skill_score = len(matching_skills) / len(job_skills)
        
        # Experience match (simplified)
        exp_score = 0.0
        required_exp = job_data.get("min_experience", 0)
        actual_exp = resume_data.get("experience", {}).get("total_years", 0)
        
        if actual_exp >= required_exp:
            exp_score = 1.0
        elif required_exp > 0:
            exp_score = actual_exp / required_exp
            
        # Weighted average
        final_score = (skill_score * 0.7) + (exp_score * 0.3)
        return round(final_score, 2)

    @staticmethod
    def get_matching_reasons(resume_data: dict, job_data: dict) -> list:
        """Identify why a candidate matches or doesn't match"""
        reasons = []
        resume_skills = set([s.lower() for s in resume_data.get("skills", [])])
        job_skills = set([s.lower() for s in job_data.get("required_skills", [])])
        
        common = resume_skills.intersection(job_skills)
        if common:
            reasons.append(f"Matching skills: {', '.join(common)}")
            
        missing = job_skills - resume_skills
        if missing:
            reasons.append(f"Missing key skills: {', '.join(missing)}")
            
        return reasons
