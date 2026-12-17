import logging
import os

import streamlit as st
import pandas as pd
from io import BytesIO
from modules.finance.metrics import calculate_financial_metrics
from core.ai_client import chat_with_local_ai
from core.security import read_uploaded_csv, read_uploaded_excel, read_uploaded_dataframe, read_uploaded_pdf
from modules.ai_bridge.prompt_builder import build_ai_prompt
from modules.ai_bridge.report_validator import validate_ai_report

# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Operations Intelligence Studio",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

logger = logging.getLogger(__name__)
try:
    LOCAL_AI_ENABLED = str(
        st.secrets.get("LOCAL_AI_ENABLED", os.getenv("LOCAL_AI_ENABLED", "true"))
    ).strip().lower() in {"1", "true", "yes", "on"}
except Exception:
    LOCAL_AI_ENABLED = os.getenv("LOCAL_AI_ENABLED", "true").strip().lower() in {"1", "true", "yes", "on"}


# ==========================================
# 2. CUSTOM STYLING
# ==========================================

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 3rem;
            max-width: 1400px;
        }
        .hero {
            padding: 2.2rem;
            border: 1px solid rgba(128, 128, 128, 0.25);
            border-radius: 20px;
            margin-bottom: 1.5rem;
            background: linear-gradient(120deg, rgba(49, 91, 160, 0.16), rgba(30, 160, 140, 0.08));
        }
        .hero-label {
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 2px;
            text-transform: uppercase;
            opacity: 0.75;
        }
        .hero h1 {
            margin-top: 0.7rem;
            margin-bottom: 0.6rem;
            font-size: clamp(2rem, 4vw, 3rem);
            font-weight: 750;
        }
        .hero-description {
            font-size: 1.05rem;
            max-width: 760px;
            opacity: 0.82;
            line-height: 1.6;
        }
        .section-heading {
            font-size: 1.35rem;
            font-weight: 700;
            margin-top: 1.2rem;
            margin-bottom: 0.3rem;
        }
        div[data-testid="stMetric"] {
            padding: 1rem;
            border: 1px solid rgba(128, 128, 128, 0.22);
            border-radius: 14px;
            background: rgba(128, 128, 128, 0.045);
        }
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 15px;
        }
        .muted {
            opacity: 0.72;
        }
    </style>
    """,
    unsafe_allow_html=True
)

def render_financial_analysis(data, button_key):

    st.divider()

    st.subheader("Financial Intelligence Engine")

    if st.button(
        "Calculate Financial Metrics",
        key=button_key
    ):

        try:

            result = calculate_financial_metrics(data)
            # STORE FINANCIAL RESULTS FOR AI ANALYSIS

            st.session_state["financial_analysis_result"] = result.copy()

            st.session_state["financial_analysis_source"] = (
                "CSV"
                if button_key == "calculate_csv_metrics"
                else "Excel"
            )
            latest = result.iloc[-1]

            st.success("Financial calculations completed!")

            st.subheader(
                f"Financial Performance: {latest['period']}"
            )

            st.caption(
                "KPI cards display figures from the last row "
                "of the uploaded dataset."
            )

            # ROW 1: FINANCIAL PERFORMANCE

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Revenue",
                f"₹{latest['revenue']:,.0f}"
            )

            col2.metric(
                "Gross Profit",
                f"{latest['gross_profit']:,.0f}"
            )

            col3.metric(
                "Operating Profit",
                f"{latest['operating_profit']:,.0f}"
            )

            col4.metric(
                "Net Profit",
                f"{latest['net_profit']:,.0f}"
            )

            # ROW 2: PROFITABILITY

            st.divider()

            st.subheader("Profitability Indicators")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Gross Margin",
                f"{latest['gross_margin_pct']:.2f}%"
            )

            col2.metric(
                "Operating Margin",
                f"{latest['operating_margin_pct']:.2f}%"
            )

            col3.metric(
                "Net Margin",
                f"{latest['net_margin_pct']:.2f}%"
            )

            growth = latest["revenue_growth_pct"]

            growth_display = (
                "N/A"
                if pd.isna(growth)
                else f"{growth:.2f}%"
            )

            col4.metric(
                "Revenue Growth",
                growth_display
            )

            # FINANCIAL TABLE

            st.divider()

            st.subheader("Period-wise Financial Analysis")

            display_columns = [
                "period",
                "revenue",
                "gross_profit",
                "operating_profit",
                "profit_before_tax",
                "net_profit",
                "gross_margin_pct",
                "operating_margin_pct",
                "net_margin_pct",
                "revenue_growth_pct"
            ]

            st.dataframe(
                result[display_columns].round(2),
                width="stretch"
            )

            # FINANCIAL PERFORMANCE CHARTS

            st.divider()

            st.subheader("Financial Performance Trends")

            chart_col1, chart_col2 = st.columns(2)

            # REVENUE TREND

            with chart_col1:

                st.subheader("Revenue Trend")

                revenue_chart = result.set_index("period")[
                    ["revenue"]
                ]

                st.line_chart(revenue_chart)

            # PROFITABILITY TREND

            with chart_col2:

                st.subheader("Profitability Trend")

                profit_chart = result.set_index("period")[
                    [
                        "gross_profit",
                        "operating_profit",
                        "net_profit"
                    ]
                ]

                st.line_chart(profit_chart)

            # PROFIT MARGIN TREND

            st.subheader("Profit Margin Trends")

            margin_chart = result.set_index("period")[
                [
                    "gross_margin_pct",
                    "operating_margin_pct",
                    "net_margin_pct"
                ]
            ]

            st.line_chart(margin_chart)
            # EXCEL FINANCIAL REPORT EXPORT

            st.divider()

            st.subheader("Download Financial Report")

            summary_data = {
                "Period": [latest["period"]] * 8,

                "Metric": [
                    "Revenue",
                    "Gross Profit",
                    "Operating Profit",
                    "Profit Before Tax",
                    "Net Profit",
                    "Gross Margin (%)",
                    "Operating Margin (%)",
                    "Net Margin (%)"
                ],

                "Value": [
                    latest["revenue"],
                    latest["gross_profit"],
                    latest["operating_profit"],
                    latest["profit_before_tax"],
                    latest["net_profit"],
                    latest["gross_margin_pct"],
                    latest["operating_margin_pct"],
                    latest["net_margin_pct"]
                ]
            }

            summary_df = pd.DataFrame(summary_data)

            excel_buffer = BytesIO()

            with pd.ExcelWriter(
                excel_buffer,
                engine="openpyxl"
            ) as writer:

                summary_df.to_excel(
                    writer,
                    sheet_name="KPI Summary",
                    index=False
                )

                result.round(2).to_excel(
                    writer,
                    sheet_name="Financial Analysis",
                    index=False
                )

            st.download_button(
                label="Download Financial Report",
                data=excel_buffer.getvalue(),
                file_name="financial_analysis_report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=f"download_{button_key}",
                on_click="ignore"
            )
        except (ValueError, KeyError):
            logging.exception("Financial analysis failed")
            st.error("Financial analysis could not be completed. Please check the uploaded data and try again.")
# ==========================================
# 3. SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("🧠 AI Operations Studio")

st.sidebar.caption(
    "Business Intelligence & Workflow Assistance"
)

st.sidebar.divider()

page = st.sidebar.radio(
    "WORKSPACES",
    [
        "Overview",
        "Financial Research",
        "Business Development",
        "Customer Support",
        "AI Integration Bridge"
    ]
)

st.sidebar.divider()

st.sidebar.success("All Workspaces Completed")

st.sidebar.caption(
    "Portfolio Build | Version 1.0"
)


# ==========================================
# 4. MAIN DASHBOARD
# ==========================================

if page == "Overview":

    st.markdown(
        """
        <div class="hero">
            <div class="hero-label">AI-powered business intelligence</div>
            <h1>AI Operations Intelligence Studio</h1>
            <div class="hero-description">
                Turn business and financial data into structured insights
                with practical analytics and AI-assisted reporting.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-heading">Platform at a Glance</div>',
        unsafe_allow_html=True
    )
    st.caption("A unified workspace for analysis, decision support and reporting.")

    col1, col2, col3 = st.columns(3)
    col1.metric("Business Modules", "3")
    col2.metric("Completed Workspaces", "4 / 4")
    col3.metric("AI Assistance", "Local + Prompt")

    st.divider()

    st.markdown(
        '<div class="section-heading">Explore Workspaces</div>',
        unsafe_allow_html=True
    )
    st.caption("Choose a workspace from the sidebar to get started.")

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.subheader("?? Financial Research")
            st.write(
                "Analyze financial documents and spreadsheets, "
                "calculate key performance indicators and prepare reports."
            )
            st.success("Completed")

        with st.container(border=True):
            st.subheader("?? Business Development")
            st.write(
                "Evaluate business leads with BANT-based scoring, "
                "priorities and structured recommendations."
            )
            st.success("Completed")

    with col2:
        with st.container(border=True):
            st.subheader("?? Customer Support")
            st.write(
                "Classify customer queries, identify sentiment "
                "and organize support priorities."
            )
            st.success("Completed")

        with st.container(border=True):
            st.subheader("?? AI Integration Bridge")
            st.write(
                "Use local Qwen3 for AI analysis or create "
                "copy-ready prompts for ChatGPT and Claude."
            )
            st.success("Completed")

    st.divider()
    st.caption(
        "Python handles calculations; AI assists with interpretation "
        "and reporting."
    )

