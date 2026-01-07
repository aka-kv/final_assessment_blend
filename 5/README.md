# 🚕 Urban Mobility Insights Assistant

## GenAI-Powered Analytics for Decision-Makers

Natural language interface for NYC taxi data analytics using Google Gemini AI.

---

## 🎯 Features

### Natural Language Queries
Ask questions in plain English:
- "What were the busiest pickup zones last month?"
- "When is surge demand highest?"
- "How does weekend demand compare to weekdays?"
- "What percentage of trips are high-value?"

### AI-Powered Insights
- **Executive Summaries**: Comprehensive monthly reports
- **Trend Explanations**: Why metrics changed
- **KPI Analysis**: Revenue, demand, patterns
- **Actionable Recommendations**: Data-driven decisions

### Interactive Dashboard
- Real-time statistics
- Suggested questions
- Chat history
- Quick insights panel

---

## 🚀 Setup Instructions

### 1. Install Dependencies

```bash
cd C:\Users\Keerthivasan\Desktop\Blend\final_assessment\5
pip install -r requirements.txt
```

### 2. Verify Data Path

Ensure cleaned data exists at:
```
C:\Users\Keerthivasan\Desktop\Blend\final_assessment\cleaned_yellow_tripdata_2015-01.csv
```

### 3. Run the App

```bash
streamlit run streamlit_app.py
```

The app will open in your browser at: `http://localhost:8501`

---

## 📊 Architecture

### Components

**1. data_analyzer.py**
- Loads and analyzes taxi data
- Computes KPIs and statistics
- Provides structured data for AI

**2. gemini_assistant.py**
- Direct Gemini API integration (no LangChain)
- Prompt engineering for accurate responses
- Context-aware query handling

**3. streamlit_app.py**
- Interactive web interface
- Chat-based interaction
- Real-time dashboard

### Why NO LangChain?

✅ **Simpler**: Direct API calls, fewer dependencies  
✅ **Faster**: No middleware overhead  
✅ **Transparent**: Full control over prompts  
✅ **Maintainable**: Easier to debug and modify  
✅ **Reliable**: For sensitive projects, less complexity = better  

---

## 💡 Usage Examples

### Basic Questions
```
Q: What is the total revenue?
A: The total revenue for January 2015 is $186,881,228.38 from 12,665,543 trips.
```

### Complex Analysis
```
Q: Why is revenue higher during peak hours?
A: Peak hours (7-9 AM and 5-7 PM) show higher revenue due to:
   • Increased demand from commuters
   • Higher trip frequency despite shorter distances
   • Consistent fare rates during rush hours
   
   Data shows peak hours account for 30% of trips but shorter average distances (2.6 miles vs 2.9 miles off-peak).
```

### Executive Summary
```
Click "Generate Executive Summary" button to get:
- Overall performance snapshot
- Key metrics and trends
- Operational insights
- Strategic recommendations
```

---

## 🛠️ Technical Details

### Data Analysis Methods

**TaxiDataAnalyzer** provides:
- `get_basic_stats()` - Overview metrics
- `get_busiest_zones()` - Zone analysis
- `get_hourly_demand()` - Hourly patterns
- `get_weekly_pattern()` - Day-of-week analysis
- `get_peak_vs_offpeak()` - Peak hour comparison
- `get_high_value_trips()` - Premium segment analysis
- `generate_executive_summary()` - Comprehensive report

### AI Assistant Features

**UrbanMobilityAssistant** capabilities:
- Context-aware responses
- Data-driven insights
- Trend explanations
- Natural language understanding
- Conversation history tracking

### Prompt Engineering

The assistant uses carefully crafted prompts:
1. **System Context**: Sets role and dataset info
2. **Data Context**: Provides relevant statistics
3. **Instructions**: Guidelines for response format
4. **User Query**: The actual question

---

## 📈 Sample Questions to Try

**Zone Analysis:**
- What are the top 5 busiest pickup zones?
- Which zones generate the most revenue?
- Compare JFK vs Newark airport trips

**Time Patterns:**
- When is demand highest during the day?
- How does Monday compare to Friday?
- What are the surge demand hours?

**Revenue Analysis:**
- What is the average fare per trip?
- Why did revenue fluctuate?
- Which days had the highest revenue?

**Operational Insights:**
- What is the peak vs off-peak performance?
- Where should we increase capacity?
- What are high-value trip characteristics?

---

## 🔐 Security Notes

- API key is hardcoded for this assignment
- For production: Use environment variables
- Never commit API keys to version control
- Consider rate limiting for public deployment

---

## 🎨 Customization

### Change UI Colors
Edit CSS in `streamlit_app.py`:
```python
st.markdown("""
<style>
    .main-header { color: #your-color; }
</style>
""")
```

### Add New Questions
Update `get_predefined_questions()` in `gemini_assistant.py`

### Modify Analysis
Add new methods to `TaxiDataAnalyzer` class

---

## 📝 Assignment Checklist

✅ **Natural Language Queries**: Users can ask questions freely  
✅ **Executive Summaries**: Generate comprehensive reports  
✅ **Trend Explanations**: AI explains why patterns occur  
✅ **Gemini API Integration**: Direct API calls working  
✅ **Streamlit Interface**: Clean, professional UI  
✅ **No LangChain**: Simplified architecture  
✅ **Data-Driven**: All responses backed by actual data  

---

## 🐛 Troubleshooting

**Error: Module not found**
```bash
pip install -r requirements.txt
```

**Error: API key invalid**
- Check key in `streamlit_app.py` line 56
- Verify Google AI Studio account

**Error: Cannot load CSV**
- Verify file path in `streamlit_app.py` line 54
- Check file exists and is readable

**App won't start**
```bash
# Kill existing streamlit processes
taskkill /f /im streamlit.exe
# Try again
streamlit run streamlit_app.py
```

---

## 📞 Support

For issues or questions, check:
1. Error messages in terminal
2. Streamlit console logs
3. Data file integrity

---

**Generated**: January 2026  
**Assignment**: GenAI Urban Mobility Insights Assistant  
**Tech Stack**: Streamlit + Gemini AI + Pandas
