import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from openai import AzureOpenAI
import logging


class FailureAnalysis:
    def __init__(self):
        self.client = AzureOpenAI(
            api_key="API_KEY",
            api_version="API_VERSION",
            azure_endpoint="API_ENDPOINT"
        )
        self.log = logging.getLogger(__name__)

    def load_data(self, file_path: str) -> pd.DataFrame:
        """Load and preprocess the Excel data"""
        try:
            df = pd.read_excel(file_path)
            return df
        except Exception as e:
            self.log.error(f"Error loading data: {str(e)}")
            raise

    def analyze_trends(self, df: pd.DataFrame) -> dict:
        """Analyze trends and create visualizations and get GPT interpretation"""
        analysis_results = {}
        try:
            # 1. Time-based failure analysis
            plt.figure(figsize=(12, 6))
            time_series = df.groupby('Order Date')['Failure Condition - Failure Component'].count()
            plt.plot(time_series.index, time_series.values)
            plt.title('Failure Trends Over Time')
            plt.savefig('failure_trends.png')

            # 2. Component failure heatmap
            plt.figure(figsize=(12, 8))
            failure_matrix = pd.crosstab(df['Failure Condition - Failure Component'],
                                         df['Fix Condition - Fix Component'])
            sns.heatmap(failure_matrix, annot=True)
            plt.title('Failure vs Fix Component Correlation')
            plt.savefig('failure_correlation.png')

            # 3. Top failure categories
            plt.figure(figsize=(10, 6))
            top_failures = df['Failure Condition - Failure Component'].value_counts().head(10)
            top_failures.plot(kind='bar')
            plt.title('Top 10 Failure Components')
            plt.savefig('top_failures.png')

            # Prepare data for LLM analysis
            trend_data = {
                'time_series_stats': {
                    'mean': time_series.mean(),
                    'max': time_series.max(),
                    'trend': 'increasing' if time_series.iloc[-1] > time_series.iloc[0] else 'decreasing'
                },
                'top_failures': top_failures.to_dict(),
                'correlation_summary': failure_matrix.to_dict()
            }

            # prompt
            prompt = f"""
            Analyze the following maintenance and failure data trends:

            1. Time Series Analysis:
            - Average failures per day: {trend_data['time_series_stats']['mean']:.2f}
            - Maximum failures in one day: {trend_data['time_series_stats']['max']}
            - Overall trend: {trend_data['time_series_stats']['trend']}

            2. Top 10 Failure Components:
            {pd.Series(trend_data['top_failures']).to_string()}

            3. Key correlations between failures and fixes:
            {pd.DataFrame(trend_data['correlation_summary']).head().to_string()}

            Please provide:
            1. Key patterns and trends observed
            2. Most critical failure components and their implications
            3. Relationships between failure types and fix solutions
            4. Recommendations for maintenance optimization
            """

            # Get GPT analysis
            gpt_analysis = self._get_completion(prompt)

            analysis_results['visualizations'] = ['failure_trends.png',
                                                  'failure_correlation.png',
                                                  'top_failures.png']
            analysis_results['gpt_analysis'] = gpt_analysis
            analysis_results['trend_data'] = trend_data

            return analysis_results

        except Exception as e:
            self.log.error(f"Error in trend analysis: {str(e)}")
            raise

    def identify_root_causes(self, df: pd.DataFrame) -> str:
        """Identify root causes using GPT-4"""
        try:
            # Prepare data summary
            summary = df.groupby(['Failure Condition - Failure Component',
                                  'Fix Condition - Fix Component']).size().reset_index()
            summary_text = summary.to_string()

            prompt = f"""
            Analyze the following failure and fix component data and identify key patterns and root causes:
            {summary_text}

            Please provide:
            1. Top recurring failure patterns
            2. Most effective fix conditions
            3. Recommendations for prevention
            """

            analysis = self._get_completion(prompt)
            return analysis

        except Exception as e:
            self.log.error(f"Error in root cause identification: {str(e)}")
            raise

    def generate_dataset_summary(self, df: pd.DataFrame) -> str:
        """Generate comprehensive dataset summary with trends and root causes"""
        try:
            # Basic dataset statistics
            basic_stats = {
                'total_records': len(df),
                'date_range': f"{df['Order Date'].min()} to {df['Order Date'].max()}",
                'unique_manufacturers': df['Manufacturer'].nunique(),
                'unique_models': df['Model'].nunique(),
                'total_failure_types': df['Failure Condition - Failure Component'].nunique()
            }

            # Calculate key metrics
            failure_counts = df['Failure Condition - Failure Component'].value_counts()
            fix_counts = df['Fix Condition - Fix Component'].value_counts()
            cause_counts = df['Cause_Category'].value_counts()

            # Prepare summary data
            summary_data = {
                'basic_stats': basic_stats,
                'top_failures': failure_counts.head(5).to_dict(),
                'top_fixes': fix_counts.head(5).to_dict(),
                'top_causes': cause_counts.head(5).to_dict()
            }

            # Create prompt for GPT summary analysis
            prompt = f"""
            Analyze the following maintenance dataset summary and provide clear insights:

            Dataset Overview:
            - Total Records: {basic_stats['total_records']}
            - Time Period: {basic_stats['date_range']}
            - Unique Manufacturers: {basic_stats['unique_manufacturers']}
            - Unique Models: {basic_stats['unique_models']}
            - Total Failure Types: {basic_stats['total_failure_types']}

            Top 5 Failure Conditions:
            {pd.Series(summary_data['top_failures']).to_string()}

            Top 5 Fix Components:
            {pd.Series(summary_data['top_fixes']).to_string()}

            Top 5 Root Causes:
            {pd.Series(summary_data['top_causes']).to_string()}

            Please provide a comprehensive summary including:
            1. Overview of the dataset scope and coverage
            2. Key patterns in failure conditions and their frequency
            3. Most common fix solutions and their effectiveness
            4. Root cause analysis and systemic issues
            5. Clear, actionable insights for maintenance optimization
            6. Trends that require immediate attention
            7. Recommendations for preventive maintenance

            Format the response with clear sections and bullet points for readability.
            """

            # Get GPT analysis
            summary_analysis = self._get_completion(prompt)

            # Combine with visualization analysis
            trend_analysis = self.analyze_trends(df)

            # Create comprehensive report
            final_report = f"""
            MAINTENANCE DATASET ANALYSIS REPORT
            ==================================

            DATASET OVERVIEW
            ---------------
            Total Records: {basic_stats['total_records']}
            Date Range: {basic_stats['date_range']}
            Manufacturers: {basic_stats['unique_manufacturers']}
            Models: {basic_stats['unique_models']}
            Failure Types: {basic_stats['total_failure_types']}

            DETAILED ANALYSIS
            ----------------
            {summary_analysis}

            TREND ANALYSIS
            -------------
            {trend_analysis['gpt_analysis']}

            VISUALIZATIONS
            -------------
            Generated visualizations have been saved:
            {', '.join(trend_analysis['visualizations'])}
            """

            # Save the report
            with open('maintenance_analysis_report.txt', 'w') as f:
                f.write(final_report)

            return final_report

        except Exception as e:
            self.log.error(f"Error generating dataset summary: {str(e)}")
            raise

    def save_analysis_to_txt(self, df: pd.DataFrame, output_file: str = "maintenance_analysis_report.txt"):
        """Save comprehensive analysis to a text file"""
        try:
            # Get analysis results
            trend_analysis = self.analyze_trends(df)
            summary_data = self.generate_dataset_summary(df)

            # Format the report content
            report_content = f"""
    =================================================================
                    MAINTENANCE ANALYSIS REPORT
                    Generated on: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}
    =================================================================

    1. DATASET OVERVIEW
    ------------------
    Total Records: {len(df)}
    Date Range: {df['Order Date'].min().strftime('%Y-%m-%d')} to {df['Order Date'].max().strftime('%Y-%m-%d')}
    Total Manufacturers: {df['Manufacturer'].nunique()}
    Total Models: {df['Model'].nunique()}

    2. FAILURE ANALYSIS
    ------------------
    Top 10 Failure Components:
    {df['Failure Condition - Failure Component'].value_counts().head(10).to_string()}

    3. FIX SOLUTION ANALYSIS
    -----------------------
    Most Common Fix Components:
    {df['Fix Condition - Fix Component'].value_counts().head(10).to_string()}

    4. TREND ANALYSIS
    ----------------
    {trend_analysis['gpt_analysis']}

    5. ROOT CAUSE SUMMARY
    -------------------
    Top Cause Categories:
    {df['Cause_Category'].value_counts().to_string()}

    6. DETAILED INSIGHTS
    -------------------
    {summary_data}

    7. VISUALIZATION REFERENCES
    -------------------------
    The following visualization files have been generated:
    {chr(10).join(f"- {viz}" for viz in trend_analysis['visualizations'])}

    Note:-
    Please Ignore "Not Mentioned - Not Mentioned" in every analysis.

    =================================================================
                        END OF REPORT
    =================================================================

    """
            return f"Analysis saved to {output_file}"

        except Exception as e:
            self.log.error(f"Error saving analysis to file: {str(e)}")
            raise

    def _get_completion(self, prompt: str) -> str:
        """Get completion from Azure OpenAI"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4.1",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a failure analysis expert specializing in identifying patterns and root causes in maintenance data."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            self.log.error(f"Error in GPT-4 analysis: {str(e)}")
            raise

    def generate_report(self, trend_analysis: dict, root_cause_analysis: str) -> str:
        """Generate comprehensive report"""
        try:
            prompt = f"""
            Create a detailed report based on the following analyses:

            Trend Analysis Visualizations: {trend_analysis['visualizations']}
            Root Cause Analysis: {root_cause_analysis}

            Please provide:
            1. Executive summary
            2. Key findings
            3. Recommendations
            """

            report = self._get_completion(prompt)
            return report

        except Exception as e:
            self.log.error(f"Error generating report: {str(e)}")
            raise