elif page == "Financial Research":

    st.title("📊 Financial Research Intelligence")

    st.write(
        "Upload financial documents to begin "
        "extracting and analyzing business information."
    )

    st.info(
        "Supported formats: PDF, CSV and XLSX. "
        "Files are processed in memory and are not "
        "saved to the project folders."
    )

    uploaded_file = st.file_uploader(
        "Upload Financial Document",
        type=["pdf", "csv", "xlsx"]
    )

    if uploaded_file is not None:

        file_name = uploaded_file.name

        file_extension = file_name.lower().rsplit(".", 1)[-1]

        file_size = uploaded_file.size

        st.divider()

        st.subheader("Uploaded File Information")

        col1, col2 = st.columns(2)

        col1.write(f"**File:** {file_name}")

        col2.write(
            f"**Size:** {file_size / 1024:.2f} KB"
        )

        # ----------------------------------
        # CSV PROCESSING
        # ----------------------------------

        if file_extension == "csv":

            try:

                df = read_uploaded_csv(uploaded_file)

                st.subheader("Data Preview")

                if df.empty:

                    st.warning("The uploaded CSV contains no data.")

                else:

                    st.dataframe(
                        df.head(20),
                        use_container_width=True
                    )

                    st.subheader("Data Quality Overview")

                    col1, col2, col3 = st.columns(3)

                    col1.metric("Rows", len(df))

                    col2.metric("Columns", len(df.columns))

                    col3.metric(
                        "Missing Values",
                        int(df.isna().sum().sum())
                    )

                    st.write(
                        "Duplicate Rows:",
                        int(df.duplicated().sum())
                    )
                    render_financial_analysis(
                        df,
                        "calculate_csv_metrics"
                    )
            except Exception:
                logger.exception("Financial CSV processing failed")
                st.error("Unable to process this CSV. Check the file format and upload limits.")

        # ----------------------------------
        # EXCEL PROCESSING
        # ----------------------------------

        elif file_extension == "xlsx":

            try:

                df = read_uploaded_excel(uploaded_file)

                st.subheader("Excel Data Preview")

                if df.empty:

                    st.warning("The Excel worksheet contains no data.")

                else:

                    st.dataframe(
                        df.head(20),
                        use_container_width=True
                    )

                    col1, col2, col3 = st.columns(3)

                    col1.metric("Rows", len(df))

                    col2.metric("Columns", len(df.columns))

                    col3.metric(
                        "Missing Values",
                        int(df.isna().sum().sum())
                    )

                    st.write(
                        "Duplicate Rows:",
                        int(df.duplicated().sum())
                    )
                    render_financial_analysis(
                        df,
                        "calculate_excel_metrics"
                    )
                    st.caption(
                        "Currently, the first worksheet is processed."
                    )

            except Exception:
                logger.exception("Financial Excel processing failed")
                st.error("Unable to process this Excel file. Check the file format and upload limits.")

        # ----------------------------------
        # PDF PROCESSING
        # ----------------------------------

        elif file_extension == "pdf":

            try:

                reader = read_uploaded_pdf(uploaded_file)

                page_count = len(reader.pages)

                st.subheader("PDF Document Analysis")

                st.metric(
                    "Total Pages",
                    page_count
                )

                extracted_pages = []

                for page_number, page in enumerate(
                    reader.pages,
                    start=1
                ):

                    text = page.extract_text() or ""

                    extracted_pages.append(text)

                full_text = "\n".join(extracted_pages)[:200_000]

                if not full_text.strip():

                    st.warning(
                        "No selectable text was found. "
                        "Scanned PDFs requiring OCR are not "
                        "supported in this version."
                    )

                else:

                    st.success(
                        "PDF text extracted successfully."
                    )

                    st.text_area(
                        "Extracted Text Preview",
                        value=full_text[:5000],
                        height=300
                    )

                    st.caption(
                        "Showing up to the first 5,000 characters."
                    )

            except Exception:
                logger.exception("Financial PDF processing failed")
                st.error("Unable to process this PDF. Check that it is valid, unencrypted and within the upload limits.")
       # ==========================================
    # LOCAL AI RESEARCH ASSISTANT
    # ==========================================

    st.divider()

    st.header("🤖 Local AI Research Assistant")
    if not LOCAL_AI_ENABLED:
        st.info("Local Qwen3 is disabled in this hosted deployment. Use the AI Integration Bridge to create a ChatGPT or Claude prompt.")

    st.caption(
        "Powered by Qwen3 4B Instruct through local Ollama."
    )

    st.warning(
        "AI-generated insights are for research assistance. "
        "Verify financial information independently."
    )

    # CHECK AVAILABILITY OF CALCULATED FINANCIAL DATA

    saved_result = st.session_state.get(
        "financial_analysis_result"
    )

    has_financial_data = (
        isinstance(saved_result, pd.DataFrame)
        and not saved_result.empty
    )

    # INITIALIZE AI RESPONSE

    if "local_ai_response" not in st.session_state:
        st.session_state.local_ai_response = ""

    # ANALYSIS MODE

    analysis_modes = ["General Question"]

    if has_financial_data:
        analysis_modes.append(
            "Analyze Uploaded Financial Data"
        )

    selected_mode = st.radio(
        "Choose AI Analysis Mode",
        analysis_modes,
        horizontal=True,
        key="local_ai_analysis_mode"
    )

    if has_financial_data:

        source_type = st.session_state.get(
            "financial_analysis_source",
            "Uploaded File"
        )

        st.success(
            f"Financial data available: {source_type} | "
            f"{len(saved_result)} periods"
        )

    else:

        st.info(
            "Upload a CSV or Excel file and calculate "
            "financial metrics to enable data-aware AI analysis."
        )

    # USER INPUT FORM

    with st.form("local_ai_research_form"):

        ai_prompt = st.text_area(
            "Ask your financial research question",
            placeholder=(
                "Example: Analyze my company's profitability "
                "and explain the revenue trends."
            ),
            height=120,
            max_chars=4_000,
        )

        submitted = st.form_submit_button(
            "Generate AI Response",
            type="primary",
            width="stretch"
        )

    # PROCESS USER REQUEST

    if submitted:

        if not ai_prompt.strip():

            st.warning(
                "Please enter a question first."
            )

        else:

            try:

                # GENERAL QUESTION MODE

                if selected_mode == "General Question":

                    ai_request = ai_prompt.strip()

                # FINANCIAL DATA ANALYSIS MODE

                else:

                    current_result = st.session_state.get(
                        "financial_analysis_result"
                    )

                    if (
                        not isinstance(current_result, pd.DataFrame)
                        or current_result.empty
                    ):

                        st.error(
                            "No calculated financial data is available. "
                            "Please upload a file and calculate metrics."
                        )

                        ai_request = None

                    else:

                        # LIMIT CONTEXT TO LATEST 50 RECORDS

                        context_data = current_result.tail(50)

                        financial_data_json = context_data.to_json(
                            orient="records",
                            indent=2
                        )

                        omitted_rows = (
                            len(current_result)
                            - len(context_data)
                        )

                        source_type = st.session_state.get(
                            "financial_analysis_source",
                            "Uploaded File"
                        )

                        ai_request = f"""
You are analyzing financial data calculated
by the Python Financial Intelligence Engine.

DATA SOURCE:
{source_type}

TOTAL CALCULATED PERIODS:
{len(current_result)}

RECORDS INCLUDED:
{len(context_data)}

ADDITIONAL CONTEXT:
{omitted_rows} earlier records were omitted.
The included records represent the latest available periods.

CALCULATED FINANCIAL DATA:

{financial_data_json}

IMPORTANT ANALYSIS RULES:

1. Use only the financial data supplied in the JSON.

2. Never assume or introduce a currency.

3. Report all supplied financial periods in chronological order.

4. Report every available revenue growth value against its correct period.

5. Clearly identify null values as unavailable.

6. Never invent missing financial figures.

7. Never attribute a financial change to a specific business cause unless the supplied data directly proves it.

8. Do not use terms such as operational efficiency, pricing power, cost control, or contribution margin unless sufficient supporting data is available.

9. Describe margin changes only as numerical observations. Do not interpret them as proof of improved efficiency.

10. If the required columns are available, calculate COGS and operating expenses trends using the supplied figures. Do not incorrectly label calculable information as missing.

11. Separate directly observed facts from interpretations.

12. Keep interpretations limited to what the supplied figures directly support.

13. Do not claim that no assumptions or inferences were made when unsupported interpretations are included.

14. Identify missing historical periods accurately. Do not describe supplied periods as missing.

15. Do not make unsupported industry comparisons or benchmark claims.

16. Check that observations, missing information, limitations, and conclusions do not contradict one another.

17. Keep the analysis concise, accurate, and professional.

18. Do not use causal wording such as "reflecting",
    "indicating", "suggesting", or "due to" unless
    the supplied data directly supports the cause.

19. Do not append unrelated text, metadata,
    UI labels, debug output, or extra tables
    after the financial analysis.

20. The final response must end with the conclusion
    of the financial analysis and contain no
    additional content afterward.
USER QUESTION:

{ai_prompt.strip()}

Provide a structured, concise and professional
financial research analysis.
"""

                if ai_request and not LOCAL_AI_ENABLED:
                    st.warning("Local Qwen3 is disabled in this deployment.")
                elif ai_request:

                    st.session_state.local_ai_response = ""

                    with st.spinner(
                        "Qwen3 is analyzing your financial information..."
                    ):

                        st.session_state.local_ai_response = (
                            chat_with_local_ai(ai_request)
                        )

            except (RuntimeError, ValueError):
                logger.exception("Financial local AI request failed")
                st.session_state.local_ai_response = ""
                st.error("The local AI assistant could not complete this request. Please try again.")

    # DISPLAY AI RESPONSE

    if st.session_state.local_ai_response:

        st.divider()

        st.subheader("AI Generated Financial Insights")

        st.markdown(
            st.session_state.local_ai_response,
            unsafe_allow_html=False,
        )

