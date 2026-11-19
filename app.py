import streamlit as st
import pandas as pd

from pypdf import PdfReader
from modules.finance.metrics import calculate_financial_metrics


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Operations Intelligence Studio",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. CUSTOM STYLING
# ==========================================

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        .hero {
            padding: 1.8rem;
            border: 1px solid rgba(128, 128, 128, 0.3);
            border-radius: 16px;
            margin-bottom: 1.5rem;
        }

        .hero-label {
            font-size: 0.85rem;
            font-weight: 600;
            letter-spacing: 1px;
            text-transform: uppercase;
            opacity: 0.7;
        }

        .hero h1 {
            margin-top: 0.6rem;
            margin-bottom: 0.5rem;
        }

        .muted {
            opacity: 0.7;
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

            st.success("Financial calculations completed!")

            st.dataframe(
                result[display_columns].round(2),
                use_container_width=True
            )

        except ValueError as error:

            st.error(f"Financial analysis error: {error}")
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
        "Customer Support"
    ]
)

st.sidebar.divider()

st.sidebar.success("Development Environment Active")

st.sidebar.caption(
    "Version 0.1 | Initial Development"
)


# ==========================================
# 4. MAIN DASHBOARD
# ==========================================

if page == "Overview":

    st.caption("AI-POWERED BUSINESS INTELLIGENCE")

    st.title("AI Operations Intelligence Studio")

    st.write(
        "Transform complex business data into meaningful insights "
        "using artificial intelligence, analytics and automation."
    )

    st.markdown(
        "**Build Smart. Think Different. Work Beyond Limits.**"
    )

    st.subheader("Platform Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Business Modules", "3")
    col2.metric("Active Modules", "1")
    col3.metric("AI Integration", "Manual Bridge")

    st.divider()

    st.subheader("Available Workspaces")

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):
            st.subheader("📊 Financial Research")
            st.write(
                "Analyze financial documents, spreadsheets "
                "and business performance."
            )
            st.success("Initial workspace available")

        with st.container(border=True):
            st.subheader("📈 Business Development")
            st.write(
                "Analyze customer information, leads "
                "and business opportunities."
            )
            st.info("Planned for future development")

    with col2:

        with st.container(border=True):
            st.subheader("🎧 Customer Support")
            st.write(
                "Organize customer queries and prepare "
                "AI-assisted responses."
            )
            st.info("Planned for future development")

        with st.container(border=True):
            st.subheader("🤖 AI Integration Bridge")
            st.write(
                "Connect application workflows with "
                "ChatGPT and Claude through manual prompts."
            )
            st.info("Under development")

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

                df = pd.read_csv(uploaded_file)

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
            except Exception as error:

                st.error(f"Unable to process CSV: {error}")

        # ----------------------------------
        # EXCEL PROCESSING
        # ----------------------------------

        elif file_extension == "xlsx":

            try:

                df = pd.read_excel(
                    uploaded_file,
                    engine="openpyxl"
                )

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

            except Exception as error:

                st.error(f"Unable to process Excel file: {error}")

        # ----------------------------------
        # PDF PROCESSING
        # ----------------------------------

        elif file_extension == "pdf":

            try:

                reader = PdfReader(uploaded_file)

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

                full_text = "\n".join(extracted_pages)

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

            except Exception as error:

                st.error(f"Unable to process PDF: {error}")


# ==========================================
# 6. FUTURE MODULES
# ==========================================

elif page == "Business Development":

    st.title("📈 Business Development Intelligence")

    st.info(
        "This workspace is planned for a future release."
    )

    st.write(
        "Planned capabilities include lead analysis, "
        "customer classification and follow-up recommendations."
    )


elif page == "Customer Support":

    st.title("🎧 Customer Support Intelligence")

    st.info(
        "This workspace is planned for a future release."
    )

    st.write(
        "Planned capabilities include query classification, "
        "document-based information retrieval and response drafting."
    )


# ==========================================
# 7. APPLICATION FOOTER
# ==========================================

st.divider()

st.caption(
    "AI Operations Intelligence Studio | "
    "Initial Prototype v0.1 | Built with Python and Streamlit"
)