"""
Assignment 8 - Part 1: Data Ingestion & Cleaning (OOP)
Author: Keerthivasan
Purpose: Clean and prepare NYC Yellow Taxi trip data for analytics
Strategy: Process files individually to avoid memory issues, then merge
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os
import warnings
warnings.filterwarnings('ignore')

class MobilityDataAnalyzer:
    """
    OOP class for cleaning and analyzing NYC Yellow Taxi trip data.
    Handles large datasets efficiently by processing files individually.
    """
    
    def __init__(self, data_folder, output_folder=None):
        """Initialize with data folder path"""
        self.data_folder = data_folder
        self.output_folder = output_folder or data_folder
        self.files = [
            "yellow_tripdata_2015-01.csv",
            "yellow_tripdata_2016-01.csv",
            "yellow_tripdata_2016-02.csv",
            "yellow_tripdata_2016-03.csv"
        ]
        self.cleaned_files = []
        self.cleaning_stats = {}
        
        print("="*80)
        print("NYC YELLOW TAXI DATA - CLEANING PIPELINE")
        print("="*80)
        print(f"Data folder: {self.data_folder}")
        print(f"Output folder: {self.output_folder}")
        print(f"Files to process: {len(self.files)}")
        print("="*80 + "\n")
    
    def load_data(self, filepath, chunksize=None):
        """
        Load CSV data efficiently.
        Uses only essential columns to reduce memory usage.
        """
        print(f"\nLoading: {os.path.basename(filepath)}")
        
        # First, check what columns are available
        sample = pd.read_csv(filepath, nrows=5)
        available_columns = sample.columns.tolist()
        
        # Define essential columns (keep most, remove only extremely irrelevant)
        # Based on analysis, most columns are relevant for taxi trip analysis
        # Only remove columns that are truly unnecessary
        columns_to_remove = []  # Keep all for now unless extremely irrelevant found
        
        essential_columns = [col for col in available_columns if col not in columns_to_remove]
        
        print(f"  Loading {len(essential_columns)} columns...")
        
        try:
            if chunksize:
                df = pd.read_csv(filepath, usecols=essential_columns, chunksize=chunksize, low_memory=False)
            else:
                df = pd.read_csv(filepath, usecols=essential_columns, low_memory=False)
            
            print(f"  ✓ Loaded successfully")
            return df, available_columns
        except Exception as e:
            print(f"  ✗ Error loading file: {str(e)}")
            return None, None
    
    def clean_data(self, df, filename):
        """
        Clean data based on analysis findings:
        - Handle missing values
        - Fix data types
        - Remove invalid records
        - Handle outliers
        """
        print(f"\n  Cleaning {filename}...")
        initial_rows = len(df)
        
        # Store cleaning statistics
        stats = {
            'initial_rows': initial_rows,
            'filename': filename
        }
        
        # Step 1: Convert datetime columns
        print("    → Converting datetime columns...")
        datetime_cols = [col for col in df.columns if 'pickup' in col.lower() or 'dropoff' in col.lower()]
        for col in datetime_cols:
            try:
                df[col] = pd.to_datetime(df[col], errors='coerce')
            except:
                print(f"      ⚠ Could not convert {col} to datetime")
        
        # Count rows with invalid datetimes
        invalid_datetime = df[datetime_cols].isnull().any(axis=1).sum()
        stats['invalid_datetime'] = invalid_datetime
        
        # Step 2: Convert numeric columns
        print("    → Converting numeric columns...")
        numeric_cols = []
        for col in df.columns:
            if any(keyword in col.lower() for keyword in ['amount', 'fare', 'tip', 'toll', 'surcharge', 'distance', 'passenger']):
                try:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                    numeric_cols.append(col)
                except:
                    pass
        
        # Step 3: Handle passenger count
        print("    → Handling passenger count...")
        passenger_col = [col for col in df.columns if 'passenger' in col.lower()]
        if passenger_col:
            passenger_col = passenger_col[0]
            missing_passengers = df[passenger_col].isnull().sum()
            
            # Fill missing passenger counts with mode (most common value)
            if missing_passengers > 0:
                mode_passengers = df[passenger_col].mode()[0] if len(df[passenger_col].mode()) > 0 else 1
                df[passenger_col].fillna(mode_passengers, inplace=True)
            
            # Remove invalid passenger counts (negative or too high)
            invalid_passengers = ((df[passenger_col] < 0) | (df[passenger_col] > 9)).sum()
            df = df[(df[passenger_col] >= 0) & (df[passenger_col] <= 9)]
            
            stats['missing_passengers_filled'] = missing_passengers
            stats['invalid_passengers_removed'] = invalid_passengers
        
        # Step 4: Handle trip distance
        print("    → Handling trip distance...")
        distance_col = [col for col in df.columns if 'distance' in col.lower()]
        if distance_col:
            distance_col = distance_col[0]
            
            # Remove zero or negative distances
            zero_distance = (df[distance_col] == 0).sum()
            negative_distance = (df[distance_col] < 0).sum()
            df = df[df[distance_col] > 0]
            
            # Remove extreme outliers (>200 miles - unrealistic for NYC taxi)
            extreme_distance = (df[distance_col] > 200).sum()
            df = df[df[distance_col] <= 200]
            
            stats['zero_distance_removed'] = zero_distance
            stats['negative_distance_removed'] = negative_distance
            stats['extreme_distance_removed'] = extreme_distance
        
        # Step 5: Handle fare amounts
        print("    → Handling fare amounts...")
        fare_cols = [col for col in df.columns if 'fare' in col.lower() or 'amount' in col.lower()]
        
        # Remove rows with negative fares (likely errors)
        for col in fare_cols:
            if col in df.columns:
                negative_count = (df[col] < 0).sum()
                if negative_count > 0:
                    df = df[df[col] >= 0]
                    stats[f'negative_{col}_removed'] = negative_count
        
        # Remove extreme fare outliers (>$1000 - unrealistic for NYC taxi)
        total_amount_col = [col for col in df.columns if 'total' in col.lower() and 'amount' in col.lower()]
        if total_amount_col:
            total_amount_col = total_amount_col[0]
            extreme_fare = (df[total_amount_col] > 1000).sum()
            df = df[df[total_amount_col] <= 1000]
            stats['extreme_fare_removed'] = extreme_fare
        
        # Step 6: Validate datetime relationships
        print("    → Validating datetime relationships...")
        pickup_cols = [col for col in df.columns if 'pickup' in col.lower() and 'datetime' in col.lower()]
        dropoff_cols = [col for col in df.columns if 'dropoff' in col.lower() and 'datetime' in col.lower()]
        
        if pickup_cols and dropoff_cols:
            pickup_col = pickup_cols[0]
            dropoff_col = dropoff_cols[0]
            
            # Remove rows where dropoff is before pickup
            invalid_order = (df[dropoff_col] <= df[pickup_col]).sum()
            df = df[df[dropoff_col] > df[pickup_col]]
            stats['invalid_datetime_order'] = invalid_order
        
        # Step 7: Remove duplicates
        print("    → Removing duplicates...")
        duplicates = df.duplicated().sum()
        df = df.drop_duplicates()
        stats['duplicates_removed'] = duplicates
        
        # Step 8: Remove rows with critical missing values
        print("    → Removing rows with critical missing values...")
        critical_cols = datetime_cols + [col for col in numeric_cols if 'amount' in col.lower() or 'distance' in col.lower()]
        critical_cols = [col for col in critical_cols if col in df.columns]
        
        before_drop = len(df)
        df = df.dropna(subset=critical_cols)
        critical_missing = before_drop - len(df)
        stats['critical_missing_removed'] = critical_missing
        
        # Final statistics
        stats['final_rows'] = len(df)
        stats['rows_removed'] = initial_rows - len(df)
        stats['retention_rate'] = f"{(len(df) / initial_rows) * 100:.2f}%"
        
        print(f"    ✓ Cleaning complete: {initial_rows:,} → {len(df):,} rows ({stats['retention_rate']} retained)")
        
        return df, stats
    
    def feature_engineering(self, df):
        """
        Create derived features for analysis:
        - Hour of day
        - Day of week
        - Month
        - Quarter
        """
        print("    → Engineering features...")
        
        # Find pickup datetime column
        pickup_cols = [col for col in df.columns if 'pickup' in col.lower() and 'datetime' in col.lower()]
        if not pickup_cols:
            print("      ⚠ No pickup datetime column found, skipping feature engineering")
            return df
        
        pickup_col = pickup_cols[0]
        
        try:
            # Ensure datetime type
            df[pickup_col] = pd.to_datetime(df[pickup_col], errors='coerce')
            
            # Extract only the requested features
            df['pickup_hour'] = df[pickup_col].dt.hour
            df['pickup_day_of_week'] = df[pickup_col].dt.dayofweek  # 0=Monday, 6=Sunday
            df['pickup_month'] = df[pickup_col].dt.month
            df['pickup_quarter'] = df[pickup_col].dt.quarter
            
            print(f"      ✓ Created 4 new features")
            
        except Exception as e:
            print(f"      ⚠ Error in feature engineering: {str(e)}")
        
        return df
    
    def process_single_file(self, filename):
        """
        Process one file: load → clean → engineer features → save
        """
        print(f"\n{'='*80}")
        print(f"PROCESSING: {filename}")
        print('='*80)
        
        filepath = os.path.join(self.data_folder, filename)
        
        # Load data
        df, columns = self.load_data(filepath)
        if df is None:
            return None
        
        print(f"  Initial shape: {df.shape}")
        
        # Clean data
        df, stats = self.clean_data(df, filename)
        self.cleaning_stats[filename] = stats
        
        # Feature engineering
        df = self.feature_engineering(df)
        
        print(f"  Final shape: {df.shape}")
        
        # Save cleaned file temporarily
        temp_filename = f"cleaned_{filename}"
        temp_filepath = os.path.join(self.output_folder, temp_filename)
        
        print(f"  Saving temporary cleaned file...")
        df.to_csv(temp_filepath, index=False)
        print(f"  ✓ Saved to: {temp_filename}")
        
        self.cleaned_files.append(temp_filepath)
        
        # Clear memory
        del df
        
        return temp_filepath
    
    def merge_cleaned_files(self):
        """
        Merge all cleaned files efficiently using chunked approach
        """
        print(f"\n{'='*80}")
        print("MERGING CLEANED FILES")
        print('='*80)
        
        if len(self.cleaned_files) == 0:
            print("❌ No cleaned files to merge!")
            return None
        
        print(f"Merging {len(self.cleaned_files)} files...")
        
        # Read and merge in chunks to manage memory
        merged_df = None
        
        for i, filepath in enumerate(self.cleaned_files):
            print(f"\n  Reading file {i+1}/{len(self.cleaned_files)}: {os.path.basename(filepath)}")
            
            # Read in chunks
            chunk_size = 100000  # 100K rows at a time
            chunks = []
            
            for chunk in pd.read_csv(filepath, chunksize=chunk_size, low_memory=False):
                chunks.append(chunk)
            
            df = pd.concat(chunks, ignore_index=True)
            print(f"    Loaded: {len(df):,} rows")
            
            if merged_df is None:
                merged_df = df
            else:
                merged_df = pd.concat([merged_df, df], ignore_index=True)
            
            print(f"    Merged total: {len(merged_df):,} rows")
            
            # Clear memory
            del df
            del chunks
        
        print(f"\n  ✓ Final merged dataset: {merged_df.shape}")
        print(f"    Rows: {len(merged_df):,}")
        print(f"    Columns: {len(merged_df.columns)}")
        
        return merged_df
    
    def export_clean_data(self, df, base_filename="nyc_taxi_cleaned"):
        """
        Export cleaned data in both CSV and Parquet formats
        """
        print(f"\n{'='*80}")
        print("EXPORTING CLEANED DATA")
        print('='*80)
        
        if df is None:
            print("❌ No data to export!")
            return
        
        # Generate output filenames with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        csv_filename = f"{base_filename}_{timestamp}.csv"
        parquet_filename = f"{base_filename}_{timestamp}.parquet"
        
        csv_filepath = os.path.join(self.output_folder, csv_filename)
        parquet_filepath = os.path.join(self.output_folder, parquet_filename)
        
        # Export CSV
        print(f"\nExporting CSV...")
        print(f"  File: {csv_filename}")
        df.to_csv(csv_filepath, index=False)
        csv_size = os.path.getsize(csv_filepath) / (1024 * 1024)  # MB
        print(f"  ✓ Saved: {csv_size:.2f} MB")
        
        # Export Parquet
        print(f"\nExporting Parquet...")
        print(f"  File: {parquet_filename}")
        df.to_parquet(parquet_filepath, index=False, compression='snappy')
        parquet_size = os.path.getsize(parquet_filepath) / (1024 * 1024)  # MB
        print(f"  ✓ Saved: {parquet_size:.2f} MB")
        
        # Size comparison
        compression_ratio = (1 - parquet_size / csv_size) * 100
        print(f"\n  Compression: Parquet is {compression_ratio:.1f}% smaller than CSV")
        
        return csv_filepath, parquet_filepath
    
    def generate_cleaning_report(self):
        """
        Generate summary report of cleaning operations
        """
        print(f"\n{'='*80}")
        print("CLEANING SUMMARY REPORT")
        print('='*80)
        
        report_file = os.path.join(self.output_folder, "cleaning_report.txt")
        
        with open(report_file, 'w') as f:
            f.write("NYC YELLOW TAXI DATA - CLEANING REPORT\n")
            f.write("="*80 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("="*80 + "\n\n")
            
            total_initial = 0
            total_final = 0
            
            for filename, stats in self.cleaning_stats.items():
                f.write(f"\nFile: {filename}\n")
                f.write("-"*80 + "\n")
                
                for key, value in stats.items():
                    f.write(f"  {key}: {value}\n")
                
                total_initial += stats['initial_rows']
                total_final += stats['final_rows']
            
            f.write("\n" + "="*80 + "\n")
            f.write("OVERALL SUMMARY\n")
            f.write("="*80 + "\n")
            f.write(f"Total initial rows: {total_initial:,}\n")
            f.write(f"Total final rows: {total_final:,}\n")
            f.write(f"Total rows removed: {total_initial - total_final:,}\n")
            f.write(f"Overall retention rate: {(total_final / total_initial) * 100:.2f}%\n")
        
        print(f"\n✓ Cleaning report saved to: cleaning_report.txt")
        
        # Also print to console
        print("\nOVERALL STATISTICS:")
        print(f"  Files processed: {len(self.cleaning_stats)}")
        print(f"  Total initial rows: {total_initial:,}")
        print(f"  Total final rows: {total_final:,}")
        print(f"  Total rows removed: {total_initial - total_final:,}")
        print(f"  Overall retention rate: {(total_final / total_initial) * 100:.2f}%")
    
    def run_pipeline(self):
        """
        Execute the complete data cleaning pipeline
        """
        start_time = datetime.now()
        
        print("\nSTARTING DATA CLEANING PIPELINE...")
        print("="*80 + "\n")
        
        # Step 1: Process each file individually
        for filename in self.files:
            try:
                self.process_single_file(filename)
            except Exception as e:
                print(f"❌ Error processing {filename}: {str(e)}")
                continue
        
        # Step 2: Merge all cleaned files
        try:
            merged_df = self.merge_cleaned_files()
        except Exception as e:
            print(f"❌ Error merging files: {str(e)}")
            return
        
        # Step 3: Export final cleaned dataset
        try:
            csv_path, parquet_path = self.export_clean_data(merged_df)
        except Exception as e:
            print(f"❌ Error exporting data: {str(e)}")
            return
        
        # Step 4: Generate cleaning report
        self.generate_cleaning_report()
        
        # Step 5: Clean up temporary files
        print(f"\n{'='*80}")
        print("CLEANING UP TEMPORARY FILES")
        print('='*80)
        
        for temp_file in self.cleaned_files:
            try:
                os.remove(temp_file)
                print(f"  ✓ Removed: {os.path.basename(temp_file)}")
            except:
                print(f"  ⚠ Could not remove: {os.path.basename(temp_file)}")
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        print(f"\n{'='*80}")
        print("PIPELINE COMPLETE!")
        print('='*80)
        print(f"Total execution time: {duration:.2f} seconds ({duration/60:.2f} minutes)")
        print(f"\nOutput files:")
        print(f"  CSV: {csv_path}")
        print(f"  Parquet: {parquet_path}")
        print(f"  Report: {os.path.join(self.output_folder, 'cleaning_report.txt')}")
        print("="*80)


def main():
    """
    Main execution function
    """
    # Define paths
    data_folder = r"C:\Users\Keerthivasan\Desktop\Blend\final_assessment"
    
    # Initialize analyzer
    analyzer = MobilityDataAnalyzer(data_folder)
    
    # Run the complete pipeline
    analyzer.run_pipeline()


if __name__ == "__main__":
    main()
