import pytest
from app.agents.scoring import compute_support_strength, compute_total_score
from app.domain.opportunity import OpportunityScore


class TestComputeSupportStrength:
    """Tests for compute_support_strength function."""
    
    def test_minimal_signals(self):
        """Test with minimal signals and sources."""
        result = compute_support_strength(
            signals_count=1,
            sources_count=1,
            days_span=60,
        )
        assert result == 1
    
    def test_moderate_signals(self):
        """Test with moderate signals (>=3)."""
        result = compute_support_strength(
            signals_count=3,
            sources_count=1,
            days_span=60,
        )
        assert result == 2
    
    def test_high_signals(self):
        """Test with high signals (>=7)."""
        result = compute_support_strength(
            signals_count=7,
            sources_count=1,
            days_span=60,
        )
        assert result == 3
    
    def test_multiple_sources(self):
        """Test with multiple sources (>=3)."""
        result = compute_support_strength(
            signals_count=1,
            sources_count=3,
            days_span=60,
        )
        assert result == 2
    
    def test_fast_developing_story(self):
        """Test with fast-developing story (<=30 days)."""
        result = compute_support_strength(
            signals_count=1,
            sources_count=1,
            days_span=20,
        )
        assert result == 2
    
    def test_maximum_score(self):
        """Test maximum score (capped at 5)."""
        result = compute_support_strength(
            signals_count=10,
            sources_count=5,
            days_span=10,
        )
        assert result == 5
    
    def test_all_factors_combined(self):
        """Test with all positive factors."""
        result = compute_support_strength(
            signals_count=7,
            sources_count=3,
            days_span=15,
        )
        # base=1 + signals>=3(+1) + signals>=7(+1) + sources>=3(+1) + days<=30(+1) = 5
        assert result == 5


class TestComputeTotalScore:
    """Tests for compute_total_score function."""
    
    def test_average_scores(self):
        """Test with average scores (all 3s)."""
        score = OpportunityScore(
            speed_to_market=3,
            mvp_complexity=3,
            market_size=3,
            risk_level=3,
        )
        support_strength = 3
        
        result = compute_total_score(score, support_strength)
        
        # 0.30*3 + 0.25*(6-3) + 0.20*3 + 0.10*(6-3) + 0.15*3
        # = 0.9 + 0.75 + 0.6 + 0.3 + 0.45 = 3.0
        assert result == 3.0
    
    def test_best_case_scores(self):
        """Test with best possible scores."""
        score = OpportunityScore(
            speed_to_market=5,
            mvp_complexity=1,  # Low complexity is good
            market_size=5,
            risk_level=1,  # Low risk is good
        )
        support_strength = 5
        
        result = compute_total_score(score, support_strength)
        
        # 0.30*5 + 0.25*(6-1) + 0.20*5 + 0.10*(6-1) + 0.15*5
        # = 1.5 + 1.25 + 1.0 + 0.5 + 0.75 = 5.0
        assert result == 5.0
    
    def test_worst_case_scores(self):
        """Test with worst possible scores."""
        score = OpportunityScore(
            speed_to_market=1,
            mvp_complexity=5,  # High complexity is bad
            market_size=1,
            risk_level=5,  # High risk is bad
        )
        support_strength = 1
        
        result = compute_total_score(score, support_strength)
        
        # 0.30*1 + 0.25*(6-5) + 0.20*1 + 0.10*(6-5) + 0.15*1
        # = 0.3 + 0.25 + 0.2 + 0.1 + 0.15 = 1.0
        assert result == 1.0
    
    def test_mixed_scores(self):
        """Test with mixed scores."""
        score = OpportunityScore(
            speed_to_market=4,
            mvp_complexity=2,
            market_size=4,
            risk_level=2,
        )
        support_strength = 4
        
        result = compute_total_score(score, support_strength)
        
        # 0.30*4 + 0.25*(6-2) + 0.20*4 + 0.10*(6-2) + 0.15*4
        # = 1.2 + 1.0 + 0.8 + 0.4 + 0.6 = 4.0
        assert result == 4.0
