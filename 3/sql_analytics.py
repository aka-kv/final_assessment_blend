"""
Analytical SQL Layer using SQLite3
NYC Yellow Taxi Data - Business Analytics
"""

import pandas as pd
import sqlite3
from datetime import datetime
import os

class TaxiSQLAnalytics:
    def __init__(self, db_path='taxi_analytics.db'):
        """Initialize SQLite connection"""
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        
    def connect(self):
        """Create database connection"""
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        print(f"✓ Connected to SQLite database: {self.db_path}")
        
    def load_data_to_sqlite(self, csv_path):
        """Load cleaned data into SQLite"""
        print("\n" + "="*70)
        print("LOADING DATA INTO SQLITE")
        print("="*70)
        
        # Read cleaned CSV
        print(f"Reading CSV: {csv_path}")
        df = pd.read_csv(csv_path, low_memory=False)
        print(f"✓ Loaded {len(df):,} rows")
        
        # Create table from dataframe
        table_name = 'taxi_trips'
        df.to_sql(table_name, self.conn, if_exists='replace', index=False)
        print(f"✓ Created table: {table_name}")
        
        # Verify data
        self.cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = self.cursor.fetchone()[0]
        print(f"✓ Verified {count:,} records in database")
        
        return table_name
    
    def execute_query(self, query_name, sql_query, export_csv=True):
        """Execute SQL query and display results"""
        print("\n" + "="*70)
        print(f"QUERY: {query_name}")
        print("="*70)
        print(f"\nSQL Query:\n{sql_query}\n")
        
        # Execute query
        df_result = pd.read_sql_query(sql_query, self.conn)
        
        # Display results
        print(f"Results ({len(df_result)} rows):")
        print("-"*70)
        print(df_result.to_string(index=False))
        print("-"*70)
        
        # Export to CSV
        if export_csv:
            filename = f"query_result_{query_name.replace(' ', '_').lower()}.csv"
            df_result.to_csv(filename, index=False)
            print(f"✓ Exported to: {filename}")
        
        return df_result
    
    def run_all_queries(self):
        """Execute all analytical queries"""
        
        # Query 1: Peak Demand Hours using GROUP BY
        query1 = """
        SELECT 
            pickup_hour AS Hour,
            COUNT(*) AS Total_Trips,
            ROUND(AVG(total_amount), 2) AS Avg_Revenue,
            ROUND(SUM(total_amount), 2) AS Total_Revenue
        FROM taxi_trips
        GROUP BY pickup_hour
        ORDER BY Total_Trips DESC
        """
        self.execute_query("Peak Demand Hours", query1)
        
        # Query 2: Revenue by Pickup Zone (using RatecodeID as proxy)
        query2 = """
        SELECT 
            RatecodeID AS Zone_Code,
            COUNT(*) AS Trip_Count,
            ROUND(AVG(fare_amount), 2) AS Avg_Fare,
            ROUND(SUM(total_amount), 2) AS Total_Revenue,
            ROUND(AVG(trip_distance), 2) AS Avg_Distance
        FROM taxi_trips
        WHERE RatecodeID IS NOT NULL
        GROUP BY RatecodeID
        ORDER BY Total_Revenue DESC
        """
        self.execute_query("Revenue by Pickup Zone", query2)
        
        # Query 3: Top 10 Highest Revenue Days
        query3 = """
        SELECT 
            DATE(tpep_pickup_datetime) AS Trip_Date,
            COUNT(*) AS Total_Trips,
            ROUND(SUM(total_amount), 2) AS Total_Revenue,
            ROUND(AVG(total_amount), 2) AS Avg_Revenue_Per_Trip,
            ROUND(SUM(trip_distance), 2) AS Total_Distance
        FROM taxi_trips
        GROUP BY Trip_Date
        ORDER BY Total_Revenue DESC
        LIMIT 10
        """
        self.execute_query("Top 10 Highest Revenue Days", query3)
        
        # Query 4: Average Fare by Weekday
        query4 = """
        SELECT 
            pickup_day_of_week AS Weekday,
            CASE pickup_day_of_week
                WHEN 0 THEN 'Monday'
                WHEN 1 THEN 'Tuesday'
                WHEN 2 THEN 'Wednesday'
                WHEN 3 THEN 'Thursday'
                WHEN 4 THEN 'Friday'
                WHEN 5 THEN 'Saturday'
                WHEN 6 THEN 'Sunday'
            END AS Day_Name,
            COUNT(*) AS Trip_Count,
            ROUND(AVG(fare_amount), 2) AS Avg_Fare,
            ROUND(AVG(tip_amount), 2) AS Avg_Tip,
            ROUND(AVG(total_amount), 2) AS Avg_Total
        FROM taxi_trips
        GROUP BY pickup_day_of_week
        ORDER BY pickup_day_of_week
        """
        self.execute_query("Average Fare by Weekday", query4)
        
        # Query 5: Monthly Growth using Window Functions
        query5 = """
        WITH monthly_stats AS (
            SELECT 
                pickup_month AS Month,
                COUNT(*) AS Total_Trips,
                ROUND(SUM(total_amount), 2) AS Total_Revenue
            FROM taxi_trips
            GROUP BY pickup_month
        )
        SELECT 
            Month,
            Total_Trips,
            Total_Revenue,
            LAG(Total_Revenue) OVER (ORDER BY Month) AS Previous_Month_Revenue,
            ROUND(
                ((Total_Revenue - LAG(Total_Revenue) OVER (ORDER BY Month)) 
                / LAG(Total_Revenue) OVER (ORDER BY Month)) * 100, 
                2
            ) AS Revenue_Growth_Percent
        FROM monthly_stats
        ORDER BY Month
        """
        self.execute_query("Monthly Growth (Window Functions)", query5)
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            print("\n" + "="*70)
            print("✓ Database connection closed")
            print("="*70)


def main():
    """Main execution function"""
    print("\n" + "="*70)
    print("NYC TAXI DATA - ANALYTICAL SQL LAYER")
    print("Business Intelligence Queries using SQLite3")
    print("="*70)
    
    # Initialize analytics
    analytics = TaxiSQLAnalytics(db_path='taxi_analytics.db')
    analytics.connect()
    
    # Load data
    csv_path = r"C:\Users\Keerthivasan\Desktop\Blend\final_assessment\cleaned_yellow_tripdata_2015-01.csv"
    analytics.load_data_to_sqlite(csv_path)
    
    # Run all queries
    analytics.run_all_queries()
    
    # Close connection
    analytics.close()
    
    print("\n" + "="*70)
    print("ANALYTICS COMPLETE!")
    print("="*70)
    print("\nAll query results have been:")
    print("  ✓ Displayed in console (ready for screenshots)")
    print("  ✓ Exported to CSV files")
    print("\nNext Steps:")
    print("  1. Scroll up to capture screenshots of each query result")
    print("  2. Check CSV files for detailed data")
    print("  3. Database file: taxi_analytics.db")
    print("="*70)


if __name__ == "__main__":
    main()
