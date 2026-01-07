"""
Data Analysis Module for NYC Taxi Data
Computes KPIs and statistics for GenAI insights
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Any, List
import warnings
warnings.filterwarnings('ignore')


class TaxiDataAnalyzer:
    """Analyzes NYC taxi data and provides statistics for GenAI queries"""
    
    def __init__(self, csv_path: str):
        """Initialize analyzer with cleaned data"""
        print("Loading cleaned taxi data...")
        self.df = pd.read_csv(csv_path, low_memory=False)
        
        # Convert datetime columns
        datetime_cols = [col for col in self.df.columns if 'datetime' in col.lower()]
        for col in datetime_cols:
            self.df[col] = pd.to_datetime(self.df[col], errors='coerce')
        
        # Identify key columns
        self.pickup_col = [col for col in self.df.columns if 'pickup' in col.lower() and 'datetime' in col.lower()][0]
        self.fare_col = [col for col in self.df.columns if 'fare' in col.lower() and 'amount' in col.lower()][0]
        self.tip_col = [col for col in self.df.columns if 'tip' in col.lower() and 'amount' in col.lower()][0]
        self.total_col = [col for col in self.df.columns if 'total' in col.lower() and 'amount' in col.lower()][0]
        self.distance_col = [col for col in self.df.columns if 'distance' in col.lower()][0]
        
        print(f"Dataset loaded: {len(self.df):,} records")
        
    def get_basic_stats(self) -> Dict[str, Any]:
        """Get basic dataset statistics"""
        return {
            'total_trips': len(self.df),
            'total_revenue': float(self.df[self.total_col].sum()),
            'avg_fare': float(self.df[self.fare_col].mean()),
            'avg_distance': float(self.df[self.distance_col].mean()),
            'avg_tip': float(self.df[self.tip_col].mean()),
            'date_range_start': str(self.df[self.pickup_col].min().date()),
            'date_range_end': str(self.df[self.pickup_col].max().date())
        }
    
    def get_busiest_zones(self, top_n: int = 10) -> Dict[str, Any]:
        """Get busiest pickup zones by trip count"""
        # Try different column name variations
        zone_col = None
        for col_name in ['RateCodeID', 'RatecodeID', 'ratecode_id', 'rate_code_id']:
            if col_name in self.df.columns:
                zone_col = col_name
                break
        
        if zone_col:
            zones = self.df.groupby(zone_col).agg({
                self.total_col: ['count', 'sum'],
                self.fare_col: 'mean',
                self.distance_col: 'mean'
            }).round(2)
            
            zones.columns = ['trip_count', 'total_revenue', 'avg_fare', 'avg_distance']
            zones = zones.sort_values('trip_count', ascending=False).head(top_n)
            
            return {
                'zones': zones.to_dict('index'),
                'zone_names': {
                    1: 'Standard Rate',
                    2: 'JFK Airport',
                    3: 'Newark Airport',
                    4: 'Nassau/Westchester',
                    5: 'Negotiated Fare',
                    6: 'Group Ride'
                }
            }
        return {}
    
    def get_hourly_demand(self) -> Dict[str, Any]:
        """Get demand patterns by hour"""
        self.df['hour'] = self.df[self.pickup_col].dt.hour
        
        hourly = self.df.groupby('hour').agg({
            self.total_col: ['count', 'sum'],
            self.fare_col: 'mean'
        }).round(2)
        
        hourly.columns = ['trip_count', 'revenue', 'avg_fare']
        
        peak_hour = hourly['trip_count'].idxmax()
        surge_hours = hourly.nlargest(3, 'trip_count').index.tolist()
        
        return {
            'hourly_data': hourly.to_dict('index'),
            'peak_hour': int(peak_hour),
            'surge_hours': [int(h) for h in surge_hours],
            'peak_trips': int(hourly.loc[peak_hour, 'trip_count'])
        }
    
    def get_weekly_pattern(self) -> Dict[str, Any]:
        """Get demand patterns by day of week"""
        self.df['day_of_week'] = self.df[self.pickup_col].dt.dayofweek
        
        weekly = self.df.groupby('day_of_week').agg({
            self.total_col: ['count', 'sum'],
            self.fare_col: 'mean'
        }).round(2)
        
        weekly.columns = ['trip_count', 'revenue', 'avg_fare']
        
        day_names = {0: 'Monday', 1: 'Tuesday', 2: 'Wednesday', 3: 'Thursday', 
                     4: 'Friday', 5: 'Saturday', 6: 'Sunday'}
        
        weekly_dict = weekly.to_dict('index')
        weekly_named = {day_names[k]: v for k, v in weekly_dict.items()}
        
        busiest_day = day_names[weekly['trip_count'].idxmax()]
        
        return {
            'weekly_data': weekly_named,
            'busiest_day': busiest_day
        }
    
    def get_monthly_trends(self) -> Dict[str, Any]:
        """Get monthly trends and statistics"""
        self.df['month'] = self.df[self.pickup_col].dt.month
        self.df['year'] = self.df[self.pickup_col].dt.year
        
        monthly = self.df.groupby(['year', 'month']).agg({
            self.total_col: ['count', 'sum'],
            self.fare_col: 'mean',
            self.distance_col: 'mean'
        }).round(2)
        
        monthly.columns = ['trip_count', 'revenue', 'avg_fare', 'avg_distance']
        
        return {
            'monthly_data': monthly.to_dict('index')
        }
    
    def get_peak_vs_offpeak(self) -> Dict[str, Any]:
        """Compare peak vs off-peak hours"""
        self.df['hour'] = self.df[self.pickup_col].dt.hour
        self.df['is_peak'] = self.df['hour'].apply(
            lambda h: 'Peak' if (7 <= h <= 9) or (17 <= h <= 19) else 'Off-Peak'
        )
        
        peak_analysis = self.df.groupby('is_peak').agg({
            self.total_col: ['count', 'sum'],
            self.fare_col: 'mean',
            self.distance_col: 'mean'
        }).round(2)
        
        peak_analysis.columns = ['trip_count', 'revenue', 'avg_fare', 'avg_distance']
        
        return {
            'peak_offpeak_data': peak_analysis.to_dict('index')
        }
    
    def get_high_value_trips(self, percentile: float = 90) -> Dict[str, Any]:
        """Analyze high-value trips"""
        threshold = self.df[self.total_col].quantile(percentile / 100)
        
        high_value = self.df[self.df[self.total_col] >= threshold]
        
        # By hour
        high_value['hour'] = high_value[self.pickup_col].dt.hour
        by_hour = high_value.groupby('hour').size().to_dict()
        
        # By zone
        zone_col = 'RatecodeID' if 'RatecodeID' in high_value.columns else None
        by_zone = {}
        if zone_col:
            by_zone = high_value.groupby(zone_col).size().to_dict()
        
        return {
            'threshold': float(threshold),
            'count': len(high_value),
            'percentage': round((len(high_value) / len(self.df)) * 100, 2),
            'avg_value': float(high_value[self.total_col].mean()),
            'by_hour': by_hour,
            'by_zone': by_zone
        }
    
    def get_revenue_trends(self) -> Dict[str, Any]:
        """Get revenue trend analysis"""
        daily_revenue = self.df.groupby(self.df[self.pickup_col].dt.date)[self.total_col].sum()
        
        return {
            'total_revenue': float(daily_revenue.sum()),
            'avg_daily_revenue': float(daily_revenue.mean()),
            'max_daily_revenue': float(daily_revenue.max()),
            'min_daily_revenue': float(daily_revenue.min()),
            'revenue_std': float(daily_revenue.std()),
            'best_day': str(daily_revenue.idxmax()),
            'worst_day': str(daily_revenue.idxmin())
        }
    
    def generate_executive_summary(self) -> Dict[str, Any]:
        """Generate comprehensive executive summary"""
        basic = self.get_basic_stats()
        zones = self.get_busiest_zones(top_n=5)
        hourly = self.get_hourly_demand()
        weekly = self.get_weekly_pattern()
        peak = self.get_peak_vs_offpeak()
        high_value = self.get_high_value_trips()
        revenue = self.get_revenue_trends()
        
        return {
            'period': f"{basic['date_range_start']} to {basic['date_range_end']}",
            'overview': basic,
            'top_zones': zones,
            'demand_patterns': {
                'hourly': hourly,
                'weekly': weekly,
                'peak_analysis': peak
            },
            'high_value_segment': high_value,
            'revenue_analysis': revenue
        }
