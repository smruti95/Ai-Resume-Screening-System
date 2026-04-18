"""
Service for ranking candidates
"""

class CandidateRanker:
    """Ranks candidates based on match scores and other criteria"""
    
    @staticmethod
    def rank_candidates(candidates_with_scores: list) -> list:
        """
        Rank candidates from highest to lowest score
        
        Args:
            candidates_with_scores: List of dicts with 'candidate_id' and 'score'
            
        Returns:
            Sorted list of candidates
        """
        return sorted(candidates_with_scores, key=lambda x: x.get('score', 0), reverse=True)
    
    @staticmethod
    def filter_top_candidates(ranked_candidates: list, top_n: int = 10) -> list:
        """Get the top N candidates"""
        return ranked_candidates[:top_n]

    @staticmethod
    def group_by_suitability(ranked_candidates: list) -> dict:
        """Group candidates by suitability levels"""
        groups = {
            "Strong Match": [],
            "Potential Match": [],
            "Not a Fit": []
        }
        
        for cand in ranked_candidates:
            score = cand.get('score', 0)
            if score >= 0.8:
                groups["Strong Match"].append(cand)
            elif score >= 0.5:
                groups["Potential Match"].append(cand)
            else:
                groups["Not a Fit"].append(cand)
                
        return groups
