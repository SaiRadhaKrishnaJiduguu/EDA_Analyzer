from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
from typing import List
import pandas as pd
import tempfile
import os
from services.llm_helper import FailureAnalysis

router = APIRouter()
analyzer = FailureAnalysis()


@router.post("/",
             response_model=dict,
             summary="Analyze Trend Analysis & Root Cause Identification",
             tags=["EDA Analyzer"],
             description="""
                            This API analyzes maintenance and failure data from uploaded datasets to identify trends and root causes for equipment failures. The analysis includes the following components:

                            Trend Analysis:
                            Visualizations:
                            A line chart showcasing failure trends over time to highlight periods of increased failure rates.
                            A heatmap illustrating the correlation between different failure conditions and their corresponding fix components.
                            A bar chart presenting the top failure categories to identify the most frequent issues encountered in the dataset.

                            Interpretations:
                            The trend analysis highlights key periods of operational stress where failures increase,
                            indicating potential seasonal issues.
                            The heatmap reveals systemic relationships between failures and fixes, guiding maintenance strategies.
                            The top failure categories inform priorities for resource allocation and technician training.

                            Root Cause Identification:
                            The analysis examines recurring failure patterns to identify the most common failure types.
                            It assesses the effectiveness of fix conditions to determine which solutions yield the best results in 
                            preventing recurrence.
                            Recommendations will be provided for optimizing maintenance practices and addressing systemic issues contributing to 
                            frequent failures.
                            The API produces a detailed analysis report, summarizing findings and 
                            offering actionable insights for improving maintenance efficiency and equipment reliability.
.
                              """
             )
async def upload_file(file: UploadFile = File(...)):
    """
    Upload Excel file for analysis
    Returns analysis results and file paths
    """
    try:
        # Validate file type
        if not file.filename.endswith('.xlsx'):
            raise HTTPException(400, "Only Excel (.xlsx) files are accepted")

        # Create temp file to store upload
        with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name

        # Load and analyze data
        df = analyzer.load_data(tmp_path)
        trend_analysis = analyzer.analyze_trends(df)
        root_cause_analysis = analyzer.identify_root_causes(df)
        result = analyzer.save_analysis_to_txt(df)

        # Generate and save report
        report_path = "failure_analysis_report.txt"
        with open(report_path, "w") as f:
            f.write(analyzer.generate_report(trend_analysis, root_cause_analysis))

        return {
            "message": "Analysis complete",
            "files": {
                "report": report_path,
                "result": result,
                "visualizations": trend_analysis['visualizations']
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        # Cleanup temp file
        if 'tmp_path' in locals():
            os.unlink(tmp_path)


@router.get("/download/{file_name}")
async def download_file(file_name: str):
    """
    Download analysis results file
    """
    try:
        if not os.path.exists(file_name):
            raise HTTPException(404, "File not found")

        return FileResponse(
            path=file_name,
            filename=file_name,
            media_type='application/octet-stream'
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

