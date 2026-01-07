"""
Gemini AI Assistant for Urban Mobility Insights
Direct API integration without LangChain
"""

import google.generativeai as genai
from typing import Dict, Any, List
import json


class UrbanMobilityAssistant:
    """GenAI assistant for taxi data insights using Gemini API"""
    
    def __init__(self, api_key: str, data_analyzer):
        """Initialize Gemini assistant"""
        genai.configure(api_key=api_key)
        
        # Use Gemini 2.5 Flash for faster responses
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        
        self.analyzer = data_analyzer
        self.conversation_history = []
        
        print("Gemini AI Assistant initialized")
    
    def _create_context_prompt(self, data_context: Dict[str, Any]) -> str:
        """Create context from data for the AI"""
        return f"""
You are an expert urban mobility analyst with deep knowledge of taxi operations and transportation analytics.

DATASET CONTEXT:
- Period: {data_context.get('date_range_start')} to {data_context.get('date_range_end')}
- Total Trips: {data_context.get('total_trips'):,}
- Total Revenue: ${data_context.get('total_revenue'):,.2f}
- Average Fare: ${data_context.get('avg_fare'):.2f}
- Average Distance: {data_context.get('avg_distance'):.2f} miles

IMPORTANT INSTRUCTIONS:
1. Provide clear, concise, business-focused answers
2. Use specific numbers from the data when available
3. Explain trends and patterns in simple terms
4. Give actionable insights for decision-makers
5. Format numbers with commas for readability
6. Use bullet points for clarity
7. If asked about data not available, clearly state that

Your responses should be professional, data-driven, and helpful for urban mobility planning.
"""
    
    def answer_question(self, question: str, data_context: Dict[str, Any] = None) -> str:
        """Answer a natural language question about the taxi data"""
        
        if data_context is None:
            data_context = self.analyzer.get_basic_stats()
        
        # Create full prompt
        context_prompt = self._create_context_prompt(data_context)
        
        # Add relevant data based on question keywords
        additional_context = self._get_relevant_data(question)
        
        full_prompt = f"""
{context_prompt}

RELEVANT DATA FOR THIS QUESTION:
{json.dumps(additional_context, indent=2)}

USER QUESTION: {question}

Please provide a comprehensive, data-driven answer based on the information above.
"""
        
        try:
            response = self.model.generate_content(full_prompt)
            answer = response.text
            
            # Store in history
            self.conversation_history.append({
                'question': question,
                'answer': answer,
                'data_context': additional_context
            })
            
            return answer
            
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def _get_relevant_data(self, question: str) -> Dict[str, Any]:
        """Get relevant data based on question keywords"""
        question_lower = question.lower()
        relevant_data = {}
        
        # Basic stats always included
        relevant_data['basic_stats'] = self.analyzer.get_basic_stats()
        
        # Zone-related questions
        if any(word in question_lower for word in ['zone', 'area', 'location', 'pickup', 'where']):
            relevant_data['zones'] = self.analyzer.get_busiest_zones()
        
        # Time-related questions
        if any(word in question_lower for word in ['hour', 'time', 'when', 'surge', 'peak', 'busy']):
            relevant_data['hourly'] = self.analyzer.get_hourly_demand()
            relevant_data['peak_analysis'] = self.analyzer.get_peak_vs_offpeak()
        
        # Day/week questions
        if any(word in question_lower for word in ['day', 'week', 'monday', 'friday', 'weekend']):
            relevant_data['weekly'] = self.analyzer.get_weekly_pattern()
        
        # Revenue questions
        if any(word in question_lower for word in ['revenue', 'money', 'earning', 'income', 'drop', 'increase']):
            relevant_data['revenue'] = self.analyzer.get_revenue_trends()
            relevant_data['monthly'] = self.analyzer.get_monthly_trends()
        
        # High-value questions
        if any(word in question_lower for word in ['high value', 'premium', 'expensive', 'top']):
            relevant_data['high_value'] = self.analyzer.get_high_value_trips()
        
        return relevant_data
    
    def generate_executive_summary(self) -> str:
        """Generate monthly executive summary"""
        
        summary_data = self.analyzer.generate_executive_summary()
        
        prompt = f"""
You are writing an executive summary for urban mobility stakeholders.

DATA OVERVIEW:
{json.dumps(summary_data, indent=2)}

Please generate a comprehensive monthly executive summary that includes:

1. **EXECUTIVE OVERVIEW** (2-3 sentences)
   - Overall performance snapshot
   - Key highlights

2. **KEY METRICS**
   - Total trips and revenue
   - Average fare and distance
   - Growth indicators

3. **OPERATIONAL INSIGHTS**
   - Busiest zones and their characteristics
   - Peak demand patterns
   - High-value trip segments

4. **TRENDS & PATTERNS**
   - Hourly demand analysis
   - Weekly patterns
   - Peak vs off-peak performance

5. **STRATEGIC RECOMMENDATIONS**
   - 3-4 actionable recommendations
   - Areas for optimization
   - Revenue opportunities

Format the summary professionally with clear sections, bullet points, and specific numbers.
Keep it concise but comprehensive (about 400-500 words).
"""
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error generating summary: {str(e)}"
    
    def explain_trend(self, metric: str, context: Dict[str, Any]) -> str:
        """Explain why a particular trend occurred"""
        
        prompt = f"""
You are analyzing a specific trend in urban mobility data.

METRIC: {metric}

DATA CONTEXT:
{json.dumps(context, indent=2)}

Please provide a detailed explanation of this trend including:
1. What the data shows
2. Possible reasons for this pattern
3. External factors that might influence this (weather, events, seasonality)
4. Implications for operations
5. Recommendations for action

Be specific and actionable.
"""
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error generating explanation: {str(e)}"
    
    def get_predefined_questions(self) -> List[str]:
        """Return list of common questions users can ask"""
        return [
            "What were the busiest pickup zones last month?",
            "When is surge demand highest?",
            "What are the peak hours for taxi demand?",
            "How does weekend demand compare to weekdays?",
            "What percentage of trips are high-value?",
            "What is the average revenue per trip?",
            "Which day of the week has the most trips?",
            "How do peak hours compare to off-peak hours?",
            "What zones generate the most revenue?",
            "What is the typical trip distance?"
        ]