# ==========================================
# 6. FUTURE MODULES
# ==========================================

elif page == "Business Development":

    from modules.business.lead_analysis import analyze_business_leads
    from modules.business.lead_scoring import score_leads
    st.title("📈 Business Development Intelligence")
    st.write(
        "Upload your lead data to calculate BANT-based lead scores "
        "and identify high-priority business opportunities."
    )

    st.subheader("1. Upload Lead Data")

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel file",
        type=["csv", "xlsx"],
        key="business_lead_upload",
    )

    if uploaded_file is not None:

        try:
            if uploaded_file.name.lower().endswith(".csv"):
                lead_data = read_uploaded_dataframe(uploaded_file)
            else:
                lead_data = read_uploaded_dataframe(uploaded_file)

            if lead_data.empty:
                st.warning("The uploaded file contains no lead records.")

            else:
                st.success(
                    f"Loaded {len(lead_data)} lead records successfully."
                )

                st.subheader("2. Lead Data Preview")
                st.dataframe(
                    lead_data.head(10),
                    use_container_width=True,
                )

                st.subheader("3. BANT Lead Scoring")

                required_fields = [
                    "budget",
                    "need",
                    "decision_maker",
                    "timeline",
                ]

                missing_fields = [
                    field for field in required_fields
                    if field not in lead_data.columns
                ]

                if missing_fields:
                    st.info(
                        "Some BANT columns are missing: "
                        + ", ".join(missing_fields)
                        + ". These fields will be treated as missing data."
                    )

                scored_data = score_leads(lead_data)

                total_leads = len(scored_data)

                high_priority = (
                    scored_data["lead_priority"] == "High"
                ).sum()

                medium_priority = (
                    scored_data["lead_priority"] == "Medium"
                ).sum()

                low_priority = (
                    scored_data["lead_priority"] == "Low"
                ).sum()

                insufficient_data = (
                    scored_data["lead_priority"] == "Insufficient data"
                ).sum()

                col1, col2, col3, col4 = st.columns(4)

                col1.metric("Total Leads", total_leads)
                col2.metric("High Priority", int(high_priority))
                col3.metric("Medium Priority", int(medium_priority))
                col4.metric("Low Priority", int(low_priority))

                st.subheader("4. Lead Priority Distribution")

                priority_counts = scored_data[
                    "lead_priority"
                ].value_counts()

                st.bar_chart(priority_counts)

                st.subheader("5. Scored Lead Records")

                priority_filter = st.selectbox(
                    "Filter leads by priority",
                    [
                        "All",
                        "High",
                        "Medium",
                        "Low",
                        "Insufficient data",
                    ],
                )

                if priority_filter == "All":
                    filtered_data = scored_data
                else:
                    filtered_data = scored_data[
                        scored_data["lead_priority"] == priority_filter
                    ]

                st.dataframe(
                    filtered_data,
                    use_container_width=True,
                )

                st.caption(
                    f"Leads with insufficient data: {insufficient_data}"
                )

                csv_data = scored_data.to_csv(index=False).encode("utf-8")

                st.download_button(
                    label="Download Scored Leads (CSV)",
                    data=csv_data,
                    file_name="scored_business_leads.csv",
                    mime="text/csv",
                    key="business_scored_leads_download",
                ) 
                st.subheader("6. AI Lead Analysis")

                if LOCAL_AI_ENABLED and st.button(
                    "Generate AI Lead Analysis",
                    key="generate_business_lead_analysis",
                ):
                    with st.spinner(
                        "Local AI is analyzing your business leads..."
                    ):
                        try:
                            analysis_result = analyze_business_leads(
                                lead_data
                            )

                            st.session_state[
                                "business_lead_ai_analysis"
                            ] = analysis_result["ai_analysis"]

                        except Exception:
                            logger.exception("Business lead AI analysis failed")
                            st.error("AI analysis could not be completed. Please try again.")

                if not LOCAL_AI_ENABLED:
                    st.info("Local Qwen3 lead analysis is disabled in this hosted deployment.")

                if st.session_state.get(
                    "business_lead_ai_analysis"
                ):
                    st.markdown(
                        st.session_state["business_lead_ai_analysis"],
                        unsafe_allow_html=False,
                    )
        except Exception:
            logger.exception("Business lead file processing failed")
            st.error("Unable to process this file. Check the format and upload limits.")

    else:
        st.info(
            "Upload a CSV or Excel file to begin lead scoring."
        )

        st.markdown(
            """
            **Required BANT columns:**

            - `budget`
            - `need`
            - `decision_maker`
            - `timeline`

            You can also include company name, contact name, email,
            industry, or other lead information.
            """
        )


elif page == "Customer Support":

    from modules.support.query_classifier import classify_query
    from modules.support.sentiment_analysis import analyze_sentiment

    st.title("?? Customer Support Intelligence")

    st.write(
        "Analyze customer queries using automatic "
        "classification, priority detection and sentiment analysis."
    )

    st.subheader("1. Upload Customer Query Data")

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel file",
        type=["csv", "xlsx"],
        key="support_query_upload"
    )

    if uploaded_file is not None:

        try:
            if uploaded_file.name.lower().endswith(".csv"):
                df = read_uploaded_dataframe(uploaded_file)
            else:
                df = read_uploaded_dataframe(uploaded_file)

            st.subheader("2. Data Preview")
            st.dataframe(df, use_container_width=True)

            if "query" not in df.columns:
                st.error(
                    "Required column 'query' was not found. "
                    "Please upload a file containing a query column."
                )

            else:
                results = df.copy()

                classified = results["query"].apply(classify_query)

                results["Category"] = classified.apply(
                    lambda x: x["category"]
                )

                results["Priority"] = classified.apply(
                    lambda x: x["priority"]
                )

                results["Sentiment"] = results["query"].apply(
                    analyze_sentiment
                )

                st.subheader("3. Customer Query Analysis")
                st.dataframe(results, use_container_width=True)

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Total Queries", len(results))

                with col2:
                    st.metric(
                        "High Priority",
                        (results["Priority"] == "High").sum()
                    )

                with col3:
                    st.metric(
                        "Negative Sentiment",
                        (results["Sentiment"] == "Negative").sum()
                    )

                st.subheader("4. Query Category Distribution")
                st.bar_chart(results["Category"].value_counts())

                st.subheader("5. Customer Sentiment Distribution")
                st.bar_chart(results["Sentiment"].value_counts())

                csv_data = results.to_csv(index=False).encode("utf-8")

                st.download_button(
                    "Download Analysis Report",
                    data=csv_data,
                    file_name="customer_support_analysis.csv",
                    mime="text/csv"
                )

        except Exception:
            logger.exception("Customer support file processing failed")
            st.error("Unable to process this file. Check the format and upload limits.")

    else:
        st.info(
            "Upload a customer query CSV or Excel file "
            "to begin analysis."
        )



elif page == "AI Integration Bridge":

    st.markdown(
        """
        <div class="hero">
            <div class="hero-label">AI-assisted reporting workspace</div>
            <h1>AI Integration Bridge</h1>
            <div class="hero-description">
                Connect Python-generated analysis with AI tools to produce
                clear, structured business insights.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.info(
        "Analytical calculations remain Python-controlled. "
        "AI assists with interpretation and reporting. "
        "ChatGPT and Claude use copy-ready prompts; Local Qwen3 "
        "runs through your local Ollama setup."
    )

    st.markdown("### 1. Select Analysis Domain")

    domain = st.selectbox(
        "Choose the analytical module",
        [
            "Financial Research",
            "Business Development",
            "Customer Support"
        ],
        key="bridge_domain"
    )

    st.markdown("### 2. Provide Analysis Data")

    analysis_data = st.text_area(
        "Paste Python-generated analysis, metrics or observations",
        height=220,
        placeholder="Paste your analytical results here...",
        key="bridge_analysis_data",
        max_chars=12_000,
    )

    st.markdown("### 3. Select AI Destination")

    provider = st.radio(
        "Choose how you want to use AI",
        (["Local Qwen3"] if LOCAL_AI_ENABLED else []) + ["ChatGPT", "Claude"],
        horizontal=True,
        key="bridge_provider"
    )

    if st.button("Generate AI Analysis", type="primary"):

        if not analysis_data.strip():
            st.warning("Please provide analysis data first.")
        elif len(analysis_data) > 12_000:
            st.warning("Please keep the analysis input within 12,000 characters.")
        else:
            try:
                prompt = build_ai_prompt(domain, analysis_data)

                if provider == "Local Qwen3":

                    with st.spinner("Generating analysis with local Qwen3..."):
                        response = chat_with_local_ai(
                            prompt,
                            system_prompt=(
                                "You are an analytical reporting assistant. "
                                "Use only the supplied information. "
                                "Preserve all Python-generated calculations "
                                "and classifications exactly."
                            )
                        )

                    st.session_state["bridge_ai_response"] = response

                    warnings = validate_ai_report(
                        domain,
                        analysis_data,
                        response
                    )
                    st.session_state["bridge_validation_warnings"] = warnings

                    st.session_state.pop("bridge_generated_prompt", None)

                else:
                    st.session_state["bridge_generated_prompt"] = prompt
                    st.session_state.pop("bridge_ai_response", None)
                    st.session_state.pop("bridge_validation_warnings", None)

            except Exception:
                logger.exception("AI bridge generation failed")
                st.error("AI analysis could not be generated. Please try again.")

    if st.session_state.get("bridge_ai_response"):

        st.divider()
        st.markdown("### 4. AI-Generated Analysis")

        with st.container(border=True):
            st.markdown(st.session_state["bridge_ai_response"], unsafe_allow_html=False)

        warnings = st.session_state.get("bridge_validation_warnings", [])

        if warnings:
            st.warning("Potential unsupported claims detected:")
            for warning in warnings:
                st.write(f"- {warning}")
        else:
            st.success("No predefined unsupported-claim patterns detected.")

    if st.session_state.get("bridge_generated_prompt"):

        st.divider()
        st.markdown("### 4. Copy-Ready AI Prompt")

        st.write(
            f"Copy this prompt and paste it into {provider}."
        )

        st.code(
            st.session_state["bridge_generated_prompt"],
            language="text"
        )


# ==========================================
# 7. APPLICATION FOOTER
# ==========================================

st.divider()

st.caption(
    "AI Operations Intelligence Studio | "
    "Portfolio Build v1.0 | Python ? Streamlit ? Ollama ? Pandas"
)